# main.py
import os
import re
import math
import pygame
import random
from settings import (
    WIDTH, HEIGHT, FPS, TITLE, WHITE, BLACK, GRAY, DARK_GRAY, CARD_BG, GOLD_COLOR,
    MEOW_SOUNDS, COURIER_DELIVERY_LINES, COURIER_PICKUP_LINES,
    CAT_VARIANTS, MC_TASK_COMPLETE_REACTIONS,
    FEED_ASSETS_DIR, FEED_IMAGE_DURATION, FEED_FADE_DURATION,
    DRINK_ASSETS_DIR, DRINK_IMAGE_DURATION, DRINK_FADE_DURATION
)
from data_manager import DataManager
from entities import RoomEnvironment, Player, CatEntity, BapakKos, CourierNPC
from ui import (
    DialogManager, WallEisenhowerDisplay, TaskDetailCard, LaptopMenu,
    SubtaskSetupModal, CatTodoModal, CatPlayMiniGame, ShopModal,
    WardrobeModal, ObjectPickerModal, TextInputBox
)
from notifier import DeadlineNotifier


def _natural_sort_key(filename):
    """Mengurutkan nama file berdasarkan angka di dalamnya (1.jpg, 2.jpg, ..., 11.jpg, 20.jpg)."""
    parts = re.split(r"(\d+)", filename.lower())
    return [int(p) if p.isdigit() else p for p in parts]


class KosKucingGame:
    def __init__(self):
        pygame.init()
        # Aktifkan tahan tombol (key repeat) agar Backspace, Delete, dan panah berjalan mulus
        pygame.key.set_repeat(380, 35)

        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()

        self.font = pygame.font.SysFont("arial", 16)
        self.bold_font = pygame.font.SysFont("arial", 17, bold=True)
        self.small_font = pygame.font.SysFont("arial", 13, bold=True)

        self.dm = DataManager()
        self.room = RoomEnvironment()
        self.dialog = DialogManager()
        self.wall_display = WallEisenhowerDisplay()
        self.task_card = TaskDetailCard()
        self.laptop_menu = LaptopMenu(self.dm)
        self.subtask_setup = SubtaskSetupModal(self.dm)
        self.cat_todo = CatTodoModal(self.dm)
        self.minigame = CatPlayMiniGame(self.dm)
        self.shop_menu = ShopModal(self.dm)
        self.wardrobe_menu = WardrobeModal(self.dm)
        self.object_picker = ObjectPickerModal()
        self.notifier = DeadlineNotifier()

        self.bapak_kos = BapakKos()
        self.courier = CourierNPC()
        self.player = None
        self.cats = []
        self.selected_cat_task = None

        self.scene_type = None
        self.scene_timer = 0.0
        self.scene_duration = 3.0
        self.scene_cat_variant = "Oranye"
        self.scene_cat_name = ""
        self.scene_frames = []

        self.shop_hud_btn = pygame.Rect(14, 14, 195, 34)

        self.onboarding_step = 0
        self.name_input_box = TextInputBox(max_len=20, placeholder="Ketik namamu di sini...")
        self.selected_gender = "Mas"

        if not self.dm.has_save_file():
            self.state = "ONBOARDING"
        else:
            self.init_player_from_save()
            self.state = "PLAYING"

    def init_player_from_save(self):
        prof = self.dm.data["profile"]
        outfit = self.dm.data.get("equipped_outfit", "default")
        self.player = Player(prof["name"], prof["gender"], outfit=outfit)
        self.spawn_cats_randomly()

    def load_sequence_frames(self, folder_path, extensions=(".png", ".jpg", ".jpeg"), max_w=428, max_h=224):
        """Memuat urutan gambar secara numerik tanpa membuat folder baru di direktori pengguna."""
        frames = []
        if not folder_path or not os.path.isdir(folder_path):
            return frames

        try:
            files = [
                f for f in os.listdir(folder_path)
                if os.path.isfile(os.path.join(folder_path, f))
                and f.lower().endswith(extensions)
            ]
        except OSError:
            return frames

        files.sort(key=_natural_sort_key)

        for fname in files:
            full_path = os.path.join(folder_path, fname)
            try:
                raw_img = pygame.image.load(full_path).convert_alpha()
                iw, ih = raw_img.get_size()
                if iw > 0 and ih > 0:
                    scale = min(max_w / iw, max_h / ih)
                    new_size = (max(1, int(iw * scale)), max(1, int(ih * scale)))
                    scaled_img = pygame.transform.smoothscale(raw_img, new_size)

                    frame_surf = pygame.Surface(new_size).convert()
                    frame_surf.fill((236, 231, 220))
                    frame_surf.blit(scaled_img, (0, 0))
                    frames.append(frame_surf)
            except pygame.error:
                continue

        return frames

    def spawn_cats_randomly(self, exclude_task_id=None):
        """Menempatkan kucing secara acak pada slot kosong tanpa bertumpuk."""
        active_ids = {
            t["id"] for t in self.dm.data["active_tasks"]
            if exclude_task_id is None or t["id"] != exclude_task_id
        }
        kept_cats = [c for c in self.cats if c.task["id"] in active_ids]
        existing_map = {c.task["id"]: c for c in kept_cats}
        occupied_positions = [(c.x, c.y) for c in kept_cats]

        available_slots = [
            pos for pos in self.room.spawn_slots
            if all(abs(pos[0] - ox) >= 34 or abs(pos[1] - oy) >= 24 for ox, oy in occupied_positions)
        ]
        random.shuffle(available_slots)

        new_cats = []
        for task in self.dm.data["active_tasks"]:
            if exclude_task_id is not None and task["id"] == exclude_task_id:
                continue
            if task["id"] in existing_map:
                cat_obj = existing_map[task["id"]]
                cat_obj.task = task
                new_cats.append(cat_obj)
            elif available_slots:
                pos = available_slots.pop(0)
                occupied_positions.append(pos)
                new_cats.append(CatEntity(task, pos))
                available_slots = [
                    p for p in available_slots
                    if abs(p[0] - pos[0]) >= 34 or abs(p[1] - pos[1]) >= 24
                ]

        self.cats = new_cats

    def start_cutscene(self, scene_type, duration=3.2, task=None):
        if self.player:
            self.player.stand_up()

        self.scene_type = scene_type
        self.scene_timer = 0.0
        self.scene_frames = []

        if task:
            self.scene_cat_variant = task.get("cat_color", "Oranye")
            self.scene_cat_name = task.get("title", "")

        if scene_type == "feed":
            self.scene_frames = self.load_sequence_frames(
                FEED_ASSETS_DIR, extensions=(".png", ".jpg", ".jpeg"), max_w=428, max_h=224
            )
            n = len(self.scene_frames)
            if n > 0:
                hold = max(0.05, float(FEED_IMAGE_DURATION))
                fade = max(0.0, float(FEED_FADE_DURATION))
                self.scene_duration = n * hold + max(0, n - 1) * fade
            else:
                self.scene_duration = 2.6

        elif scene_type == "drink":
            self.scene_frames = self.load_sequence_frames(
                DRINK_ASSETS_DIR, extensions=(".png", ".jpg", ".jpeg"), max_w=428, max_h=224
            )
            n = len(self.scene_frames)
            if n > 0:
                hold = max(0.05, float(DRINK_IMAGE_DURATION))
                fade = max(0.0, float(DRINK_FADE_DURATION))
                self.scene_duration = n * hold + max(0, n - 1) * fade
            else:
                self.scene_duration = 2.6

        else:
            self.scene_duration = duration

        self.state = "CUTSCENE"

    def trigger_mc_completion_reaction(self):
        """Menampilkan dialog reaksi acak MC terlebih dahulu sebelum kurir datang."""
        reaction = random.choice(MC_TASK_COMPLETE_REACTIONS)
        self.dialog.push(self.player.name, self.player.portrait, reaction)
        self.state = "DIALOG"

    def queue_courier_conversation(self, event_data):
        action = event_data["action"]
        task = event_data["task"]
        prof = self.dm.data["profile"]
        title = prof["gender"]
        username = prof["name"]

        merged_task = dict(task)
        if event_data.get("custom_reply"):
            merged_task["custom_reply"] = event_data["custom_reply"]

        if action == "deliver":
            first_line = random.choice(COURIER_DELIVERY_LINES).format(
                cat_name=merged_task["title"], title=title, username=username
            )
            hari, jam = self.dm.format_deadline_indo(merged_task["deadline"])
            second_line = f"Tenggat waktunya {hari}, Jam {jam} WIB ya {title} {username}! Jangan lupa YAA :D !"
            self.dialog.push("Kurir Ojek", self.courier.portrait, first_line)
            self.dialog.push("Kurir Ojek", self.courier.portrait, second_line)
            self.dialog.push(username, self.player.portrait, self.dm.get_mc_delivery_reply(merged_task))
        else:
            lines = random.choice(COURIER_PICKUP_LINES)
            for line in lines:
                formatted = line.format(cat_name=merged_task["title"], title=title, username=username)
                self.dialog.push("Kurir Ojek", self.courier.portrait, formatted)
            is_overdue = (action == "overdue_pickup")
            self.dialog.push(username, self.player.portrait, self.dm.get_mc_pickup_reply(is_overdue=is_overdue))

    def handle_onboarding_event(self, event):
        if self.onboarding_step == 0:
            if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION, pygame.MOUSEBUTTONUP):
                self.name_input_box.handle_mouse_event(event, self.font, active=True)
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and not getattr(event, "repeat", False):
                    self.onboarding_step = 1
                else:
                    self.name_input_box.handle_keydown(event, self.font)
        elif self.onboarding_step == 1:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_a, pygame.K_d):
                    self.selected_gender = "Mbak" if self.selected_gender == "Mas" else "Mas"
                elif event.key == pygame.K_RETURN and not getattr(event, "repeat", False):
                    self.dm.set_profile(self.name_input_box.text, self.selected_gender)
                    self.init_player_from_save()
                    self.state = "PLAYING"

    def get_nearby_interactive_objects(self):
        """Mengumpulkan semua objek interaktif di dekat karakter utama."""
        nearby = []
        for cat in self.cats:
            if abs(self.player.rect.centerx - cat.rect.centerx) < 46:
                nearby.append({"type": "cat", "cat": cat})
        if self.is_near_chair():
            nearby.append({"type": "chair"})
        if self.is_near_desk():
            nearby.append({"type": "laptop"})
        if self.is_near_wardrobe():
            nearby.append({"type": "wardrobe"})
        if self.is_near_bed():
            nearby.append({"type": "bed"})
        return nearby

    def get_nearest_cat(self):
        best = None
        best_dist = 999
        for cat in self.cats:
            d = abs(self.player.rect.centerx - cat.rect.centerx)
            if d < 46 and d < best_dist:
                best = cat
                best_dist = d
        return best

    def is_near_chair(self):
        return abs(self.player.rect.centerx - self.room.chair_rect.centerx) < 38

    def is_near_desk(self):
        return abs(self.player.rect.centerx - self.room.laptop_rect.centerx) < 62

    def is_near_bed(self):
        return abs(self.player.rect.centerx - self.room.bed_rect.centerx) < 70

    def is_near_wardrobe(self):
        return abs(self.player.rect.centerx - self.room.wardrobe_rect.centerx) < 52

    def find_cat_by_task_id(self, task_id):
        for cat in self.cats:
            if cat.task["id"] == task_id:
                return cat
        return None

    def _open_cat_interaction(self, cat):
        if not cat.task.get("subtasks_defined", True):
            self.subtask_setup.open_for_task(cat.task)
            self.state = "SUBTASK_SETUP"
        else:
            self.cat_todo.open_for_task(cat.task)
            self.state = "CAT_TODO"

    def _activate_picked_object(self, opt):
        obj_type = opt["type"]
        if obj_type == "cat":
            self._open_cat_interaction(opt["cat"])
        elif obj_type == "chair":
            if self.player.is_sitting:
                self.player.stand_up()
            else:
                self.player.sit_on_chair(self.room.chair_rect)
        elif obj_type == "laptop":
            self.laptop_menu.reset_form()
            self.state = "LAPTOP_MENU"
        elif obj_type == "wardrobe":
            self.wardrobe_menu.open()
            self.state = "WARDROBE_MENU"
        elif obj_type == "bed":
            self.start_cutscene("sleep", duration=3.0)

    def run(self):
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                if self.state == "ONBOARDING":
                    self.handle_onboarding_event(event)

                elif self.state == "DIALOG":
                    advance_triggered = (
                        (event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE) and not getattr(event, "repeat", False))
                        or (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1)
                    )
                    if advance_triggered:
                        self.dialog.advance()
                        if not self.dialog.is_active:
                            if self.courier.state == "waiting_dialog":
                                self.courier.state = "leaving"
                            if self.dm.pending_subtask_task_id is not None:
                                new_task = self.dm.get_task_by_id(self.dm.pending_subtask_task_id)
                                self.spawn_cats_randomly()
                                if new_task:
                                    self.subtask_setup.open_for_task(new_task)
                                    self.state = "SUBTASK_SETUP"
                                else:
                                    self.state = "PLAYING"
                            else:
                                self.state = "PLAYING"

                elif self.state == "OBJECT_PICKER":
                    res = self.object_picker.handle_event(event)
                    if res == "close":
                        self.state = "PLAYING"
                    elif isinstance(res, tuple) and res[0] == "select":
                        self._activate_picked_object(res[1])

                elif self.state == "SUBTASK_SETUP":
                    if self.subtask_setup.handle_event(event):
                        self.state = "PLAYING"

                elif self.state == "CAT_TODO":
                    res = self.cat_todo.handle_event(event)
                    if res == "close":
                        self.state = "PLAYING"
                    elif res == "open_detail":
                        self.selected_cat_task = self.cat_todo.task
                        self.state = "TASK_CARD"
                    elif isinstance(res, tuple) and res[0] == "play_scene":
                        sub_idx = res[1]
                        target_task = self.cat_todo.task
                        if sub_idx == 0:
                            self.start_cutscene("feed", task=target_task)
                        elif sub_idx == 1:
                            self.start_cutscene("drink", task=target_task)
                        else:
                            self.selected_cat_task = target_task
                            self.minigame.start(target_task)
                            self.state = "MINIGAME"

                elif self.state == "TASK_CARD":
                    if event.type == pygame.KEYDOWN and event.key in (pygame.K_e, pygame.K_SPACE, pygame.K_ESCAPE) and not getattr(event, "repeat", False):
                        self.selected_cat_task = None
                        self.state = "PLAYING"

                elif self.state == "LAPTOP_MENU":
                    result = self.laptop_menu.handle_event(event)
                    if result == "close":
                        self.state = "PLAYING"
                    elif result == "refresh_and_close":
                        self.spawn_cats_randomly(exclude_task_id=self.dm.pending_subtask_task_id)
                        self.state = "PLAYING"
                    elif result == "refresh_only":
                        self.spawn_cats_randomly()
                    elif isinstance(result, tuple) and result[0] == "completed_direct":
                        earned = result[1]
                        self.spawn_cats_randomly()
                        if earned > 0:
                            self.notifier.trigger_banner(f"Tugas Selesai! +{earned} Poin!", duration=5.0, color=(40, 155, 85))
                        else:
                            self.notifier.trigger_banner("Tugas selesai (lewat deadline, +0 Poin).", duration=5.0)
                        self.trigger_mc_completion_reaction()

                elif self.state == "SHOP_MENU":
                    res = self.shop_menu.handle_event(event)
                    if res == "close":
                        self.state = "PLAYING"
                    elif res == "outfit_changed":
                        self.player.set_outfit(self.dm.data.get("equipped_outfit", "default"))

                elif self.state == "WARDROBE_MENU":
                    res = self.wardrobe_menu.handle_event(event)
                    if res == "close":
                        self.state = "PLAYING"
                    elif res == "equipped":
                        self.player.set_outfit(self.dm.data.get("equipped_outfit", "default"))

                elif self.state == "MINIGAME":
                    self.minigame.handle_event(event)

                elif self.state == "PLAYING":
                    if self.courier.is_delivering_busy:
                        continue

                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        mx, my = event.pos
                        if self.shop_hud_btn.collidepoint(mx, my):
                            self.shop_menu.open()
                            self.state = "SHOP_MENU"
                            continue

                        clicked_cat = None
                        for cat in self.cats:
                            if cat.rect.inflate(10, 10).collidepoint(mx, my):
                                clicked_cat = cat
                                break
                        if clicked_cat:
                            self._open_cat_interaction(clicked_cat)
                            continue

                        # Hitbox laptop presisi dicek terlebih dahulu sesuai gambar visual laptop di atas meja
                        if self.room.laptop_rect.collidepoint(mx, my):
                            self.laptop_menu.reset_form()
                            self.state = "LAPTOP_MENU"
                        elif self.room.chair_rect.collidepoint(mx, my):
                            if self.player.is_sitting:
                                self.player.stand_up()
                            else:
                                self.player.sit_on_chair(self.room.chair_rect)
                        elif self.room.bed_rect.collidepoint(mx, my):
                            self.start_cutscene("sleep", duration=3.0)
                        elif self.room.wardrobe_rect.collidepoint(mx, my):
                            self.wardrobe_menu.open()
                            self.state = "WARDROBE_MENU"

                    elif event.type == pygame.KEYDOWN and not getattr(event, "repeat", False):
                        if event.key == pygame.K_t:
                            self.shop_menu.open()
                            self.state = "SHOP_MENU"
                        elif event.key in (pygame.K_w, pygame.K_UP):
                            if self.player.is_sitting:
                                self.player.stand_up()
                            else:
                                self.player.jump()
                        elif event.key in (pygame.K_e, pygame.K_SPACE):
                            if self.player.is_sitting:
                                self.player.stand_up()
                            else:
                                nearby_objs = self.get_nearby_interactive_objects()
                                if len(nearby_objs) >= 2:
                                    self.object_picker.open(nearby_objs)
                                    self.state = "OBJECT_PICKER"
                                elif len(nearby_objs) == 1:
                                    self._activate_picked_object(nearby_objs[0])

            # Pembaruan logika dunia game
            self.room.update()
            for cat in self.cats:
                cat.update(dt)

            if self.state != "ONBOARDING":
                self.notifier.check_deadlines(self.dm.data["active_tasks"], self.dm)
                self.notifier.update(dt)

                if self.state == "PLAYING" and self.dm.scene_triggers and not self.courier.is_delivering_busy:
                    trig = self.dm.scene_triggers.popleft()
                    if trig["type"] == "cat_scratch":
                        self.start_cutscene("cat_scratch", duration=2.6, task=trig["task"])

                if self.player:
                    self.player.update(
                        dt,
                        pygame.key.get_pressed(),
                        locked=(self.state != "PLAYING" or self.courier.is_delivering_busy)
                    )

                if self.state == "CUTSCENE":
                    self.scene_timer += dt
                    if self.scene_timer >= self.scene_duration:
                        self.scene_type = None
                        self.scene_frames = []
                        self.state = "PLAYING"

                elif self.state == "MINIGAME":
                    mg_res = self.minigame.update(dt, pygame.key.get_pressed())
                    if mg_res == "won" and self.selected_cat_task:
                        tid = self.selected_cat_task["id"]
                        _, earned = self.dm.complete_task(tid)
                        self.selected_cat_task = None
                        self.spawn_cats_randomly()
                        if earned > 0:
                            self.notifier.trigger_banner(f"Menang! Tugas Selesai (+{earned} Poin)!", duration=6.0, color=(40, 155, 85))
                        else:
                            self.notifier.trigger_banner("Tugas selesai (lewat deadline, +0 Poin).", duration=5.0)
                        self.trigger_mc_completion_reaction()

                if self.courier.state == "idle" and self.dm.courier_queue and self.state == "PLAYING":
                    next_event = self.dm.courier_queue.popleft()
                    if next_event.get("action") == "overdue_pickup":
                        target_cat = self.find_cat_by_task_id(next_event["task"]["id"])
                        self.courier.start_event(next_event, target_cat)
                    else:
                        self.courier.start_event(next_event)

                self.courier.update(dt)

                if self.courier.state == "ready_dialog":
                    self.courier.state = "waiting_dialog"
                    self.queue_courier_conversation(self.courier.current_event)
                    self.state = "DIALOG"

                elif self.courier.state == "overdue_picked_up":
                    overdue_task = self.courier.current_event["task"]
                    tid = overdue_task["id"]
                    self.cats = [c for c in self.cats if c.task["id"] != tid]
                    self.dm.remove_overdue_task(tid)

                    if self.selected_cat_task and self.selected_cat_task["id"] == tid:
                        self.selected_cat_task = None
                        self.state = "PLAYING"

                    self.courier.state = "leaving"

            # Rendering Dunia Kamar
            self.room.draw(self.screen, self.dm.data.get("furniture_levels"))
            self.wall_display.draw(self.screen, self.dm.get_eisenhower_wall_tasks(), self.small_font)

            if self.state == "ONBOARDING":
                self.bapak_kos.draw(self.screen)
                self.draw_onboarding_ui()
            else:
                for cat in self.cats:
                    cat.draw(self.screen)
                self.player.draw(self.screen)
                self.courier.draw(self.screen, self.small_font)
                self.draw_top_hud()
                self.draw_proximity_prompts()
                self.notifier.draw(self.screen, self.font)

            self.room.draw_flicker_overlay(self.screen)

            # Rendering Overlay State Aktif
            if self.state == "DIALOG":
                self.dialog.draw(self.screen, self.font, self.bold_font)
            elif self.state == "OBJECT_PICKER":
                self.object_picker.draw(self.screen)
            elif self.state == "SUBTASK_SETUP":
                self.subtask_setup.draw(self.screen, self.font, self.bold_font)
            elif self.state == "CAT_TODO":
                self.cat_todo.draw(self.screen, self.font, self.bold_font)
            elif self.state == "TASK_CARD":
                self.task_card.draw(self.screen, self.selected_cat_task, self.font, self.bold_font)
            elif self.state == "LAPTOP_MENU":
                self.laptop_menu.draw(self.screen, self.font, self.bold_font)
            elif self.state == "SHOP_MENU":
                self.shop_menu.draw(self.screen, self.font, self.bold_font)
            elif self.state == "WARDROBE_MENU":
                self.wardrobe_menu.draw(self.screen, self.font, self.bold_font)
            elif self.state == "CUTSCENE":
                self.draw_procedural_cutscene()
            elif self.state == "MINIGAME":
                self.minigame.draw(self.screen, self.font, self.bold_font)

            pygame.display.flip()

        pygame.quit()

    def draw_top_hud(self):
        pts = self.dm.data.get("points", 0)
        pygame.draw.rect(self.screen, (40, 45, 58), self.shop_hud_btn, border_radius=7)
        pygame.draw.rect(self.screen, GOLD_COLOR, self.shop_hud_btn, 2, border_radius=7)
        txt = self.small_font.render(f"Toko [T]  |  Poin: {pts}", True, GOLD_COLOR)
        self.screen.blit(txt, (self.shop_hud_btn.left + 14, self.shop_hud_btn.top + 9))

    def draw_image_sequence_cutscene(self, stage, title_text, hold_sec, fade_sec, empty_folder_label, empty_hint_label):
        """Merender urutan gambar dari folder aset dengan efek transisi crossfade."""
        t_surf = self.bold_font.render(title_text, True, BLACK)
        self.screen.blit(t_surf, (stage.centerx - t_surf.get_width() // 2, stage.top + 16))

        img_frame = pygame.Rect(stage.left + 16, stage.top + 48, stage.width - 32, stage.height - 64)
        pygame.draw.rect(self.screen, (236, 231, 220), img_frame, border_radius=8)
        pygame.draw.rect(self.screen, (195, 185, 168), img_frame, 2, border_radius=8)

        n = len(self.scene_frames)
        if n == 0:
            msg1 = self.bold_font.render(empty_folder_label, True, DARK_GRAY)
            msg2 = self.small_font.render(empty_hint_label, True, GRAY)
            self.screen.blit(msg1, (img_frame.centerx - msg1.get_width() // 2, img_frame.centery - 16))
            self.screen.blit(msg2, (img_frame.centerx - msg2.get_width() // 2, img_frame.centery + 10))
            return

        hold = max(0.05, float(hold_sec))
        fade = max(0.0, float(fade_sec))
        step = hold + fade

        idx = min(int(self.scene_timer // step), n - 1)
        local_t = self.scene_timer - idx * step

        if local_t <= hold or idx == n - 1 or fade <= 0.0:
            curr_img = self.scene_frames[idx]
            curr_img.set_alpha(255)
            self.screen.blit(curr_img, curr_img.get_rect(center=img_frame.center))
        else:
            progress = min(1.0, (local_t - hold) / fade)
            old_alpha = int(255 * (1.0 - progress))
            new_alpha = int(255 * progress)

            old_img = self.scene_frames[idx]
            new_img = self.scene_frames[idx + 1]

            old_img.set_alpha(old_alpha)
            self.screen.blit(old_img, old_img.get_rect(center=img_frame.center))

            new_img.set_alpha(new_alpha)
            self.screen.blit(new_img, new_img.get_rect(center=img_frame.center))

            old_img.set_alpha(255)
            new_img.set_alpha(255)

    def draw_procedural_cutscene(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((15, 18, 28, 175))
        self.screen.blit(overlay, (0, 0))

        stage = pygame.Rect(170, 145, 460, 290)
        pygame.draw.rect(self.screen, CARD_BG, stage, border_radius=14)
        pygame.draw.rect(self.screen, (235, 155, 55), stage, 4, border_radius=14)

        t = self.scene_timer
        main_col, _ = CAT_VARIANTS.get(self.scene_cat_variant, ((235, 130, 45), (210, 100, 25)))

        if self.scene_type == "feed":
            self.draw_image_sequence_cutscene(
                stage,
                f"Memberi Makan Kucing {self.scene_cat_name}...",
                FEED_IMAGE_DURATION,
                FEED_FADE_DURATION,
                "Folder assets/makan belum berisi gambar",
                "Pastikan file gambar ada di assets/makan saat build"
            )

        elif self.scene_type == "drink":
            self.draw_image_sequence_cutscene(
                stage,
                f"Memberi Minum Kucing {self.scene_cat_name}...",
                DRINK_IMAGE_DURATION,
                DRINK_FADE_DURATION,
                "Folder assets/minum belum berisi gambar",
                "Pastikan file gambar ada di assets/minum saat build"
            )

        elif self.scene_type == "sleep":
            pygame.draw.rect(self.screen, (22, 28, 56), stage, border_radius=14)
            pygame.draw.rect(self.screen, (120, 150, 215), stage, 4, border_radius=14)
            t_surf = self.bold_font.render("Tidur sejenak melepas penat...", True, WHITE)
            self.screen.blit(t_surf, (stage.centerx - t_surf.get_width() // 2, stage.top + 24))

            pygame.draw.circle(self.screen, (250, 240, 165), (stage.right - 75, stage.top + 75), 18)
            pygame.draw.circle(self.screen, (22, 28, 56), (stage.right - 67, stage.top + 70), 15)

            pygame.draw.rect(self.screen, (110, 75, 45), (stage.left + 85, stage.bottom - 95, 290, 55), border_radius=6)
            pygame.draw.rect(self.screen, WHITE, (stage.left + 95, stage.bottom - 110, 52, 20), border_radius=5)
            pygame.draw.circle(self.screen, (245, 205, 175), (stage.left + 122, stage.bottom - 108), 15)
            pygame.draw.rect(self.screen, (95, 155, 215), (stage.left + 142, stage.bottom - 108, 225, 36), border_radius=6)

            for i in range(3):
                zy = int(stage.bottom - 135 - i * 24 - ((t * 20) % 15))
                zx = stage.left + 135 + i * 18
                z_txt = self.bold_font.render("Z", True, (185, 215, 255))
                self.screen.blit(z_txt, (zx, zy))

        elif self.scene_type == "cat_scratch":
            pygame.draw.rect(self.screen, (255, 232, 232), stage, border_radius=14)
            pygame.draw.rect(self.screen, (215, 45, 45), stage, 4, border_radius=14)
            warn = self.bold_font.render(f"AWAS! Kucing {self.scene_cat_name} marah karena telat!", True, (195, 35, 35))
            self.screen.blit(warn, (stage.centerx - warn.get_width() // 2, stage.top + 20))

            pounce = min(1.0, t * 2.2)
            cx = int(stage.left + 120 + pounce * 145)
            cy = int(stage.centery + 25 - math.sin(pounce * math.pi) * 45)
            pygame.draw.ellipse(self.screen, main_col, (cx - 22, cy - 12, 44, 24))
            pygame.draw.circle(self.screen, main_col, (cx + 18, cy - 10), 14)
            pygame.draw.circle(self.screen, (235, 35, 35), (cx + 23, cy - 11), 3)

            recoil = int(math.sin(t * 25.0) * 5) if t > 0.45 else 0
            mx, my = stage.right - 135 + recoil, stage.centery + 10
            pygame.draw.circle(self.screen, (245, 205, 175), (mx, my - 15), 16)
            pygame.draw.rect(self.screen, (55, 120, 195), (mx - 14, my + 2, 28, 42), border_radius=5)

            if t > 0.35:
                for offset in (-12, 0, 12):
                    pygame.draw.line(
                        self.screen, (225, 30, 30),
                        (mx - 28 + offset, my - 25), (mx + 12 + offset, my + 25), 4
                    )
                ouch = self.bold_font.render("ADUH! DICAKAR!", True, (210, 30, 30))
                self.screen.blit(ouch, (mx - 55, my - 58))

    def draw_onboarding_ui(self):
        box = pygame.Rect(40, HEIGHT - 155, WIDTH - 80, 135)
        pygame.draw.rect(self.screen, CARD_BG, box, border_radius=8)
        pygame.draw.rect(self.screen, BLACK, box, 3, border_radius=8)
        self.screen.blit(self.bapak_kos.portrait, (box.left + 16, box.top + 35))
        self.screen.blit(self.bold_font.render("Bapak Kos", True, BLACK), (box.left + 96, box.top + 14))

        if self.onboarding_step == 0:
            self.screen.blit(self.font.render("Welcome! Nama kamu siapa?", True, BLACK), (box.left + 96, box.top + 42))
            inp_box = pygame.Rect(box.left + 96, box.top + 72, 320, 32)
            self.name_input_box.draw(self.screen, self.font, inp_box, active=True)
            self.screen.blit(self.font.render("[Enter] Konfirmasi", True, BLACK), (inp_box.right + 14, inp_box.top + 6))
        else:
            self.screen.blit(self.font.render("Kamu mas atau mbak? (Gunakan Panah Kiri/Kanan)", True, BLACK), (box.left + 96, box.top + 42))
            opt_mas = "[ Mas (Denji) ]" if self.selected_gender == "Mas" else "  Mas (Denji)  "
            opt_mbak = "[ Mbak (Power) ]" if self.selected_gender == "Mbak" else "  Mbak (Power)  "
            self.screen.blit(self.bold_font.render(f"{opt_mas}      {opt_mbak}", True, (40, 95, 175)), (box.left + 96, box.top + 78))

    def draw_proximity_prompts(self):
        if self.state != "PLAYING" or self.courier.is_delivering_busy:
            return

        if self.player.is_sitting:
            badge = self.small_font.render("[E / Spasi / Gerak] Berdiri dari Kursi", True, WHITE)
            bg = pygame.Rect(self.player.rect.centerx - badge.get_width() // 2 - 6, self.player.rect.top - 30, badge.get_width() + 12, 22)
            pygame.draw.rect(self.screen, (55, 120, 195), bg, border_radius=4)
            self.screen.blit(badge, (bg.left + 6, bg.top + 3))
            return

        nearby_objs = self.get_nearby_interactive_objects()
        if len(nearby_objs) >= 2:
            badge = self.small_font.render("[E / Spasi] Pilih Objek", True, WHITE)
            bg = pygame.Rect(self.player.rect.centerx - badge.get_width() // 2 - 6, self.player.rect.top - 30, badge.get_width() + 12, 22)
            pygame.draw.rect(self.screen, (55, 120, 195), bg, border_radius=4)
            self.screen.blit(badge, (bg.left + 6, bg.top + 3))
        elif self.is_near_chair():
            badge = self.small_font.render("[E / Spasi / Klik] Duduk di Kursi", True, WHITE)
            bg = pygame.Rect(self.room.chair_rect.centerx - badge.get_width() // 2 - 6, 362, badge.get_width() + 12, 22)
            pygame.draw.rect(self.screen, BLACK, bg, border_radius=4)
            self.screen.blit(badge, (bg.left + 6, bg.top + 3))
        elif self.is_near_desk():
            badge = self.small_font.render("[E / Spasi / Klik] Buka Laptop", True, WHITE)
            bg = pygame.Rect(self.room.laptop_rect.centerx - badge.get_width() // 2 - 6, 326, badge.get_width() + 12, 22)
            pygame.draw.rect(self.screen, BLACK, bg, border_radius=4)
            self.screen.blit(badge, (bg.left + 6, bg.top + 3))
        elif self.is_near_bed():
            badge = self.small_font.render("[E / Spasi / Klik] Tidur di Kasur", True, WHITE)
            bg = pygame.Rect(self.room.bed_rect.centerx - badge.get_width() // 2 - 6, 350, badge.get_width() + 12, 22)
            pygame.draw.rect(self.screen, BLACK, bg, border_radius=4)
            self.screen.blit(badge, (bg.left + 6, bg.top + 3))
        elif self.is_near_wardrobe():
            badge = self.small_font.render("[E / Spasi / Klik] Buka Lemari", True, WHITE)
            bg = pygame.Rect(self.room.wardrobe_rect.centerx - badge.get_width() // 2 - 6, 228, badge.get_width() + 12, 22)
            pygame.draw.rect(self.screen, BLACK, bg, border_radius=4)
            self.screen.blit(badge, (bg.left + 6, bg.top + 3))

        near_cat = self.get_nearest_cat()
        if near_cat:
            if len(nearby_objs) < 2:
                badge = self.small_font.render("[Klik / E] To-Do List Kucing", True, WHITE)
                bg = pygame.Rect(near_cat.rect.centerx - badge.get_width() // 2 - 6, near_cat.rect.top - 26, badge.get_width() + 12, 22)
                pygame.draw.rect(self.screen, BLACK, bg, border_radius=4)
                self.screen.blit(badge, (bg.left + 6, bg.top + 3))

            meow_box = pygame.Rect(140, HEIGHT - 110, 520, 90)
            pygame.draw.rect(self.screen, CARD_BG, meow_box, border_radius=8)
            pygame.draw.rect(self.screen, BLACK, meow_box, 2, border_radius=8)
            self.screen.blit(near_cat.portrait, (meow_box.left + 12, meow_box.top + 13))
            self.screen.blit(self.bold_font.render(f"Tugas: {near_cat.task['title']} ({near_cat.variant})", True, BLACK), (meow_box.left + 88, meow_box.top + 14))
            meow_text = MEOW_SOUNDS[near_cat.task["id"] % len(MEOW_SOUNDS)]
            self.screen.blit(self.font.render(f"\"{meow_text}\"", True, (90, 90, 100)), (meow_box.left + 88, meow_box.top + 44))


if __name__ == "__main__":
    KosKucingGame().run()