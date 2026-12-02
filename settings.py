# settings.py
import os
import sys


def get_resource_path(*relative_parts):
    """Mengembalikan path aset yang aman untuk mode pengembangan (.py) maupun build PyInstaller."""
    if getattr(sys, "frozen", False):
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            bundled_path = os.path.join(meipass, *relative_parts)
            if os.path.exists(bundled_path):
                return bundled_path
        exe_dir = os.path.dirname(os.path.abspath(sys.executable))
        external_path = os.path.join(exe_dir, *relative_parts)
        if os.path.exists(external_path):
            return external_path
        return os.path.join(meipass or exe_dir, *relative_parts)

    project_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(project_dir, *relative_parts)


def get_save_file_path():
    """Menyimpan data progres game di AppData saat mode .exe agar tidak membuat folder di Desktop."""
    if getattr(sys, "frozen", False):
        exe_dir = os.path.dirname(os.path.abspath(sys.executable))
        portable_save = os.path.join(exe_dir, "data", "save_data.json")
        if os.path.exists(portable_save):
            return portable_save

        app_data = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA")
        if app_data:
            return os.path.join(app_data, "KosKucingDeadline", "save_data.json")
        return os.path.join(os.path.expanduser("~"), ".kos_kucing_deadline", "save_data.json")

    project_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(project_dir, "data", "save_data.json")


WIDTH, HEIGHT = 800, 600
FPS = 60
TITLE = "HeyDeadline!"
SAVE_FILE = get_save_file_path()

# =====================================================================
# PENGATURAN ANIMASI MEMBERI MAKAN (Folder: assets/makan)
# =====================================================================
FEED_ASSETS_DIR = get_resource_path("assets", "makan")
FEED_IMAGE_DURATION = 2.5   # Durasi tampil penuh tiap gambar makan (detik)
FEED_FADE_DURATION = 0.70   # Durasi efek transisi fade antar gambar makan (detik)

# =====================================================================
# PENGATURAN ANIMASI MEMBERI MINUM (Folder: assets/minum)
# =====================================================================
DRINK_ASSETS_DIR = get_resource_path("assets", "minum")
DRINK_IMAGE_DURATION = 2.5  # Durasi tampil penuh tiap gambar minum (detik)
DRINK_FADE_DURATION = 0.70  # Durasi efek transisi fade antar gambar minum (detik)
# =====================================================================

# Palet warna dasar
WHITE = (255, 255, 255)
BLACK = (20, 20, 25)
GRAY = (150, 150, 160)
DARK_GRAY = (55, 58, 68)
WALL_COLOR = (232, 224, 208)
FLOOR_COLOR = (139, 98, 64)
OJEK_GREEN = (34, 177, 76)
CARD_BG = (248, 245, 238)
GOLD_COLOR = (235, 175, 35)

# =====================================================================
# PENGATURAN POIN & HARGA TOKO
# =====================================================================
POINTS_PER_TASK = 100

FURNITURE_PRICES = {
    "kasur": [120, 240, 400],
    "lemari": [110, 220, 360],
    "meja": [130, 250, 420],
    "kursi": [90, 180, 300],
    "pintu": [100, 200, 330],
    "jendela": [110, 210, 350],
    "rak": [95, 190, 310],
}

FURNITURE_INFO = {
    "kasur": {"name": "Kasur", "desc": "Bikin tidur makin nyenyak & estetis"},
    "lemari": {"name": "Lemari", "desc": "Kapasitas & desain kayu lebih mewah"},
    "meja": {"name": "Meja Belajar", "desc": "Meja luas dengan perlengkapan belajar"},
    "kursi": {"name": "Kursi", "desc": "Kursi empuk biar betah nugas"},
    "pintu": {"name": "Pintu Kos", "desc": "Pintu kokoh dengan detail modern"},
    "jendela": {"name": "Jendela", "desc": "Bingkai cantik dengan tirai & tanaman"},
    "rak": {"name": "Rak", "desc": "Rak buku & pajangan bertingkat"},
}

OUTFIT_PRICES = {
    "default": 0,
    "hoodie_oren": 150,
    "almamater": 250,
    "piyama_bintang": 200,
    "jaket_street": 300,
}

OUTFIT_INFO = {
    "default": {"name": "Kemeja & Dasi", "desc": "Setelan standar anak kos siap tempur"},
    "hoodie_oren": {"name": "Hoodie Kucing Oren", "desc": "Hoodie hangat bertelinga kucing"},
    "almamater": {"name": "Jas Almamater", "desc": "Jas biru kampus kebanggaan mahasiswa"},
    "piyama_bintang": {"name": "Piyama Bintang", "desc": "Piyama biru nyaman buat begadang"},
    "jaket_street": {"name": "Jaket Varsity", "desc": "Jaket kasual merah-putih kekinian"},
}
# =====================================================================

MC_TASK_COMPLETE_REACTIONS = [
    "Gokil!",
    "Wadidaw selesai juga",
    "Anjay!",
    "Mau bobo dulu",
    "Akhirnya kelar satu beban!",
    "Mantap jiwa, beres juga!",
]

CAT_VARIANTS = {
    "Putih": ((245, 245, 245), (230, 220, 220)),
    "Hitam": ((35, 35, 40), (60, 60, 70)),
    "Oranye": ((235, 130, 45), (210, 100, 25)),
    "Belang Telon": ((245, 245, 245), (230, 120, 40)),
    "Abu-abu": ((140, 145, 155), (105, 110, 120)),
    "Kuning-Oren": ((245, 190, 65), (230, 130, 40)),
    "Kuning-Putih": ((245, 205, 85), (248, 248, 248)),
    "Hitam-Putih": ((35, 35, 40), (245, 245, 245)),
    "Cokelat Tabby": ((140, 95, 60), (90, 55, 30)),
    "Siam": ((235, 220, 195), (75, 55, 45)),
}

EISENHOWER_CATEGORIES = {
    1: {
        "label": "Penting & Mepet",
        "desc": "Kerjain sekarang! Mendesak & berdampak besar.",
        "color": (215, 55, 55),
    },
    2: {
        "label": "Tidak Penting & Mepet",
        "desc": "Cepat beresin, deadline dekat tapi prioritas ringan.",
        "color": (230, 135, 40),
    },
    3: {
        "label": "Penting & Tidak Mepet",
        "desc": "Cicil & jadwalkan, penting tapi waktu masih aman.",
        "color": (55, 130, 210),
    },
    4: {
        "label": "Tidak Penting & Tidak Mepet",
        "desc": "Santai dulu, kerjain pas waktu lagi luang.",
        "color": (75, 165, 95),
    },
}

MEOW_SOUNDS = [
    "Meong~",
    "Meong brong!",
    "Mrrr... meong?",
    "Meong! (Lirik laptop)",
]

# Balasan kustom saran awal (hanya dipakai saat kurir mengantarkan kucing)
CUSTOM_REPLY_PRESETS = [
    "sudah jauh-jauh mengantar sampai ke kamar",
    "sudah menerjang macet demi nganter kucing ini",
    "semoga rezekinya lancar terus ya pak",
    "maaf ngerepotin naik tangga kosan terus",
    "hati-hati di jalan pulang ya pak",
    "semoga orderannya gacor terus hari ini",
]

# Balasan acak MC saat kurir menjemput kucing yang tugasnya sudah selesai
MC_PICKUP_RANDOM_REPLIES = [
    "Makasih banyak ya pak sudah dijemput, akhirnya tugas ini kelar juga!",
    "Siap pak, hati-hati di jalan ya! Lega rasanya beban berkurang satu.",
    "Terima kasih pak kurir! Semoga orderannya lancar terus hari ini.",
    "Alhamdulillah beres! Makasih banyak ya pak sudah bantu jemput kucingnya.",
    "Hati-hati di jalan pulang ya pak, akhirnya kamar kosan agak lega lagi!",
    "Makasih pak! Senang banget akhirnya tugas ini selesai tepat waktu.",
]

# Balasan acak MC saat kurir menjemput kucing yang melewati deadline
MC_OVERDUE_PICKUP_REPLIES = [
    "Maaf ya pak kemarin keteteran banget sampai lewat deadline...",
    "Aduh maaf pak, tugasnya telat dikerjain. Hati-hati di jalan ya pak!",
    "Yah diangkut deh... makasih ya pak sudah jauh-jauh jemput ke kos.",
    "Maaf banget pak ngerepotin, besok-besok aku kebut sebelum tenggat!",
]

COURIER_DELIVERY_LINES = [
    "Silahkan Pesanan Kucing {cat_name} :D, Semangat yaa!.",
    "Kucing {cat_name} nya! {title} {username}, Have a good day :P",
    "Nggak afdol kalo nggak ada kucing {cat_name}!, Dirawat ya {title} {username}",
    "Hahahaha!, Kucing baru lagi!? Sehat-sehat ya {title} {username}.",
    "Aduh saya ikut pusing {title} {username}, ini kucing {cat_name} nya saya mau tidur, Babai",
    "Dulu saya juga suka kucing {cat_name}!, tapi Introduction nya aja",
]

COURIER_PICKUP_LINES = [
    ["Good Job!!, Pacarmu pasti bangga!", "Eh ngga punya!?, Sama hehe ^_^"],
    ["Akhirnya, apakah lancar? Pasti engga :p", "HEEHEHE, I feel you {title} {username}!"],
    ["Aku senang kalo menjemput kucing, tandanya kamu lega sedikit", "Lega kan? Wkwkwk"],
    ["Kerennn, Udah selesaikan? Tidur gih"],
    ["Kamu selangkah lebih maju!!, atau mundur!? :D"],
    ["Ini di joki atau ngerjain sendiri? Bercanda :D"],
]

HARI_INDONESIA = [
    "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"
]

BULAN_INDONESIA = [
    "Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
    "Jul", "Agu", "Sep", "Okt", "Nov", "Des"
]