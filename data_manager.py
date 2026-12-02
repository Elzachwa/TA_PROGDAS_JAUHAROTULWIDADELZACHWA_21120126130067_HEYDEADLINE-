# data_manager.py
import json
import os
import random
from collections import deque
from datetime import datetime, timedelta
from settings import (
    SAVE_FILE, CAT_VARIANTS, HARI_INDONESIA, CUSTOM_REPLY_PRESETS,
    MC_PICKUP_RANDOM_REPLIES, MC_OVERDUE_PICKUP_REPLIES,
    POINTS_PER_TASK, FURNITURE_PRICES, OUTFIT_PRICES
)


class DataManager:
    def __init__(self, filepath=SAVE_FILE):
        self.filepath = filepath
        self.data = {
            "profile": None,
            "points": 0,
            "furniture_levels": {
                "kasur": 0,
                "lemari": 0,
                "meja": 0,
                "kursi": 0,
                "pintu": 0,
                "jendela": 0,
                "rak": 0,
            },
            "owned_outfits": ["default"],
            "equipped_outfit": "default",
            "active_tasks": [],
            "completed_tasks": [],
            "overdue_tasks": []
        }
        self.courier_queue = deque()
        self.scene_triggers = deque()
        self.pending_subtask_task_id = None
        self.load()

    def has_save_file(self):
        return os.path.exists(self.filepath) and self.data.get("profile") is not None

    def load(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                self.data.update(loaded)
                self.data.setdefault("points", 0)
                default_furn = {
                    "kasur": 0, "lemari": 0, "meja": 0, "kursi": 0,
                    "pintu": 0, "jendela": 0, "rak": 0
                }
                default_furn.update(self.data.get("furniture_levels", {}))
                self.data["furniture_levels"] = default_furn
                self.data.setdefault("owned_outfits", ["default"])
                if "default" not in self.data["owned_outfits"]:
                    self.data["owned_outfits"].insert(0, "default")
                self.data.setdefault("equipped_outfit", "default")
                self.data.setdefault("overdue_tasks", [])

                for task in self.data.get("active_tasks", []):
                    task.pop("overdue_queued", None)
                    task.pop("scratch_queued", None)
                    if "subtasks" not in task:
                        task["subtasks"] = [
                            {"text": f"Persiapan {task['title']}", "done": False},
                            {"text": f"Pengerjaan inti {task['title']}", "done": False},
                            {"text": f"Finalisasi {task['title']}", "done": False},
                        ]
                        task["subtasks_defined"] = True
            except (json.JSONDecodeError, IOError):
                pass

    def save(self):
        save_dir = os.path.dirname(self.filepath)
        if save_dir:
            os.makedirs(save_dir, exist_ok=True)
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=4, ensure_ascii=False)

    def add_points(self, amount):
        self.data["points"] = max(0, self.data.get("points", 0) + amount)
        self.save()

    def set_profile(self, name, gender):
        self.data["profile"] = {
            "name": name.strip() if name.strip() else "Anak Kos",
            "gender": gender,
            "custom_reply": random.choice(CUSTOM_REPLY_PRESETS)
        }
        self.save()

    def get_random_reply_preset(self):
        """Mengambil saran balasan acak untuk tampilan form tanpa menimpa balasan tersimpan."""
        current = ""
        if self.data.get("profile"):
            current = self.data["profile"].get("custom_reply", "")
        candidates = [p for p in CUSTOM_REPLY_PRESETS if p != current] or CUSTOM_REPLY_PRESETS
        return random.choice(candidates)

    def update_custom_reply(self, new_reply):
        if self.data.get("profile") and new_reply and new_reply.strip():
            self.data["profile"]["custom_reply"] = new_reply.strip()
            self.save()

    def get_mc_delivery_reply(self, task=None):
        """Mengambil balasan kustom MC khusus saat kurir mengantarkan pesanan kucing."""
        profile = self.data.get("profile") or {}
        custom_text = ""
        if isinstance(task, dict):
            custom_text = (task.get("custom_reply") or "").strip()
        if not custom_text:
            custom_text = (profile.get("custom_reply") or "").strip()
        if not custom_text:
            custom_text = "sudah mengantar paketnya"

        lower_txt = custom_text.lower()
        if lower_txt.startswith(("terima kasih", "terimakasih", "makasih")):
            return custom_text if custom_text.endswith(("!", ".", "?")) else f"{custom_text}!"
        return f"Terimakasih bapak, {custom_text}!"

    def get_mc_pickup_reply(self, is_overdue=False):
        """Mengambil balasan acak MC saat kurir menjemput kucing tanpa memakai balasan kustom."""
        if is_overdue:
            return random.choice(MC_OVERDUE_PICKUP_REPLIES)
        return random.choice(MC_PICKUP_RANDOM_REPLIES)

    def add_task(self, title, description, deadline_str, priority, custom_reply=None):
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
        color_name = random.choice(list(CAT_VARIANTS.keys()))

        cleaned_reply = (custom_reply or "").strip()
        if not cleaned_reply and self.data.get("profile"):
            cleaned_reply = self.data["profile"].get("custom_reply", "").strip()
        if not cleaned_reply:
            cleaned_reply = random.choice(CUSTOM_REPLY_PRESETS)

        if self.data.get("profile"):
            self.data["profile"]["custom_reply"] = cleaned_reply

        task = {
            "id": int(datetime.now().timestamp() * 1000),
            "title": title,
            "description": description,
            "created_at": now_str,
            "deadline": deadline_str,
            "priority": int(priority),
            "cat_color": color_name,
            "custom_reply": cleaned_reply,
            "subtasks": [],
            "subtasks_defined": False,
        }
        self.data["active_tasks"].append(task)
        self.pending_subtask_task_id = task["id"]
        self.save()
        self.courier_queue.append({
            "action": "deliver",
            "task": task,
            "custom_reply": cleaned_reply
        })
        return task

    def set_task_subtasks(self, task_id, subtask_texts):
        for task in self.data["active_tasks"]:
            if task["id"] == task_id:
                task["subtasks"] = [
                    {"text": txt.strip(), "done": False}
                    for txt in subtask_texts
                ]
                task["subtasks_defined"] = True
                self.save()
                return True
        return False

    def mark_subtask_done(self, task_id, sub_index):
        for task in self.data["active_tasks"]:
            if task["id"] == task_id:
                subs = task.get("subtasks", [])
                if 0 <= sub_index < len(subs):
                    subs[sub_index]["done"] = True
                    self.save()
                    return True
        return False

    def get_task_by_id(self, task_id):
        for task in self.data["active_tasks"]:
            if task["id"] == task_id:
                return task
        return None

    def adjust_deadline(self, task_id, delta_hours):
        """Menambah (+) atau mengurangi (-) waktu deadline dalam satuan jam."""
        for task in self.data["active_tasks"]:
            if task["id"] == task_id:
                dt = datetime.strptime(task["deadline"], "%Y-%m-%d %H:%M")
                dt += timedelta(hours=delta_hours)
                task["deadline"] = dt.strftime("%Y-%m-%d %H:%M")
                if dt > datetime.now():
                    task.pop("is_overdue", None)
                    task.pop("overdue_start", None)
                    task.pop("overdue_queued", None)
                    task.pop("scratch_triggered", None)
                    task.pop("scratch_queued", None)
                self.save()
                return True
        return False

    def extend_deadline(self, task_id, extra_hours=24):
        return self.adjust_deadline(task_id, extra_hours)

    def complete_task(self, task_id):
        """Menyelesaikan tugas dan memberi poin jika selesai sebelum deadline."""
        for i, task in enumerate(self.data["active_tasks"]):
            if task["id"] == task_id:
                completed = self.data["active_tasks"].pop(i)
                completed.pop("overdue_queued", None)
                completed.pop("scratch_queued", None)
                now = datetime.now()
                completed["completed_at"] = now.strftime("%Y-%m-%d %H:%M")

                earned_points = 0
                try:
                    dl = datetime.strptime(completed["deadline"], "%Y-%m-%d %H:%M")
                    if now <= dl:
                        earned_points = POINTS_PER_TASK
                        self.data["points"] = self.data.get("points", 0) + earned_points
                except ValueError:
                    pass

                completed["points_earned"] = earned_points
                self.data["completed_tasks"].append(completed)
                self.save()
                self.courier_queue.append({
                    "action": "pickup",
                    "task": completed
                })
                return completed, earned_points
        return None, 0

    def remove_overdue_task(self, task_id):
        for i, task in enumerate(self.data["active_tasks"]):
            if task["id"] == task_id:
                removed = self.data["active_tasks"].pop(i)
                removed.pop("overdue_queued", None)
                removed.pop("scratch_queued", None)
                removed["picked_up_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
                self.data.setdefault("overdue_tasks", []).append(removed)
                self.save()
                return removed
        return None

    def upgrade_furniture(self, furn_key):
        levels = self.data["furniture_levels"]
        cur_lvl = levels.get(furn_key, 0)
        prices = FURNITURE_PRICES.get(furn_key, [])
        if cur_lvl >= len(prices):
            return False, "Level sudah maksimal!"
        cost = prices[cur_lvl]
        if self.data.get("points", 0) < cost:
            return False, "Poin belum cukup!"
        self.data["points"] -= cost
        levels[furn_key] = cur_lvl + 1
        self.save()
        return True, f"Berhasil upgrade ke Lv.{cur_lvl + 1}!"

    def buy_outfit(self, outfit_key):
        if outfit_key in self.data.get("owned_outfits", []):
            return False, "Pakaian sudah dimiliki!"
        cost = OUTFIT_PRICES.get(outfit_key, 0)
        if self.data.get("points", 0) < cost:
            return False, "Poin belum cukup!"
        self.data["points"] -= cost
        self.data["owned_outfits"].append(outfit_key)
        self.data["equipped_outfit"] = outfit_key
        self.save()
        return True, "Pakaian dibeli & langsung dipakai!"

    def equip_outfit(self, outfit_key):
        if outfit_key in self.data.get("owned_outfits", []):
            self.data["equipped_outfit"] = outfit_key
            self.save()
            return True
        return False

    def get_eisenhower_wall_tasks(self):
        """Mengambil 4 tugas teratas (dalam 7 hari) yang diurutkan berdasarkan prioritas #1 sampai #4."""
        now = datetime.now()
        limit = now + timedelta(days=7)
        upcoming = []
        for task in self.data["active_tasks"]:
            try:
                dl = datetime.strptime(task["deadline"], "%Y-%m-%d %H:%M")
                prio = int(task.get("priority", 4))
                if dl <= limit:
                    upcoming.append((prio, dl, task.get("id", 0), task))
            except (ValueError, TypeError):
                continue
        upcoming.sort(key=lambda item: (item[0], item[1], item[2]))
        return [item[3] for item in upcoming[:4]]

    def get_history(self, days=7):
        cutoff = datetime.now() - timedelta(days=days)
        result = []
        for task in self.data["completed_tasks"]:
            try:
                comp_dt = datetime.strptime(task["completed_at"], "%Y-%m-%d %H:%M")
                if comp_dt >= cutoff:
                    result.append(task)
            except (ValueError, KeyError):
                continue
        return list(reversed(result))

    def get_overdue_history(self, days=7):
        cutoff = datetime.now() - timedelta(days=days)
        result = []
        for task in self.data.get("overdue_tasks", []):
            try:
                picked_dt = datetime.strptime(task["picked_up_at"], "%Y-%m-%d %H:%M")
                if picked_dt >= cutoff:
                    result.append(task)
            except (ValueError, KeyError):
                continue
        return list(reversed(result))

    @staticmethod
    def format_deadline_indo(deadline_str):
        dt = datetime.strptime(deadline_str, "%Y-%m-%d %H:%M")
        hari = HARI_INDONESIA[dt.weekday()]
        jam = dt.strftime("%H:%M")
        return hari, jam