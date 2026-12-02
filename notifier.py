# notifier.py
from collections import deque
import pygame
from datetime import datetime
from settings import WIDTH, BLACK, WHITE


class DeadlineNotifier:
    """Sistem notifikasi in-game berbasis antrean yang stabil tanpa thread OS eksternal."""
    def __init__(self):
        self.notified_ids = set()
        self.overdue_notified_ids = set()
        self.banner_queue = deque()
        self.banner_text = ""
        self.banner_timer = 0.0
        self.banner_color = (215, 65, 65)

    def trigger_banner(self, text, duration=5.5, color=(215, 65, 65)):
        if not text:
            return
        safe_duration = max(1.0, float(duration))
        # Hindari duplikasi pesan yang sama persis di antrean
        if self.banner_timer > 0 and self.banner_text == text:
            self.banner_timer = max(self.banner_timer, safe_duration)
            return
        if any(item[0] == text for item in self.banner_queue):
            return

        if self.banner_timer <= 0:
            self.banner_text = text
            self.banner_timer = safe_duration
            self.banner_color = color
        else:
            self.banner_queue.append((text, safe_duration, color))

    def check_deadlines(self, active_tasks, dm=None):
        if not active_tasks:
            return

        now = datetime.now()
        need_save = False

        for task in active_tasks:
            tid = task.get("id")
            if tid is None:
                continue
            try:
                dl = datetime.strptime(task["deadline"], "%Y-%m-%d %H:%M")
            except (ValueError, KeyError, TypeError):
                continue

            if dl > now and tid in self.overdue_notified_ids:
                self.overdue_notified_ids.discard(tid)

            # 1. DETEKSI TELAT (Detik ke-0 saat melewati deadline)
            if now > dl:
                if not task.get("is_overdue") or tid not in self.overdue_notified_ids:
                    task["is_overdue"] = True
                    if "overdue_start" not in task:
                        task["overdue_start"] = now.isoformat()
                    self.overdue_notified_ids.add(tid)
                    self.trigger_banner(
                        f"TELAT! Kucing {task.get('title', '')} melewati deadline!",
                        duration=5.5,
                        color=(215, 65, 65)
                    )
                    need_save = True

                if "overdue_start" in task:
                    try:
                        overdue_start = datetime.fromisoformat(task["overdue_start"])
                        elapsed = (now - overdue_start).total_seconds()
                    except ValueError:
                        task["overdue_start"] = now.isoformat()
                        elapsed = 0.0
                        need_save = True

                    # 2. TEPAT 5 DETIK SEBELUM KURIR DATANG (detik ke-15 dari 20 detik)
                    if elapsed >= 15 and not task.get("scratch_triggered") and not task.get("scratch_queued"):
                        task["scratch_triggered"] = True
                        task["scratch_queued"] = True
                        need_save = True
                        if dm is not None:
                            dm.scene_triggers.append({"type": "cat_scratch", "task": task})

                    # 3. DETIK KE-20 -> Kurir datang menjemput kucing telat
                    if elapsed >= 20 and not task.get("overdue_queued"):
                        task["overdue_queued"] = True
                        if dm is not None:
                            dm.courier_queue.append({"action": "overdue_pickup", "task": task})
                continue

            # 4. Pengingat standar sisa waktu <= 24 jam
            if tid in self.notified_ids:
                continue

            remaining_hours = (dl - now).total_seconds() / 3600.0
            if remaining_hours <= 24:
                self.notified_ids.add(tid)
                sisa_jam = int(max(1, remaining_hours))
                self.trigger_banner(
                    f"Pengingat Kucing {task.get('title', '')} (sisa {sisa_jam} jam)!",
                    duration=5.5,
                    color=(230, 130, 40)
                )

        if need_save and dm is not None:
            dm.save()

    def update(self, dt):
        if self.banner_timer > 0:
            self.banner_timer -= max(0.0, dt)
            if self.banner_timer <= 0:
                self.banner_timer = 0.0
                self.banner_text = ""
                if self.banner_queue:
                    next_text, next_dur, next_col = self.banner_queue.popleft()
                    self.banner_text = next_text
                    self.banner_timer = next_dur
                    self.banner_color = next_col

    def draw(self, surface, font):
        if self.banner_timer > 0 and self.banner_text:
            max_text_w = 365
            display_text = self.banner_text
            while font.size(display_text)[0] > max_text_w and len(display_text) > 4:
                display_text = display_text[:-4] + "..."

            txt = font.render(display_text, True, WHITE)
            box_w = max(250, txt.get_width() + 26)
            box = pygame.Rect(WIDTH - box_w - 14, 14, box_w, 36)
            pygame.draw.rect(surface, self.banner_color, box, border_radius=6)
            pygame.draw.rect(surface, BLACK, box, 2, border_radius=6)
            surface.blit(txt, (box.left + 13, box.top + 9))