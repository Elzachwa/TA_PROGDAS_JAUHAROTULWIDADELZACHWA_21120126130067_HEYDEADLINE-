# ui.py
import pygame
import random
from datetime import datetime, timedelta
from settings import (
    WIDTH, HEIGHT, WHITE, BLACK, GRAY, DARK_GRAY, GOLD_COLOR,
    CARD_BG, EISENHOWER_CATEGORIES, CAT_VARIANTS,
    FURNITURE_PRICES, FURNITURE_INFO, OUTFIT_PRICES, OUTFIT_INFO
)
from entities import create_portrait_surface, draw_outfit_torso

_INTERNAL_CLIPBOARD = ""


def _set_clipboard(text):
    global _INTERNAL_CLIPBOARD
    _INTERNAL_CLIPBOARD = text
    try:
        put_text = getattr(pygame.scrap, "put_text", None)
        if callable(put_text):
            put_text(text)
    except Exception:
        pass


def _get_clipboard():
    try:
        get_text = getattr(pygame.scrap, "get_text", None)
        if callable(get_text):
            val = get_text()
        if val:
            return val
    except Exception:
        pass
    return _INTERNAL_CLIPBOARD


class TextInputBox:
    """Kotak input teks interaktif dengan kursor mouse, drag-select, Ctrl+A, dan key-repeat."""
    def __init__(self, text="", max_len=64, placeholder=""):
        self.text = str(text)
        self.max_len = max_len
        self.placeholder = placeholder
        self.cursor = len(self.text)
        self.sel_start = None
        self.dragging = False
        self.scroll_x = 0
        self.rect = pygame.Rect(0, 0, 100, 28)

    def set_text(self, new_text, move_cursor_end=True):
        self.text = str(new_text)[:self.max_len]
        self.sel_start = None
        self.dragging = False
        self.cursor = len(self.text) if move_cursor_end else min(self.cursor, len(self.text))
        self.scroll_x = 0

    def has_selection(self):
        return self.sel_start is not None and self.sel_start != self.cursor

    def get_selection_range(self):
        if not self.has_selection():
            return self.cursor, self.cursor
        return min(self.sel_start, self.cursor), max(self.sel_start, self.cursor)

    def delete_selection(self):
        if not self.has_selection():
            return False
        s0, s1 = self.get_selection_range()
        self.text = self.text[:s0] + self.text[s1:]
        self.cursor = s0
        self.sel_start = None
        return True

    def select_all(self):
        self.sel_start = 0
        self.cursor = len(self.text)

    def clear_selection(self):
        self.sel_start = None

    def _index_from_mouse_x(self, mx, font, pad_x=8):
        rel_x = mx - (self.rect.left + pad_x) + self.scroll_x
        if rel_x <= 0 or not self.text:
            return 0
        for i in range(1, len(self.text) + 1):
            prev_w = font.size(self.text[:i - 1])[0]
            curr_w = font.size(self.text[:i])[0]
            if rel_x < (prev_w + curr_w) / 2.0:
                return i - 1
        return len(self.text)

    def _update_scroll(self, font, pad_x=8):
        inner_w = max(20, self.rect.width - pad_x * 2)
        cursor_px = font.size(self.text[:self.cursor])[0]
        if cursor_px - self.scroll_x > inner_w - 4:
            self.scroll_x = cursor_px - inner_w + 4
        elif cursor_px - self.scroll_x < 0:
            self.scroll_x = cursor_px
        max_scroll = max(0, font.size(self.text)[0] - inner_w + 4)
        self.scroll_x = max(0, min(max_scroll, self.scroll_x))

    def handle_mouse_event(self, event, font, active=True):
        """Mengembalikan True jika klik mouse mengenai kotak input ini."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                idx = self._index_from_mouse_x(event.pos[0], font)
                mods = pygame.key.get_mods()
                if mods & pygame.KMOD_SHIFT:
                    if self.sel_start is None:
                        self.sel_start = self.cursor
                    self.cursor = idx
                else:
                    self.cursor = idx
                    self.sel_start = idx
                self.dragging = True
                self._update_scroll(font)
                return True
            else:
                self.dragging = False
        elif event.type == pygame.MOUSEMOTION:
            if active and self.dragging:
                idx = self._index_from_mouse_x(event.pos[0], font)
                self.cursor = idx
                self._update_scroll(font)
                return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.dragging:
                self.dragging = False
                if self.sel_start == self.cursor:
                    self.sel_start = None
                return True
        return False

    def handle_keydown(self, event, font):
        """Memproses pengetikan, seleksi Ctrl+A, Copy/Paste, Backspace/Delete, dan panah."""
        mods = event.mod
        ctrl = bool(mods & pygame.KMOD_CTRL)
        shift = bool(mods & pygame.KMOD_SHIFT)

        if ctrl:
            if event.key == pygame.K_a:
                self.select_all()
                self._update_scroll(font)
                return True
            elif event.key == pygame.K_c:
                if self.has_selection():
                    s0, s1 = self.get_selection_range()
                    _set_clipboard(self.text[s0:s1])
                return True
            elif event.key == pygame.K_x:
                if self.has_selection():
                    s0, s1 = self.get_selection_range()
                    _set_clipboard(self.text[s0:s1])
                    self.delete_selection()
                    self._update_scroll(font)
                return True
            elif event.key == pygame.K_v:
                pasted = _get_clipboard().replace("\r", " ").replace("\n", " ")
                if pasted:
                    self.delete_selection()
                    space_left = max(0, self.max_len - len(self.text))
                    insert_str = pasted[:space_left]
                    self.text = self.text[:self.cursor] + insert_str + self.text[self.cursor:]
                    self.cursor += len(insert_str)
                    self._update_scroll(font)
                return True

        if event.key == pygame.K_LEFT:
            if shift:
                if self.sel_start is None:
                    self.sel_start = self.cursor
                self.cursor = max(0, self.cursor - 1)
            else:
                if self.has_selection():
                    s0, _ = self.get_selection_range()
                    self.cursor = s0
                    self.clear_selection()
                else:
                    self.cursor = max(0, self.cursor - 1)
            self._update_scroll(font)
            return True

        elif event.key == pygame.K_RIGHT:
            if shift:
                if self.sel_start is None:
                    self.sel_start = self.cursor
                self.cursor = min(len(self.text), self.cursor + 1)
            else:
                if self.has_selection():
                    _, s1 = self.get_selection_range()
                    self.cursor = s1
                    self.clear_selection()
                else:
                    self.cursor = min(len(self.text), self.cursor + 1)
            self._update_scroll(font)
            return True

        elif event.key == pygame.K_HOME:
            if shift:
                if self.sel_start is None:
                    self.sel_start = self.cursor
            else:
                self.clear_selection()
            self.cursor = 0
            self._update_scroll(font)
            return True

        elif event.key == pygame.K_END:
            if shift:
                if self.sel_start is None:
                    self.sel_start = self.cursor
            else:
                self.clear_selection()
            self.cursor = len(self.text)
            self._update_scroll(font)
            return True

        elif event.key == pygame.K_BACKSPACE:
            if not self.delete_selection() and self.cursor > 0:
                self.text = self.text[:self.cursor - 1] + self.text[self.cursor:]
                self.cursor -= 1
            self._update_scroll(font)
            return True

        elif event.key == pygame.K_DELETE:
            if not self.delete_selection() and self.cursor < len(self.text):
                self.text = self.text[:self.cursor] + self.text[self.cursor + 1:]
            self._update_scroll(font)
            return True

        elif event.unicode and event.unicode.isprintable() and not ctrl and not (mods & pygame.KMOD_ALT):
            if self.has_selection():
                self.delete_selection()
            if len(self.text) < self.max_len:
                self.text = self.text[:self.cursor] + event.unicode + self.text[self.cursor:]
                self.cursor += len(event.unicode)
                self._update_scroll(font)
            return True

        return False

    def draw(self, surface, font, box_rect, active=False):
        self.rect = pygame.Rect(box_rect)
        pad_x = 8
        border_col = (55, 120, 195) if active else GRAY
        pygame.draw.rect(surface, WHITE, self.rect, border_radius=5)
        pygame.draw.rect(surface, border_col, self.rect, 2, border_radius=5)

        inner_w = max(10, self.rect.width - pad_x * 2)
        clip_area = pygame.Rect(self.rect.left + pad_x - 2, self.rect.top + 2, inner_w + 4, self.rect.height - 4)
        prev_clip = surface.get_clip()
        surface.set_clip(clip_area)

        text_y = self.rect.top + max(2, (self.rect.height - font.get_height()) // 2)

        if self.text:
            if active and self.has_selection():
                s0, s1 = self.get_selection_range()
                x0 = self.rect.left + pad_x - self.scroll_x + font.size(self.text[:s0])[0]
                x1 = self.rect.left + pad_x - self.scroll_x + font.size(self.text[:s1])[0]
                sel_rect = pygame.Rect(x0, self.rect.top + 4, max(2, x1 - x0), self.rect.height - 8)
                pygame.draw.rect(surface, (175, 212, 252), sel_rect, border_radius=2)

            txt_surf = font.render(self.text, True, BLACK)
            surface.blit(txt_surf, (self.rect.left + pad_x - self.scroll_x, text_y))
        elif self.placeholder:
            ph_surf = font.render(self.placeholder, True, GRAY)
            surface.blit(ph_surf, (self.rect.left + pad_x, text_y))

        if active and ((pygame.time.get_ticks() // 500) % 2 == 0):
            cx = self.rect.left + pad_x - self.scroll_x + font.size(self.text[:self.cursor])[0]
            pygame.draw.line(surface, (30, 75, 150), (cx, self.rect.top + 5), (cx, self.rect.bottom - 5), 2)

        surface.set_clip(prev_clip)


def draw_wrapped_text(surface, text, font, color, rect, line_spacing=4):
    words = text.split(" ")
    lines = []
    current = ""
    for w in words:
        test = f"{current} {w}".strip()
        if font.size(test)[0] <= rect.width:
            current = test
        else:
            lines.append(current)
            current = w
    if current:
        lines.append(current)

    y = rect.top
    for line in lines:
        if y + font.get_height() > rect.bottom:
            break
        surface.blit(font.render(line, True, color), (rect.left, y))
        y += font.get_height() + line_spacing


class DialogManager:
    def __init__(self):
        self.queue = []

    @property
    def is_active(self):
        return len(self.queue) > 0

    def push(self, speaker, portrait, text):
        self.queue.append((speaker, portrait, text))

    def advance(self):
        if self.queue:
            self.queue.pop(0)

    def draw(self, surface, font, bold_font):
        if not self.queue:
            return
        speaker, portrait, text = self.queue[0]
        box = pygame.Rect(40, HEIGHT - 145, WIDTH - 80, 125)
        pygame.draw.rect(surface, CARD_BG, box, border_radius=8)
        pygame.draw.rect(surface, BLACK, box, 3, border_radius=8)

        surface.blit(portrait, (box.left + 16, box.top + 30))
        surface.blit(bold_font.render(speaker, True, (40, 75, 140)), (box.left + 96, box.top + 14))

        text_area = pygame.Rect(box.left + 96, box.top + 42, box.width - 115, 65)
        draw_wrapped_text(surface, text, font, BLACK, text_area)

        hint = font.render("[Enter / Spasi / Klik] Lanjut", True, DARK_GRAY)
        surface.blit(hint, (box.right - hint.get_width() - 14, box.bottom - 24))


class ObjectPickerModal:
    """Jendela pilihan objek berdekatan tanpa teks judul, hanya kotak rounded dengan ikon objek."""
    def __init__(self):
        self.options = []
        self.selected_idx = 0
        self.card_rects = []

    def open(self, options):
        self.options = options
        self.selected_idx = 0
        self.card_rects = []

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            for idx, r in enumerate(self.card_rects):
                if r.collidepoint(mx, my):
                    return ("select", self.options[idx])
            return "close"
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_ESCAPE):
                return "close"
            elif event.key in (pygame.K_RIGHT, pygame.K_d, pygame.K_DOWN):
                self.selected_idx = (self.selected_idx + 1) % len(self.options)
            elif event.key in (pygame.K_LEFT, pygame.K_a, pygame.K_UP):
                self.selected_idx = (self.selected_idx - 1) % len(self.options)
            elif event.key in (pygame.K_RETURN, pygame.K_e) and not getattr(event, "repeat", False):
                return ("select", self.options[self.selected_idx])
        return None

    def _draw_object_icon(self, surface, opt, cx, cy):
        obj_type = opt["type"]
        if obj_type == "cat":
            variant = opt["cat"].variant
            main_col, sub_col = CAT_VARIANTS.get(variant, ((235, 130, 45), (210, 100, 25)))
            pygame.draw.polygon(surface, main_col, [(cx - 22, cy - 8), (cx - 17, cy - 28), (cx - 4, cy - 14)])
            pygame.draw.polygon(surface, sub_col, [(cx + 22, cy - 8), (cx + 17, cy - 28), (cx + 4, cy - 14)])
            pygame.draw.circle(surface, main_col, (cx, cy + 4), 22)
            if variant in ("Belang Telon", "Hitam-Putih", "Siam", "Kuning-Putih"):
                pygame.draw.circle(surface, sub_col, (cx + 8, cy + 4), 10)
            eye_col = (245, 210, 60) if variant == "Hitam" else BLACK
            pygame.draw.circle(surface, eye_col, (cx - 8, cy + 1), 3)
            pygame.draw.circle(surface, eye_col, (cx + 8, cy + 1), 3)
            pygame.draw.polygon(surface, (235, 130, 145), [(cx - 3, cy + 8), (cx + 3, cy + 8), (cx, cy + 12)])

        elif obj_type == "laptop":
            pygame.draw.rect(surface, (55, 60, 72), (cx - 24, cy - 20, 48, 30), border_radius=4)
            pygame.draw.rect(surface, (140, 215, 250), (cx - 20, cy - 16, 40, 22), border_radius=2)
            pygame.draw.polygon(surface, (85, 90, 105), [(cx - 30, cy + 16), (cx + 30, cy + 16), (cx + 24, cy + 10), (cx - 24, cy + 10)])
            pygame.draw.rect(surface, (45, 50, 60), (cx - 30, cy + 16, 60, 4), border_radius=2)

        elif obj_type == "chair":
            pygame.draw.rect(surface, (65, 115, 185), (cx - 14, cy - 24, 7, 28), border_radius=3)
            pygame.draw.rect(surface, (65, 115, 185), (cx - 14, cy - 2, 28, 8), border_radius=3)
            pygame.draw.line(surface, DARK_GRAY, (cx, cy + 6), (cx, cy + 22), 4)
            pygame.draw.line(surface, DARK_GRAY, (cx - 12, cy + 23), (cx + 12, cy + 23), 4)

        elif obj_type == "wardrobe":
            pygame.draw.rect(surface, (135, 88, 52), (cx - 20, cy - 26, 40, 52), border_radius=3)
            pygame.draw.rect(surface, BLACK, (cx - 20, cy - 26, 40, 52), 2, border_radius=3)
            pygame.draw.line(surface, BLACK, (cx, cy - 26), (cx, cy + 26), 2)
            pygame.draw.rect(surface, (185, 220, 240), (cx - 15, cy - 20, 11, 28))
            pygame.draw.circle(surface, (235, 195, 75), (cx - 4, cy + 2), 2)
            pygame.draw.circle(surface, (235, 195, 75), (cx + 4, cy + 2), 2)

        elif obj_type == "bed":
            pygame.draw.rect(surface, (120, 80, 50), (cx - 28, cy - 14, 8, 32), border_radius=2)
            pygame.draw.rect(surface, (120, 80, 50), (cx - 28, cy + 4, 56, 14), border_radius=2)
            pygame.draw.rect(surface, (100, 155, 210), (cx - 20, cy - 4, 48, 12), border_radius=2)
            pygame.draw.rect(surface, WHITE, (cx - 19, cy - 10, 16, 8), border_radius=3)
            pygame.draw.rect(surface, BLACK, (cx - 28, cy - 4, 56, 22), 2, border_radius=2)

    def draw(self, surface):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 115))
        surface.blit(overlay, (0, 0))

        count = len(self.options)
        card_w, card_h = 96, 96
        gap = 18
        total_w = count * card_w + (count - 1) * gap
        start_x = (WIDTH - total_w) // 2
        cy = HEIGHT // 2

        self.card_rects = []
        for idx, opt in enumerate(self.options):
            r = pygame.Rect(start_x + idx * (card_w + gap), cy - card_h // 2, card_w, card_h)
            self.card_rects.append(r)
            is_sel = (idx == self.selected_idx)
            bg = (255, 252, 242) if is_sel else (238, 234, 224)
            border = (55, 135, 215) if is_sel else (95, 90, 85)
            bw = 4 if is_sel else 2
            pygame.draw.rect(surface, bg, r, border_radius=16)
            pygame.draw.rect(surface, border, r, bw, border_radius=16)
            self._draw_object_icon(surface, opt, r.centerx, r.centery)


class WallEisenhowerDisplay:
    """Papan pajangan dinding yang menampilkan urutan prioritas #1 sampai #4."""
    def __init__(self):
        self.rect = pygame.Rect(45, 70, 195, 165)

    def draw(self, surface, tasks, small_font):
        pygame.draw.rect(surface, (245, 240, 225), self.rect, border_radius=6)
        pygame.draw.rect(surface, (110, 75, 45), self.rect, 4, border_radius=6)
        title = small_font.render("Pajangan Prioritas (7 Hari)", True, BLACK)
        surface.blit(title, (self.rect.left + 10, self.rect.top + 8))

        positions = [(58, 32), (148, 32), (58, 98), (148, 98)]
        for idx in range(4):
            fx = self.rect.left + positions[idx][0] - 45
            fy = self.rect.top + positions[idx][1]
            frame = pygame.Rect(fx, fy, 80, 58)
            rank_num = idx + 1
            if idx < len(tasks):
                t = tasks[idx]
                prio_val = int(t.get("priority", 4))
                cat_info = EISENHOWER_CATEGORIES.get(prio_val, EISENHOWER_CATEGORIES[4])
                pygame.draw.rect(surface, cat_info["color"], frame, border_radius=4)
                mini_portrait = pygame.transform.smoothscale(
                    create_portrait_surface("cat", t["cat_color"]), (32, 32)
                )
                surface.blit(mini_portrait, (fx + 6, fy + 6))
                lbl = small_font.render(f"#{rank_num}", True, WHITE)
                surface.blit(lbl, (fx + 44, fy + 12))
                name_short = small_font.render(t["title"][:9], True, WHITE)
                surface.blit(name_short, (fx + 6, fy + 40))
            else:
                pygame.draw.rect(surface, (215, 210, 195), frame, 1, border_radius=4)
                empty = small_font.render(f"#{rank_num} Kosong", True, GRAY)
                surface.blit(empty, (fx + 10, fy + 22))


class TaskDetailCard:
    def draw(self, surface, task, font, bold_font):
        if not task:
            return
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 110))
        surface.blit(overlay, (0, 0))

        card = pygame.Rect(170, 130, 460, 330)
        cat_meta = EISENHOWER_CATEGORIES[task["priority"]]
        pygame.draw.rect(surface, CARD_BG, card, border_radius=10)
        pygame.draw.rect(surface, cat_meta["color"], card, 4, border_radius=10)

        header = pygame.Rect(card.left, card.top, card.width, 40)
        pygame.draw.rect(surface, cat_meta["color"], header, border_top_left_radius=8, border_top_right_radius=8)
        cat_txt = bold_font.render(f"Prioritas {task['priority']}: {cat_meta['label']}", True, WHITE)
        surface.blit(cat_txt, (card.left + 16, card.top + 10))

        portrait = create_portrait_surface("cat", task["cat_color"])
        surface.blit(portrait, (card.left + 20, card.top + 56))

        surface.blit(bold_font.render(f"Kucing / Tugas: {task['title']}", True, BLACK), (card.left + 100, card.top + 58))
        surface.blit(font.render(f"Ditambahkan : {task['created_at']}", True, DARK_GRAY), (card.left + 100, card.top + 86))
        surface.blit(font.render(f"Batas Waktu : {task['deadline']} WIB", True, (180, 40, 40)), (card.left + 100, card.top + 110))

        surface.blit(bold_font.render("Deskripsi Tugas:", True, BLACK), (card.left + 20, card.top + 140))
        desc_rect = pygame.Rect(card.left + 20, card.top + 168, card.width - 40, 110)
        pygame.draw.rect(surface, WHITE, desc_rect, border_radius=6)
        draw_wrapped_text(surface, task["description"], font, BLACK, desc_rect.inflate(-12, -12))

        close_txt = font.render("Tekan [E / Spasi / Esc] untuk kembali", True, DARK_GRAY)
        surface.blit(close_txt, (card.centerx - close_txt.get_width() // 2, card.bottom - 32))


class SubtaskSetupModal:
    """Jendela Kucing otomatis muncul saat kucing baru tiba untuk memecah tugas menjadi 3 tugas kecil."""
    EXAMPLES = [
        [
            "Mengambil buku dan alat tulis",
            "Membuka media belajar",
            "Menulis materinya",
        ],
        [
            "Menulis materi pertama",
            "Menulis materi kedua",
            "Mengerjakan PR/soal",
        ],
    ]

    def __init__(self, data_manager):
        self.dm = data_manager
        self.task = None
        self.input_boxes = [
            TextInputBox(max_len=48, placeholder=f"Contoh: {self.EXAMPLES[0][i]}")
            for i in range(3)
        ]
        self.field_idx = 0
        self.ex1_btn = pygame.Rect(0, 0, 0, 0)
        self.ex2_btn = pygame.Rect(0, 0, 0, 0)
        self.save_btn = pygame.Rect(0, 0, 0, 0)
        self.font = pygame.font.SysFont("arial", 16)

    def open_for_task(self, task):
        self.task = task
        for box in self.input_boxes:
            box.set_text("")
        self.field_idx = 0

    def _focus_field(self, new_idx):
        for i, box in enumerate(self.input_boxes):
            if i != new_idx:
                box.clear_selection()
                box.dragging = False
        self.field_idx = new_idx

    def _submit(self):
        final_items = []
        for idx, box in enumerate(self.input_boxes):
            cleaned = box.text.strip()
            if not cleaned:
                cleaned = self.EXAMPLES[0][idx]
            final_items.append(cleaned)
        self.dm.set_task_subtasks(self.task["id"], final_items)
        self.dm.pending_subtask_task_id = None
        return True

    def handle_event(self, event):
        if not self.task:
            return False

        if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION, pygame.MOUSEBUTTONUP):
            for i, box in enumerate(self.input_boxes):
                if box.handle_mouse_event(event, self.font, active=(self.field_idx == i)):
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        self._focus_field(i)
                    return False

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                if self.ex1_btn.collidepoint(mx, my):
                    for i, val in enumerate(self.EXAMPLES[0]):
                        self.input_boxes[i].set_text(val)
                    return False
                if self.ex2_btn.collidepoint(mx, my):
                    for i, val in enumerate(self.EXAMPLES[1]):
                        self.input_boxes[i].set_text(val)
                    return False
                if self.save_btn.collidepoint(mx, my):
                    return self._submit()

        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_DOWN, pygame.K_TAB):
                self._focus_field((self.field_idx + 1) % 3)
            elif event.key == pygame.K_UP:
                self._focus_field((self.field_idx - 1) % 3)
            elif event.key == pygame.K_RETURN and not getattr(event, "repeat", False):
                if self.field_idx < 2:
                    self._focus_field(self.field_idx + 1)
                else:
                    return self._submit()
            else:
                self.input_boxes[self.field_idx].handle_keydown(event, self.font)
        return False

    def draw(self, surface, font, bold_font):
        if not self.task:
            return
        self.font = font
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 135))
        surface.blit(overlay, (0, 0))

        panel = pygame.Rect(105, 52, 590, 496)
        pygame.draw.rect(surface, CARD_BG, panel, border_radius=12)
        pygame.draw.rect(surface, (235, 135, 45), panel, 4, border_radius=12)

        header = pygame.Rect(panel.left, panel.top, panel.width, 46)
        pygame.draw.rect(surface, (235, 135, 45), header, border_top_left_radius=9, border_top_right_radius=9)
        title = bold_font.render(f"Kucing Baru Tiba: {self.task['title']} ({self.task['cat_color']})", True, WHITE)
        surface.blit(title, (panel.left + 18, panel.top + 13))

        portrait = create_portrait_surface("cat", self.task["cat_color"])
        surface.blit(portrait, (panel.left + 20, panel.top + 58))

        inst_rect = pygame.Rect(panel.left + 98, panel.top + 58, panel.width - 118, 66)
        draw_wrapped_text(
            surface,
            "Pecah tugas utamamu menjadi 3 tugas kecil! Urutkan dari yang paling mudah, tingkat menengah, hingga penyelesaian tugas:",
            font, BLACK, inst_rect
        )

        ex_box = pygame.Rect(panel.left + 20, panel.top + 132, panel.width - 40, 74)
        pygame.draw.rect(surface, (240, 236, 224), ex_box, border_radius=6)
        pygame.draw.rect(surface, (195, 185, 165), ex_box, 1, border_radius=6)
        small_f = pygame.font.SysFont("arial", 12)
        surface.blit(small_f.render("Contoh 1: 1. Mengambil buku dan alat tulis  |  2. Membuka media belajar  |  3. Menulis materinya", True, DARK_GRAY), (ex_box.left + 10, ex_box.top + 8))
        surface.blit(small_f.render("Contoh 2: 1. Menulis materi pertama  |  2. Menulis materi kedua  |  3. Mengerjakan PR/soal", True, DARK_GRAY), (ex_box.left + 10, ex_box.top + 26))

        self.ex1_btn = pygame.Rect(ex_box.left + 10, ex_box.top + 45, 125, 22)
        self.ex2_btn = pygame.Rect(ex_box.left + 145, ex_box.top + 45, 125, 22)
        pygame.draw.rect(surface, (75, 135, 200), self.ex1_btn, border_radius=4)
        pygame.draw.rect(surface, (75, 135, 200), self.ex2_btn, border_radius=4)
        surface.blit(small_f.render("Pakai Contoh 1", True, WHITE), (self.ex1_btn.left + 20, self.ex1_btn.top + 4))
        surface.blit(small_f.render("Pakai Contoh 2", True, WHITE), (self.ex2_btn.left + 20, self.ex2_btn.top + 4))

        step_labels = [
            "1. Tugas Kecil 1 (Langkah Mudah - Hadiah: Makan Kucing)",
            "2. Tugas Kecil 2 (Tingkat Menengah - Hadiah: Minum Kucing)",
            "3. Tugas Kecil 3 (Penyelesaian Tugas - Hadiah: Mini-Game)",
        ]
        for idx in range(3):
            y = panel.top + 218 + idx * 68
            surface.blit(bold_font.render(step_labels[idx], True, BLACK), (panel.left + 20, y))
            box = pygame.Rect(panel.left + 20, y + 22, panel.width - 40, 32)
            self.input_boxes[idx].draw(surface, font, box, active=(self.field_idx == idx))

        self.save_btn = pygame.Rect(panel.centerx - 125, panel.bottom - 52, 250, 38)
        pygame.draw.rect(surface, (40, 165, 85), self.save_btn, border_radius=6)
        btn_lbl = bold_font.render("Simpan 3 Tugas Kecil (Enter)", True, WHITE)
        surface.blit(btn_lbl, (self.save_btn.centerx - btn_lbl.get_width() // 2, self.save_btn.top + 9))


class CatTodoModal:
    """Jendela To-Do List berhias kotak centang + pop-up konfirmasi Ya / Tidak saat kucing diklik."""
    def __init__(self, data_manager):
        self.dm = data_manager
        self.task = None
        self.confirm_idx = None
        self.info_msg = ""
        self.checkbox_rects = []
        self.detail_btn = pygame.Rect(0, 0, 0, 0)
        self.close_btn = pygame.Rect(0, 0, 0, 0)
        self.yes_btn = pygame.Rect(0, 0, 0, 0)
        self.no_btn = pygame.Rect(0, 0, 0, 0)

    def open_for_task(self, task):
        self.task = task
        self.confirm_idx = None
        self.info_msg = ""

    def _try_select_subtask(self, idx):
        subs = self.task.get("subtasks", [])
        if idx >= len(subs) or subs[idx]["done"]:
            return
        if idx > 0 and not subs[idx - 1]["done"]:
            self.info_msg = f"Selesaikan Tugas Kecil {idx} terlebih dahulu ya!"
            return
        self.info_msg = ""
        self.confirm_idx = idx

    def handle_event(self, event):
        if not self.task:
            return None

        if self.confirm_idx is not None:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.yes_btn.collidepoint(event.pos):
                    chosen = self.confirm_idx
                    self.dm.mark_subtask_done(self.task["id"], chosen)
                    self.confirm_idx = None
                    return ("play_scene", chosen)
                elif self.no_btn.collidepoint(event.pos):
                    self.confirm_idx = None
                    return None
            elif event.type == pygame.KEYDOWN and not getattr(event, "repeat", False):
                if event.key in (pygame.K_y, pygame.K_RETURN):
                    chosen = self.confirm_idx
                    self.dm.mark_subtask_done(self.task["id"], chosen)
                    self.confirm_idx = None
                    return ("play_scene", chosen)
                elif event.key in (pygame.K_n, pygame.K_ESCAPE, pygame.K_SPACE):
                    self.confirm_idx = None
                    return None
            return None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            for idx, rect in enumerate(self.checkbox_rects):
                if rect.collidepoint(mx, my):
                    self._try_select_subtask(idx)
                    return None
            if self.detail_btn.collidepoint(mx, my):
                return "open_detail"
            if self.close_btn.collidepoint(mx, my):
                return "close"

        elif event.type == pygame.KEYDOWN and not getattr(event, "repeat", False):
            if event.key in (pygame.K_ESCAPE, pygame.K_SPACE):
                return "close"
            elif event.key == pygame.K_i:
                return "open_detail"
            elif event.unicode in ("1", "2", "3"):
                self._try_select_subtask(int(event.unicode) - 1)

        return None

    def draw(self, surface, font, bold_font):
        if not self.task:
            return
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 125))
        surface.blit(overlay, (0, 0))

        panel = pygame.Rect(130, 85, 540, 425)
        cat_meta = EISENHOWER_CATEGORIES[self.task["priority"]]
        pygame.draw.rect(surface, CARD_BG, panel, border_radius=12)
        pygame.draw.rect(surface, cat_meta["color"], panel, 4, border_radius=12)

        header = pygame.Rect(panel.left, panel.top, panel.width, 46)
        pygame.draw.rect(surface, cat_meta["color"], header, border_top_left_radius=9, border_top_right_radius=9)
        hdr_txt = bold_font.render(f"To-Do List Kucing: {self.task['title']}", True, WHITE)
        surface.blit(hdr_txt, (panel.left + 18, panel.top + 13))

        portrait = create_portrait_surface("cat", self.task["cat_color"])
        surface.blit(portrait, (panel.left + 20, panel.top + 58))
        surface.blit(bold_font.render(f"Kucing {self.task['cat_color']}  •  {cat_meta['label']}", True, BLACK), (panel.left + 96, panel.top + 64))
        surface.blit(font.render(f"Deadline: {self.task['deadline']} WIB", True, (180, 45, 45)), (panel.left + 96, panel.top + 92))

        self.checkbox_rects = []
        subs = self.task.get("subtasks", [])
        reward_tags = ["[Makan Kucing]", "[Minum Kucing]", "[Mini-Game & Selesai]"]
        for idx, sub in enumerate(subs):
            row = pygame.Rect(panel.left + 20, panel.top + 136 + idx * 66, panel.width - 40, 54)
            self.checkbox_rects.append(row)
            is_done = sub["done"]

            bg = (224, 245, 228) if is_done else WHITE
            border = (45, 165, 85) if is_done else (175, 170, 160)
            pygame.draw.rect(surface, bg, row, border_radius=8)
            pygame.draw.rect(surface, border, row, 2, border_radius=8)

            cb = pygame.Rect(row.left + 14, row.centery - 12, 24, 24)
            pygame.draw.rect(surface, (45, 165, 85) if is_done else WHITE, cb, border_radius=4)
            pygame.draw.rect(surface, BLACK, cb, 2, border_radius=4)
            if is_done:
                pygame.draw.lines(surface, WHITE, False, [(cb.left + 5, cb.centery), (cb.left + 10, cb.bottom - 5), (cb.right - 5, cb.top + 5)], 3)

            lbl_col = (85, 115, 90) if is_done else BLACK
            surface.blit(bold_font.render(f"{idx + 1}. {sub['text']}", True, lbl_col), (cb.right + 14, row.top + 8))
            tag_txt = "Selesai!" if is_done else f"Klik centang untuk mulai {reward_tags[idx]}"
            small_f = pygame.font.SysFont("arial", 12)
            surface.blit(small_f.render(tag_txt, True, (55, 115, 175) if not is_done else (45, 145, 75)), (cb.right + 14, row.top + 31))

        if self.info_msg:
            surface.blit(bold_font.render(self.info_msg, True, (200, 50, 50)), (panel.left + 20, panel.bottom - 80))

        self.detail_btn = pygame.Rect(panel.left + 20, panel.bottom - 48, 210, 34)
        self.close_btn = pygame.Rect(panel.right - 165, panel.bottom - 48, 145, 34)
        pygame.draw.rect(surface, (65, 120, 190), self.detail_btn, border_radius=6)
        pygame.draw.rect(surface, DARK_GRAY, self.close_btn, border_radius=6)
        surface.blit(font.render("Info Detail Tugas [I]", True, WHITE), (self.detail_btn.left + 32, self.detail_btn.top + 8))
        surface.blit(font.render("Tutup [Spasi/Esc]", True, WHITE), (self.close_btn.left + 12, self.close_btn.top + 8))

        if self.confirm_idx is not None:
            dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            dim.fill((0, 0, 0, 110))
            surface.blit(dim, (0, 0))

            pop = pygame.Rect(210, 215, 380, 170)
            pygame.draw.rect(surface, WHITE, pop, border_radius=10)
            pygame.draw.rect(surface, (235, 135, 45), pop, 3, border_radius=10)

            q_rect = pygame.Rect(pop.left + 20, pop.top + 24, pop.width - 40, 64)
            draw_wrapped_text(surface, "Apakah tugas kecil ini sudah benar-benar selesai?", bold_font, BLACK, q_rect)

            self.yes_btn = pygame.Rect(pop.left + 45, pop.bottom - 55, 125, 36)
            self.no_btn = pygame.Rect(pop.right - 170, pop.bottom - 55, 125, 36)
            pygame.draw.rect(surface, (40, 165, 85), self.yes_btn, border_radius=6)
            pygame.draw.rect(surface, (210, 65, 65), self.no_btn, border_radius=6)
            surface.blit(bold_font.render("Ya [Y]", True, WHITE), (self.yes_btn.left + 38, self.yes_btn.top + 8))
            surface.blit(bold_font.render("Tidak [N]", True, WHITE), (self.no_btn.left + 28, self.no_btn.top + 8))


class CatPlayMiniGame:
    """Mini-game singkat 10 detik bersama kucing (+2 poin tiap bola yang berhasil ditangkap)."""
    def __init__(self, data_manager):
        self.dm = data_manager
        self.cat_variant = "Oranye"
        self.task_title = ""
        self.player_x = 400.0
        self.score = 0
        self.target_score = 5
        self.bonus_points = 0
        self.time_left = 10.0
        self.items = []
        self.spawn_timer = 0.0
        self.failed = False
        self.retry_btn = pygame.Rect(320, 340, 160, 40)

    def start(self, task):
        self.cat_variant = task.get("cat_color", "Oranye")
        self.task_title = task.get("title", "")
        self.player_x = 400.0
        self.score = 0
        self.target_score = 5
        self.bonus_points = 0
        self.time_left = 10.0
        self.items = []
        self.spawn_timer = 0.15
        self.failed = False

    def handle_event(self, event):
        if self.failed and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.retry_btn.collidepoint(event.pos):
                self.failed = False
                self.score = 0
                self.time_left = 10.0
                self.items = []
        elif self.failed and event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            self.failed = False
            self.score = 0
            self.time_left = 10.0
            self.items = []

    def update(self, dt, keys):
        if self.failed:
            return None

        self.time_left -= dt
        if self.time_left <= 0:
            self.time_left = 0
            self.failed = True
            return None

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.player_x -= 360.0 * dt
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.player_x += 360.0 * dt
        self.player_x = max(170.0, min(630.0, self.player_x))

        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self.spawn_timer = 0.55
            ix = random.randint(180, 620)
            spd = random.randint(200, 270)
            self.items.append([float(ix), 155.0, float(spd)])

        catcher_rect = pygame.Rect(int(self.player_x) - 26, 425, 52, 34)
        remaining = []
        for item in self.items:
            item[1] += item[2] * dt
            item_rect = pygame.Rect(int(item[0]) - 10, int(item[1]) - 10, 20, 20)
            if catcher_rect.colliderect(item_rect):
                self.score += 1
                self.bonus_points += 2
                self.dm.add_points(2)
                if self.score >= self.target_score:
                    return "won"
            elif item[1] < 465:
                remaining.append(item)
        self.items = remaining
        return None

    def draw(self, surface, font, bold_font):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))

        arena = pygame.Rect(130, 90, 540, 410)
        pygame.draw.rect(surface, (245, 248, 255), arena, border_radius=12)
        pygame.draw.rect(surface, (65, 130, 205), arena, 4, border_radius=12)

        hdr = pygame.Rect(arena.left, arena.top, arena.width, 44)
        pygame.draw.rect(surface, (65, 130, 205), hdr, border_top_left_radius=9, border_top_right_radius=9)
        surface.blit(bold_font.render(f"Tangkap Bola ({self.score}/{self.target_score})  |  +{self.bonus_points} Poin", True, WHITE), (arena.left + 16, arena.top + 12))
        t_txt = bold_font.render(f"Waktu: {int(self.time_left) + 1}d" if self.time_left > 0 else "Waktu: 0d", True, (255, 240, 130))
        surface.blit(t_txt, (arena.right - t_txt.get_width() - 16, arena.top + 12))

        surface.blit(font.render("Gunakan [A / D] atau [Panah] untuk menangkap bola (+2 Poin/bola)!", True, DARK_GRAY), (arena.left + 48, arena.top + 52))

        pygame.draw.rect(surface, (220, 205, 180), (arena.left + 4, 460, arena.width - 8, 36), border_bottom_left_radius=9, border_bottom_right_radius=9)

        for ix, iy, _ in self.items:
            pygame.draw.circle(surface, (235, 95, 115), (int(ix), int(iy)), 11)
            pygame.draw.circle(surface, BLACK, (int(ix), int(iy)), 11, 1)
            pygame.draw.arc(surface, WHITE, (int(ix) - 7, int(iy) - 7, 14, 14), 0.3, 2.5, 2)

        main_col, sub_col = CAT_VARIANTS.get(self.cat_variant, ((235, 130, 45), (210, 100, 25)))
        cx, cy = int(self.player_x), 445
        pygame.draw.ellipse(surface, main_col, (cx - 18, cy - 16, 36, 22))
        pygame.draw.circle(surface, main_col, (cx, cy - 22), 12)
        pygame.draw.polygon(surface, main_col, [(cx - 11, cy - 28), (cx - 8, cy - 38), (cx - 2, cy - 30)])
        pygame.draw.polygon(surface, sub_col, [(cx + 11, cy - 28), (cx + 8, cy - 38), (cx + 2, cy - 30)])
        pygame.draw.circle(surface, BLACK, (cx - 4, cy - 22), 2)
        pygame.draw.circle(surface, BLACK, (cx + 4, cy - 22), 2)

        if self.failed:
            pygame.draw.rect(surface, WHITE, (230, 230, 340, 165), border_radius=10)
            pygame.draw.rect(surface, (215, 65, 65), (230, 230, 340, 165), 3, border_radius=10)
            m = bold_font.render("Waktu habis! Yuk coba tangkap lagi!", True, BLACK)
            surface.blit(m, (400 - m.get_width() // 2, 265))
            pygame.draw.rect(surface, (45, 165, 85), self.retry_btn, border_radius=6)
            r_lbl = bold_font.render("Coba Lagi (Enter)", True, WHITE)
            surface.blit(r_lbl, (self.retry_btn.centerx - r_lbl.get_width() // 2, self.retry_btn.top + 10))


class ShopModal:
    """Menu Toko untuk meningkatkan 7 furnitur (maks 3x) dan membeli pakaian baru."""
    FURNITURE_KEYS = ["kasur", "lemari", "meja", "kursi", "pintu", "jendela", "rak"]
    OUTFIT_KEYS = ["hoodie_oren", "almamater", "piyama_bintang", "jaket_street"]

    def __init__(self, data_manager):
        self.dm = data_manager
        self.tab = 0
        self.selected_idx = 0
        self.status_msg = ""
        self.tab_rects = []
        self.action_rects = []
        self.close_btn = pygame.Rect(0, 0, 0, 0)

    def open(self):
        self.tab = 0
        self.selected_idx = 0
        self.status_msg = ""

    def _trigger_buy(self, idx):
        if self.tab == 0:
            key = self.FURNITURE_KEYS[idx]
            _, msg = self.dm.upgrade_furniture(key)
            self.status_msg = msg
        else:
            key = self.OUTFIT_KEYS[idx]
            if key in self.dm.data.get("owned_outfits", []):
                self.dm.equip_outfit(key)
                self.status_msg = "Pakaian dipakai!"
            else:
                _, msg = self.dm.buy_outfit(key)
                self.status_msg = msg

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            for i, tr in enumerate(self.tab_rects):
                if tr.collidepoint(mx, my):
                    self.tab = i
                    self.selected_idx = 0
                    self.status_msg = ""
                    return None
            for idx, r in enumerate(self.action_rects):
                if r.collidepoint(mx, my):
                    self.selected_idx = idx
                    self._trigger_buy(idx)
                    return "outfit_changed" if self.tab == 1 else None
            if self.close_btn.collidepoint(mx, my):
                return "close"

        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_SPACE):
                return "close"
            elif event.key == pygame.K_TAB:
                self.tab = (self.tab + 1) % 2
                self.selected_idx = 0
                self.status_msg = ""
            else:
                max_len = len(self.FURNITURE_KEYS) if self.tab == 0 else len(self.OUTFIT_KEYS)
                if event.key == pygame.K_DOWN:
                    self.selected_idx = (self.selected_idx + 1) % max_len
                elif event.key == pygame.K_UP:
                    self.selected_idx = (self.selected_idx - 1) % max_len
                elif event.key == pygame.K_RETURN and not getattr(event, "repeat", False):
                    self._trigger_buy(self.selected_idx)
                    return "outfit_changed" if self.tab == 1 else None
        return None

    def draw(self, surface, font, bold_font):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 130))
        surface.blit(overlay, (0, 0))

        panel = pygame.Rect(85, 45, 630, 510)
        pygame.draw.rect(surface, CARD_BG, panel, border_radius=12)
        pygame.draw.rect(surface, GOLD_COLOR, panel, 3, border_radius=12)

        pts = self.dm.data.get("points", 0)
        surface.blit(bold_font.render("TOKO KOS KUCING", True, BLACK), (panel.left + 20, panel.top + 16))
        pts_badge = pygame.Rect(panel.right - 175, panel.top + 10, 155, 30)
        pygame.draw.rect(surface, (45, 50, 65), pts_badge, border_radius=6)
        surface.blit(bold_font.render(f"Poin: {pts}", True, GOLD_COLOR), (pts_badge.left + 16, pts_badge.top + 6))

        self.tab_rects = []
        tab_names = ["Upgrade Furnitur (7 Item)", "Toko Pakaian"]
        for i, name in enumerate(tab_names):
            tr = pygame.Rect(panel.left + 20 + i * 235, panel.top + 48, 225, 30)
            self.tab_rects.append(tr)
            pygame.draw.rect(surface, (55, 120, 195) if self.tab == i else (210, 205, 195), tr, border_radius=6)
            surface.blit(bold_font.render(name, True, WHITE if self.tab == i else BLACK), (tr.left + 14, tr.top + 6))

        self.action_rects = []
        small_f = pygame.font.SysFont("arial", 12)

        if self.tab == 0:
            levels = self.dm.data["furniture_levels"]
            for idx, key in enumerate(self.FURNITURE_KEYS):
                row = pygame.Rect(panel.left + 20, panel.top + 88 + idx * 51, panel.width - 40, 45)
                self.action_rects.append(row)
                bg = (228, 238, 252) if idx == self.selected_idx else WHITE
                pygame.draw.rect(surface, bg, row, border_radius=6)
                pygame.draw.rect(surface, (180, 175, 165), row, 1, border_radius=6)

                cur_lvl = levels.get(key, 0)
                prices = FURNITURE_PRICES[key]
                info = FURNITURE_INFO[key]

                surface.blit(bold_font.render(f"{info['name']}  (Upgrade {cur_lvl}/3)", True, BLACK), (row.left + 12, row.top + 5))
                surface.blit(small_f.render(info["desc"], True, DARK_GRAY), (row.left + 12, row.top + 25))

                btn = pygame.Rect(row.right - 145, row.top + 7, 133, 31)
                if cur_lvl >= len(prices):
                    pygame.draw.rect(surface, GRAY, btn, border_radius=5)
                    surface.blit(small_f.render("LEVEL MAKS", True, WHITE), (btn.left + 28, btn.top + 8))
                else:
                    cost = prices[cur_lvl]
                    can_buy = pts >= cost
                    pygame.draw.rect(surface, (40, 165, 85) if can_buy else (175, 95, 95), btn, border_radius=5)
                    surface.blit(small_f.render(f"Upgrade ({cost} Poin)", True, WHITE), (btn.left + 12, btn.top + 8))

        else:
            owned = self.dm.data.get("owned_outfits", [])
            equipped = self.dm.data.get("equipped_outfit", "default")
            for idx, key in enumerate(self.OUTFIT_KEYS):
                row = pygame.Rect(panel.left + 20, panel.top + 96 + idx * 72, panel.width - 40, 62)
                self.action_rects.append(row)
                bg = (228, 238, 252) if idx == self.selected_idx else WHITE
                pygame.draw.rect(surface, bg, row, border_radius=8)
                pygame.draw.rect(surface, (180, 175, 165), row, 1, border_radius=8)

                draw_outfit_torso(surface, key, row.left + 22, row.top + 14, 24, 32, with_sleeves=True)

                info = OUTFIT_INFO[key]
                surface.blit(bold_font.render(info["name"], True, BLACK), (row.left + 66, row.top + 10))
                surface.blit(small_f.render(info["desc"], True, DARK_GRAY), (row.left + 66, row.top + 34))

                btn = pygame.Rect(row.right - 150, row.top + 14, 138, 34)
                if key == equipped:
                    pygame.draw.rect(surface, (55, 120, 195), btn, border_radius=5)
                    surface.blit(small_f.render("Sedang Dipakai", True, WHITE), (btn.left + 24, btn.top + 9))
                elif key in owned:
                    pygame.draw.rect(surface, (75, 155, 115), btn, border_radius=5)
                    surface.blit(small_f.render("Pakai Baju", True, WHITE), (btn.left + 36, btn.top + 9))
                else:
                    cost = OUTFIT_PRICES[key]
                    can_buy = pts >= cost
                    pygame.draw.rect(surface, (40, 165, 85) if can_buy else (175, 95, 95), btn, border_radius=5)
                    surface.blit(small_f.render(f"Beli ({cost} Poin)", True, WHITE), (btn.left + 24, btn.top + 9))

        if self.status_msg:
            surface.blit(bold_font.render(self.status_msg, True, (35, 135, 70)), (panel.left + 20, panel.bottom - 52))

        self.close_btn = pygame.Rect(panel.right - 165, panel.bottom - 44, 145, 32)
        pygame.draw.rect(surface, DARK_GRAY, self.close_btn, border_radius=6)
        surface.blit(font.render("Tutup [Spasi/Esc]", True, WHITE), (self.close_btn.left + 12, self.close_btn.top + 7))


class WardrobeModal:
    """Jendela Lemari Pakaian untuk mengganti outfit karakter utama dari koleksi yang sudah dibeli."""
    def __init__(self, data_manager):
        self.dm = data_manager
        self.selected_idx = 0
        self.item_rects = []
        self.close_btn = pygame.Rect(0, 0, 0, 0)

    def open(self):
        self.selected_idx = 0

    def handle_event(self, event):
        owned = self.dm.data.get("owned_outfits", ["default"])
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            for idx, r in enumerate(self.item_rects):
                if r.collidepoint(mx, my):
                    self.selected_idx = idx
                    self.dm.equip_outfit(owned[idx])
                    return "equipped"
            if self.close_btn.collidepoint(mx, my):
                return "close"
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_SPACE):
                return "close"
            elif event.key == pygame.K_DOWN:
                self.selected_idx = (self.selected_idx + 1) % len(owned)
            elif event.key == pygame.K_UP:
                self.selected_idx = (self.selected_idx - 1) % len(owned)
            elif event.key == pygame.K_RETURN and not getattr(event, "repeat", False):
                self.dm.equip_outfit(owned[self.selected_idx])
                return "equipped"
        return None

    def draw(self, surface, font, bold_font):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 130))
        surface.blit(overlay, (0, 0))

        panel = pygame.Rect(150, 95, 500, 410)
        pygame.draw.rect(surface, CARD_BG, panel, border_radius=12)
        pygame.draw.rect(surface, (130, 85, 50), panel, 4, border_radius=12)

        hdr = pygame.Rect(panel.left, panel.top, panel.width, 44)
        pygame.draw.rect(surface, (130, 85, 50), hdr, border_top_left_radius=9, border_top_right_radius=9)
        surface.blit(bold_font.render("Lemari Pakaian (Pilih Baju untuk Dipakai)", True, WHITE), (panel.left + 18, panel.top + 12))

        owned = self.dm.data.get("owned_outfits", ["default"])
        equipped = self.dm.data.get("equipped_outfit", "default")
        self.item_rects = []
        small_f = pygame.font.SysFont("arial", 12)

        for idx, key in enumerate(owned):
            row = pygame.Rect(panel.left + 20, panel.top + 58 + idx * 58, panel.width - 40, 50)
            self.item_rects.append(row)
            is_eq = (key == equipped)
            bg = (225, 242, 255) if is_eq else WHITE
            pygame.draw.rect(surface, bg, row, border_radius=7)
            pygame.draw.rect(surface, (55, 120, 195) if is_eq else GRAY, row, 2, border_radius=7)

            draw_outfit_torso(surface, key, row.left + 18, row.top + 9, 22, 30, with_sleeves=True)

            info = OUTFIT_INFO.get(key, {"name": key, "desc": ""})
            surface.blit(bold_font.render(info["name"], True, BLACK), (row.left + 58, row.top + 7))
            surface.blit(small_f.render(info["desc"], True, DARK_GRAY), (row.left + 58, row.top + 27))

            status = "DIPAKAI" if is_eq else "Klik untuk pakai"
            st_col = (40, 145, 75) if is_eq else (75, 115, 175)
            st_surf = small_f.render(status, True, st_col)
            surface.blit(st_surf, (row.right - st_surf.get_width() - 14, row.top + 17))

        self.close_btn = pygame.Rect(panel.centerx - 75, panel.bottom - 46, 150, 34)
        pygame.draw.rect(surface, DARK_GRAY, self.close_btn, border_radius=6)
        surface.blit(font.render("Tutup [Spasi/Esc]", True, WHITE), (self.close_btn.left + 14, self.close_btn.top + 8))


class LaptopMenu:
    """Antarmuka laptop dengan TextInputBox penuh, scroll tugas, & konfirmasi perubahan waktu."""
    VISIBLE_TASKS = 5

    def __init__(self, data_manager):
        self.dm = data_manager
        self.tab = 0
        self.field_idx = 0
        self.selected_task_idx = 0
        self.task_scroll_offset = 0
        self.custom_hours = 1
        self.history_days = 7
        self.small_desc_font = pygame.font.SysFont("arial", 12)
        self.font = pygame.font.SysFont("arial", 16)
        self.status_msg = ""
        self.status_is_error = False

        self.confirm_time_change = None

        self.text_boxes = {
            0: TextInputBox(max_len=45, placeholder="Contoh: Tugas Algoritma"),
            1: TextInputBox(max_len=90, placeholder="Contoh: Kerjakan latihan soal bab 2"),
            2: TextInputBox(max_len=16, placeholder="YYYY-MM-DD HH:MM"),
            4: TextInputBox(max_len=70, placeholder="Balasan kustom saat kurir mengantar..."),
        }
        self.priority_val = "1"

        self.tab_rects = []
        self.close_btn = pygame.Rect(0, 0, 0, 0)
        self.tab0_prio_rects = []
        self.tab0_submit_btn = pygame.Rect(0, 0, 0, 0)
        self.task_row_rects = []
        self.hour_minus_btn = pygame.Rect(0, 0, 0, 0)
        self.hour_plus_btn = pygame.Rect(0, 0, 0, 0)
        self.time_action_btns = []
        self.complete_btn = pygame.Rect(0, 0, 0, 0)
        self.period_toggle_btn = pygame.Rect(0, 0, 0, 0)
        self.confirm_yes_btn = pygame.Rect(0, 0, 0, 0)
        self.confirm_no_btn = pygame.Rect(0, 0, 0, 0)

        self.reset_form()

    def _focus_tab0_field(self, new_idx):
        for f_idx, box in self.text_boxes.items():
            if f_idx != new_idx:
                box.clear_selection()
                box.dragging = False
        self.field_idx = new_idx

    def reset_form(self):
        default_dl = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d %H:%M")
        suggested_reply = self.dm.get_random_reply_preset()
        self.text_boxes[0].set_text("")
        self.text_boxes[1].set_text("")
        self.text_boxes[2].set_text(default_dl)
        self.priority_val = "1"
        self.text_boxes[4].set_text(suggested_reply)
        self._focus_tab0_field(0)
        self.status_msg = ""
        self.status_is_error = False
        self.confirm_time_change = None

    def _set_status(self, msg, is_error=False):
        self.status_msg = msg
        self.status_is_error = is_error

    def _ensure_task_visible(self, total_tasks):
        if total_tasks <= self.VISIBLE_TASKS:
            self.task_scroll_offset = 0
            return
        if self.selected_task_idx < self.task_scroll_offset:
            self.task_scroll_offset = self.selected_task_idx
        elif self.selected_task_idx >= self.task_scroll_offset + self.VISIBLE_TASKS:
            self.task_scroll_offset = self.selected_task_idx - self.VISIBLE_TASKS + 1
        max_off = max(0, total_tasks - self.VISIBLE_TASKS)
        self.task_scroll_offset = max(0, min(max_off, self.task_scroll_offset))

    def _request_time_change(self, task, delta_hours):
        sign = "+" if delta_hours > 0 else ""
        self.confirm_time_change = {
            "task_id": task["id"],
            "task_title": task["title"],
            "delta_hours": delta_hours,
            "label": f"{sign}{delta_hours} jam",
        }

    def _submit_new_task(self):
        title = self.text_boxes[0].text.strip()
        desc = self.text_boxes[1].text.strip() or "Tidak ada deskripsi tambahan."
        dl = self.text_boxes[2].text.strip()
        prio = self.priority_val.strip()
        custom_reply = self.text_boxes[4].text.strip()
        if not title:
            self._set_status("Nama tugas wajib diisi!", is_error=True)
            return None
        try:
            datetime.strptime(dl, "%Y-%m-%d %H:%M")
        except ValueError:
            self._set_status("Format deadline harus YYYY-MM-DD HH:MM", is_error=True)
            return None

        self.dm.add_task(title, desc, dl, int(prio), custom_reply=custom_reply)
        self.reset_form()
        return "refresh_and_close"

    def handle_event(self, event):
        if self.confirm_time_change is not None:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.confirm_yes_btn.collidepoint(event.pos):
                    info = self.confirm_time_change
                    self.dm.adjust_deadline(info["task_id"], info["delta_hours"])
                    self._set_status(f"Deadline '{info['task_title']}' diubah ({info['label']})!", is_error=False)
                    self.confirm_time_change = None
                    return "refresh_only"
                elif self.confirm_no_btn.collidepoint(event.pos):
                    self.confirm_time_change = None
                    return None
            elif event.type == pygame.KEYDOWN and not getattr(event, "repeat", False):
                if event.key in (pygame.K_y, pygame.K_RETURN):
                    info = self.confirm_time_change
                    self.dm.adjust_deadline(info["task_id"], info["delta_hours"])
                    self._set_status(f"Deadline '{info['task_title']}' diubah ({info['label']})!", is_error=False)
                    self.confirm_time_change = None
                    return "refresh_only"
                elif event.key in (pygame.K_n, pygame.K_ESCAPE, pygame.K_SPACE):
                    self.confirm_time_change = None
                    return None
            return None

        if self.tab == 0 and event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEMOTION, pygame.MOUSEBUTTONUP):
            for f_idx, box in self.text_boxes.items():
                if box.handle_mouse_event(event, self.font, active=(self.field_idx == f_idx)):
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        self._focus_tab0_field(f_idx)
                    return None

        if event.type == pygame.MOUSEWHEEL and self.tab == 1:
            tasks = self.dm.data["active_tasks"]
            max_off = max(0, len(tasks) - self.VISIBLE_TASKS)
            self.task_scroll_offset = max(0, min(max_off, self.task_scroll_offset - event.y))
            return None

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            if self.tab == 1 and event.button in (4, 5):
                tasks = self.dm.data["active_tasks"]
                max_off = max(0, len(tasks) - self.VISIBLE_TASKS)
                step = -1 if event.button == 4 else 1
                self.task_scroll_offset = max(0, min(max_off, self.task_scroll_offset + step))
                return None

            if event.button == 1:
                for i, tr in enumerate(self.tab_rects):
                    if tr.collidepoint(mx, my):
                        self.tab = i
                        self._set_status("", is_error=False)
                        return None

                if self.close_btn.collidepoint(mx, my):
                    return "close"

                if self.tab == 0:
                    for p_num, pr in enumerate(self.tab0_prio_rects, start=1):
                        if pr.collidepoint(mx, my):
                            self._focus_tab0_field(3)
                            self.priority_val = str(p_num)
                            return None
                    if self.tab0_submit_btn.collidepoint(mx, my):
                        return self._submit_new_task()

                elif self.tab == 1:
                    tasks = self.dm.data["active_tasks"]
                    for actual_idx, rr in self.task_row_rects:
                        if rr.collidepoint(mx, my):
                            self.selected_task_idx = actual_idx
                            return None
                    if self.hour_minus_btn.collidepoint(mx, my):
                        self.custom_hours = max(1, self.custom_hours - 1)
                        return None
                    if self.hour_plus_btn.collidepoint(mx, my):
                        self.custom_hours = min(168, self.custom_hours + 1)
                        return None
                    if tasks and 0 <= self.selected_task_idx < len(tasks):
                        cur_task = tasks[self.selected_task_idx]
                        for btn_rect, delta_h in self.time_action_btns:
                            if btn_rect.collidepoint(mx, my):
                                self._request_time_change(cur_task, delta_h)
                                return None
                        if self.complete_btn.collidepoint(mx, my):
                            tid = cur_task["id"]
                            _, earned = self.dm.complete_task(tid)
                            self.selected_task_idx = 0
                            self._ensure_task_visible(len(self.dm.data["active_tasks"]))
                            return ("completed_direct", earned)

                elif self.tab in (2, 3):
                    if self.period_toggle_btn.collidepoint(mx, my):
                        self.history_days = 30 if self.history_days == 7 else 7
                        return None

        if event.type != pygame.KEYDOWN:
            return None

        if event.key == pygame.K_ESCAPE:
            return "close"

        if event.key == pygame.K_SPACE:
            is_typing_text = (self.tab == 0 and self.field_idx in self.text_boxes)
            if not is_typing_text:
                return "close"

        if event.key == pygame.K_TAB:
            self.tab = (self.tab + 1) % 4
            self._set_status("", is_error=False)
            return None

        if self.tab == 0:
            if event.key == pygame.K_DOWN:
                self._focus_tab0_field((self.field_idx + 1) % 6)
            elif event.key == pygame.K_UP:
                self._focus_tab0_field((self.field_idx - 1) % 6)
            elif event.key == pygame.K_RETURN and not getattr(event, "repeat", False):
                if self.field_idx == 5:
                    return self._submit_new_task()
                else:
                    self._focus_tab0_field((self.field_idx + 1) % 6)
            elif self.field_idx == 3:
                cur = int(self.priority_val)
                if event.key == pygame.K_LEFT:
                    self.priority_val = str(4 if cur == 1 else cur - 1)
                elif event.key == pygame.K_RIGHT:
                    self.priority_val = str(1 if cur == 4 else cur + 1)
                elif event.unicode in ("1", "2", "3", "4"):
                    self.priority_val = event.unicode
            elif self.field_idx in self.text_boxes:
                self.text_boxes[self.field_idx].handle_keydown(event, self.font)

        elif self.tab == 1:
            tasks = self.dm.data["active_tasks"]
            if not tasks:
                return None
            self.selected_task_idx = max(0, min(len(tasks) - 1, self.selected_task_idx))
            cur_task = tasks[self.selected_task_idx]

            if event.key == pygame.K_DOWN:
                self.selected_task_idx = (self.selected_task_idx + 1) % len(tasks)
                self._ensure_task_visible(len(tasks))
            elif event.key == pygame.K_UP:
                self.selected_task_idx = (self.selected_task_idx - 1) % len(tasks)
                self._ensure_task_visible(len(tasks))
            elif event.key == pygame.K_RIGHT:
                self.custom_hours = min(168, self.custom_hours + 1)
            elif event.key == pygame.K_LEFT:
                self.custom_hours = max(1, self.custom_hours - 1)
            elif event.key in (pygame.K_j, pygame.K_RETURN) and not getattr(event, "repeat", False):
                self._request_time_change(cur_task, self.custom_hours)
            elif event.key == pygame.K_h and not getattr(event, "repeat", False):
                self._request_time_change(cur_task, 24)
            elif event.key == pygame.K_m and not getattr(event, "repeat", False):
                self._request_time_change(cur_task, 168)
            elif event.key == pygame.K_k and not getattr(event, "repeat", False):
                self._request_time_change(cur_task, -self.custom_hours)
            elif event.key == pygame.K_u and not getattr(event, "repeat", False):
                self._request_time_change(cur_task, -24)
            elif event.key == pygame.K_n and not getattr(event, "repeat", False):
                self._request_time_change(cur_task, -168)
            elif event.key == pygame.K_s and not getattr(event, "repeat", False):
                tid = cur_task["id"]
                _, earned = self.dm.complete_task(tid)
                self.selected_task_idx = 0
                self._ensure_task_visible(len(self.dm.data["active_tasks"]))
                return ("completed_direct", earned)

        elif self.tab in (2, 3):
            if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                self.history_days = 30 if self.history_days == 7 else 7

        return None

    def _draw_input_box(self, surface, font, x, y, w, label, box_idx):
        surface.blit(font.render(label, True, BLACK), (x, y))
        box = pygame.Rect(x, y + 19, w, 27)
        self.text_boxes[box_idx].draw(surface, font, box, active=(self.field_idx == box_idx))

    def draw(self, surface, font, bold_font):
        self.font = font
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 125))
        surface.blit(overlay, (0, 0))

        panel = pygame.Rect(75, 42, 650, 516)
        pygame.draw.rect(surface, CARD_BG, panel, border_radius=10)
        pygame.draw.rect(surface, BLACK, panel, 3, border_radius=10)

        tabs = [
            ("[1] Pesan Kucing", 162),
            ("[2] Kelola Tugas", 160),
            ("[3] Selesai", 122),
            ("[4] Riwayat Telat", 164),
        ]
        self.tab_rects = []
        cur_x = panel.left + 12
        for i, (t_name, t_w) in enumerate(tabs):
            t_rect = pygame.Rect(cur_x, panel.top + 12, t_w, 30)
            self.tab_rects.append(t_rect)
            if self.tab == i:
                bg = (195, 65, 65) if i == 3 else (55, 120, 195)
                fg = WHITE
            else:
                bg = (210, 205, 195)
                fg = BLACK
            pygame.draw.rect(surface, bg, t_rect, border_radius=6)
            surface.blit(bold_font.render(t_name, True, fg), (t_rect.left + 10, t_rect.top + 6))
            cur_x += t_w + 6

        if self.tab == 0:
            fx = panel.left + 22
            fw = panel.width - 44

            self._draw_input_box(surface, font, fx, panel.top + 52, fw, "Nama Tugas / Kucing", 0)
            self._draw_input_box(surface, font, fx, panel.top + 105, fw, "Deskripsi Tugas", 1)
            self._draw_input_box(surface, font, fx, panel.top + 158, fw, "Deadline (YYYY-MM-DD HH:MM)", 2)

            eh_label = "Prioritas Matriks Eisenhower (Klik atau pilih 1-4):"
            eh_col = (40, 95, 175) if self.field_idx == 3 else BLACK
            surface.blit(bold_font.render(eh_label, True, eh_col), (fx, panel.top + 214))

            selected_prio = int(self.priority_val)
            card_w = (fw - 10) // 2
            card_h = 46
            self.tab0_prio_rects = []
            for p_num in range(1, 5):
                col_idx = (p_num - 1) % 2
                row_idx = (p_num - 1) // 2
                cx = fx + col_idx * (card_w + 10)
                cy = panel.top + 236 + row_idx * (card_h + 6)
                c_rect = pygame.Rect(cx, cy, card_w, card_h)
                self.tab0_prio_rects.append(c_rect)
                cat_info = EISENHOWER_CATEGORIES[p_num]
                is_chosen = (selected_prio == p_num)

                bg_col = (232, 242, 255) if is_chosen else WHITE
                border_col = cat_info["color"] if is_chosen else GRAY
                border_w = 2 if is_chosen else 1
                pygame.draw.rect(surface, bg_col, c_rect, border_radius=6)
                pygame.draw.rect(surface, border_col, c_rect, border_w, border_radius=6)

                radio_center = (cx + 14, cy + 15)
                pygame.draw.circle(surface, cat_info["color"], radio_center, 6, 2)
                if is_chosen:
                    pygame.draw.circle(surface, cat_info["color"], radio_center, 3)

                opt_title = self.small_desc_font.render(f"{p_num}. {cat_info['label']}", True, cat_info["color"])
                opt_desc = self.small_desc_font.render(cat_info["desc"], True, DARK_GRAY)
                surface.blit(opt_title, (cx + 26, cy + 7))
                surface.blit(opt_desc, (cx + 10, cy + 25))

            self._draw_input_box(
                surface, font, fx, panel.top + 344, fw,
                "Kustom Balasan ke Kurir (Khusus saat kurir mengantar kucing):",
                4
            )

            self.tab0_submit_btn = pygame.Rect(fx, panel.top + 404, 230, 36)
            btn_col = (40, 165, 85) if self.field_idx == 5 else (80, 140, 95)
            pygame.draw.rect(surface, btn_col, self.tab0_submit_btn, border_radius=6)
            surface.blit(bold_font.render("Pesan Kucing (Enter)", True, WHITE), (self.tab0_submit_btn.left + 26, self.tab0_submit_btn.top + 8))

        elif self.tab == 1:
            tasks = self.dm.data["active_tasks"]
            self._ensure_task_visible(len(tasks))
            info = font.render("Klik / gulir [Scroll / Atas-Bawah] pilih tugas, lalu atur waktu tenggat:", True, DARK_GRAY)
            surface.blit(info, (panel.left + 22, panel.top + 50))

            self.task_row_rects = []
            list_w = panel.width - 60 if len(tasks) > self.VISIBLE_TASKS else panel.width - 44

            if not tasks:
                surface.blit(font.render("Belum ada kucing/tugas aktif saat ini.", True, GRAY), (panel.left + 22, panel.top + 105))
            else:
                visible_slice = tasks[self.task_scroll_offset:self.task_scroll_offset + self.VISIBLE_TASKS]
                for rel_idx, t in enumerate(visible_slice):
                    actual_idx = self.task_scroll_offset + rel_idx
                    row = pygame.Rect(panel.left + 22, panel.top + 78 + rel_idx * 41, list_w, 35)
                    self.task_row_rects.append((actual_idx, row))
                    bg = (220, 235, 250) if actual_idx == self.selected_task_idx else WHITE
                    pygame.draw.rect(surface, bg, row, border_radius=5)
                    pygame.draw.rect(surface, EISENHOWER_CATEGORIES[t["priority"]]["color"], row, 2, border_radius=5)
                    status_tag = " [TELAT]" if t.get("is_overdue") else ""
                    txt = font.render(f"{actual_idx + 1}. [{t['cat_color']}] {t['title']}{status_tag}  |  DL: {t['deadline']}", True, BLACK)
                    surface.blit(txt, (row.left + 10, row.top + 8))

                if len(tasks) > self.VISIBLE_TASKS:
                    track = pygame.Rect(panel.right - 30, panel.top + 78, 10, self.VISIBLE_TASKS * 41 - 6)
                    pygame.draw.rect(surface, (215, 210, 200), track, border_radius=5)
                    thumb_h = max(24, int(track.height * (self.VISIBLE_TASKS / len(tasks))))
                    max_off = len(tasks) - self.VISIBLE_TASKS
                    thumb_y = track.top + int((track.height - thumb_h) * (self.task_scroll_offset / max_off))
                    pygame.draw.rect(surface, (110, 120, 140), (track.left, thumb_y, track.width, thumb_h), border_radius=5)

            ctrl_box = pygame.Rect(panel.left + 22, panel.bottom - 172, panel.width - 44, 114)
            pygame.draw.rect(surface, WHITE, ctrl_box, border_radius=6)
            pygame.draw.rect(surface, (180, 185, 195), ctrl_box, 1, border_radius=6)

            surface.blit(bold_font.render("Atur Jam:", True, BLACK), (ctrl_box.left + 12, ctrl_box.top + 10))
            self.hour_minus_btn = pygame.Rect(ctrl_box.left + 92, ctrl_box.top + 7, 26, 24)
            self.hour_plus_btn = pygame.Rect(ctrl_box.left + 188, ctrl_box.top + 7, 26, 24)
            pygame.draw.rect(surface, (215, 220, 230), self.hour_minus_btn, border_radius=4)
            pygame.draw.rect(surface, (215, 220, 230), self.hour_plus_btn, border_radius=4)
            surface.blit(bold_font.render("-", True, BLACK), (self.hour_minus_btn.left + 9, self.hour_minus_btn.top + 2))
            surface.blit(bold_font.render(f"{self.custom_hours} Jam", True, (40, 95, 175)), (ctrl_box.left + 125, ctrl_box.top + 9))
            surface.blit(bold_font.render("+", True, BLACK), (self.hour_plus_btn.left + 8, self.hour_plus_btn.top + 2))

            self.complete_btn = pygame.Rect(ctrl_box.right - 195, ctrl_box.top + 6, 183, 28)
            pygame.draw.rect(surface, (40, 155, 85), self.complete_btn, border_radius=5)
            surface.blit(self.small_desc_font.render("Selesaikan Tugas [S]", True, WHITE), (self.complete_btn.left + 28, self.complete_btn.top + 7))

            self.time_action_btns = []
            add_specs = [
                (f"+{self.custom_hours} Jam [J]", self.custom_hours),
                ("+1 Hari [H]", 24),
                ("+1 Minggu [M]", 168),
            ]
            sub_specs = [
                (f"-{self.custom_hours} Jam [K]", -self.custom_hours),
                ("-1 Hari [U]", -24),
                ("-1 Minggu [N]", -168),
            ]
            btn_w = 185
            for idx, (lbl, dh) in enumerate(add_specs):
                r = pygame.Rect(ctrl_box.left + 12 + idx * (btn_w + 13), ctrl_box.top + 41, btn_w, 28)
                self.time_action_btns.append((r, dh))
                pygame.draw.rect(surface, (55, 120, 195), r, border_radius=5)
                t_s = self.small_desc_font.render(lbl, True, WHITE)
                surface.blit(t_s, (r.centerx - t_s.get_width() // 2, r.top + 7))

            for idx, (lbl, dh) in enumerate(sub_specs):
                r = pygame.Rect(ctrl_box.left + 12 + idx * (btn_w + 13), ctrl_box.top + 76, btn_w, 28)
                self.time_action_btns.append((r, dh))
                pygame.draw.rect(surface, (215, 95, 55), r, border_radius=5)
                t_s = self.small_desc_font.render(lbl, True, WHITE)
                surface.blit(t_s, (r.centerx - t_s.get_width() // 2, r.top + 7))

        elif self.tab == 2:
            period = "Mingguan (7 Hari Terakhir)" if self.history_days == 7 else "Bulanan (30 Hari Terakhir)"
            surface.blit(bold_font.render(f"Tugas Selesai: {period}", True, BLACK), (panel.left + 22, panel.top + 56))
            self.period_toggle_btn = pygame.Rect(panel.right - 165, panel.top + 52, 143, 28)
            pygame.draw.rect(surface, (75, 130, 195), self.period_toggle_btn, border_radius=5)
            surface.blit(self.small_desc_font.render("Ganti 7 / 30 Hari", True, WHITE), (self.period_toggle_btn.left + 22, self.period_toggle_btn.top + 7))

            hist = self.dm.get_history(self.history_days)
            if not hist:
                surface.blit(font.render("Belum ada riwayat tugas selesai pada periode ini.", True, GRAY), (panel.left + 22, panel.top + 105))
            for idx, t in enumerate(hist[:9]):
                row_y = panel.top + 92 + idx * 36
                pts_str = f" (+{t.get('points_earned', 0)} Poin)"
                txt = font.render(f"- {t['title'][:20]} ({t['cat_color']}) | Selesai: {t.get('completed_at', '-')}{pts_str}", True, BLACK)
                surface.blit(txt, (panel.left + 22, row_y))

        elif self.tab == 3:
            period = "Mingguan (7 Hari Terakhir)" if self.history_days == 7 else "Bulanan (30 Hari Terakhir)"
            surface.blit(bold_font.render(f"Telat / Diangkut Kurir: {period}", True, (185, 45, 45)), (panel.left + 22, panel.top + 56))
            self.period_toggle_btn = pygame.Rect(panel.right - 165, panel.top + 52, 143, 28)
            pygame.draw.rect(surface, (185, 65, 65), self.period_toggle_btn, border_radius=5)
            surface.blit(self.small_desc_font.render("Ganti 7 / 30 Hari", True, WHITE), (self.period_toggle_btn.left + 22, self.period_toggle_btn.top + 7))

            overdue_hist = self.dm.get_overdue_history(self.history_days)
            if not overdue_hist:
                surface.blit(font.render("Mantap! Belum ada kucing yang diangkut kurir karena telat.", True, (40, 145, 70)), (panel.left + 22, panel.top + 105))
            for idx, t in enumerate(overdue_hist[:9]):
                row = pygame.Rect(panel.left + 22, panel.top + 90 + idx * 38, panel.width - 44, 32)
                pygame.draw.rect(surface, (252, 232, 232), row, border_radius=5)
                pygame.draw.rect(surface, (215, 75, 75), row, 1, border_radius=5)
                txt = font.render(
                    f"{t['title'][:18]} ({t['cat_color']}) | DL: {t['deadline']} | Diangkut: {t.get('picked_up_at', '-')}",
                    True, (130, 25, 25)
                )
                surface.blit(txt, (row.left + 10, row.top + 7))

        if self.status_msg:
            msg_col = (210, 45, 45) if self.status_is_error else (30, 145, 70)
            surface.blit(bold_font.render(self.status_msg, True, msg_col), (panel.left + 22, panel.bottom - 52))

        footer = font.render("[Tab / Klik] Ganti Menu   |   [Esc / Spasi] Tutup Laptop", True, DARK_GRAY)
        surface.blit(footer, (panel.left + 22, panel.bottom - 26))

        self.close_btn = pygame.Rect(panel.right - 135, panel.bottom - 32, 115, 24)
        pygame.draw.rect(surface, DARK_GRAY, self.close_btn, border_radius=5)
        surface.blit(self.small_desc_font.render("Tutup Laptop", True, WHITE), (self.close_btn.left + 18, self.close_btn.top + 4))

        if self.confirm_time_change is not None:
            dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            dim.fill((0, 0, 0, 120))
            surface.blit(dim, (0, 0))

            pop = pygame.Rect(200, 210, 400, 175)
            pygame.draw.rect(surface, WHITE, pop, border_radius=10)
            pygame.draw.rect(surface, (55, 120, 195), pop, 3, border_radius=10)

            info = self.confirm_time_change
            action_word = "menambah" if info["delta_hours"] > 0 else "mengurangi"
            q_text = f"Apakah kamu yakin ingin {action_word} waktu tenggat ({info['label']}) pada tugas '{info['task_title']}'?"
            draw_wrapped_text(surface, q_text, bold_font, BLACK, pygame.Rect(pop.left + 20, pop.top + 22, pop.width - 40, 74))

            self.confirm_yes_btn = pygame.Rect(pop.left + 50, pop.bottom - 54, 125, 36)
            self.confirm_no_btn = pygame.Rect(pop.right - 175, pop.bottom - 54, 125, 36)
            pygame.draw.rect(surface, (40, 165, 85), self.confirm_yes_btn, border_radius=6)
            pygame.draw.rect(surface, (210, 65, 65), self.confirm_no_btn, border_radius=6)
            surface.blit(bold_font.render("Ya [Y]", True, WHITE), (self.confirm_yes_btn.left + 38, self.confirm_yes_btn.top + 8))
            surface.blit(bold_font.render("Tidak [N]", True, WHITE), (self.confirm_no_btn.left + 28, self.confirm_no_btn.top + 8))