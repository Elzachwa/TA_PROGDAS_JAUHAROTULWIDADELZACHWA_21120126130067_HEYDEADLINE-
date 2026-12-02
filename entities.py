# entities.py
import math
import pygame
import random
from datetime import datetime
from settings import (
    WIDTH, HEIGHT, WALL_COLOR, FLOOR_COLOR, BLACK, WHITE,
    GRAY, DARK_GRAY, OJEK_GREEN, CAT_VARIANTS, HARI_INDONESIA, BULAN_INDONESIA
)


def draw_outfit_torso(surface, outfit_key, x, y, w, h, with_sleeves=False, skin_col=(245, 205, 175)):
    """Menggambar baju karakter beserta lengan baju dan tangan sesuai item pakaian."""
    sleeve_w = max(4, w // 4)
    sleeve_h = int(h * 0.68)
    left_sx = x - sleeve_w
    right_sx = x + w

    if outfit_key == "hoodie_oren":
        body_col = (235, 125, 35)
        cuff_col = (205, 95, 20)
        pygame.draw.rect(surface, body_col, (x, y, w, h))
        pygame.draw.rect(surface, (250, 210, 150), (x + w // 4, y + h // 2, w // 2, h // 2))
        pygame.draw.line(surface, BLACK, (x + w // 2, y), (x + w // 2, y + h), 1)
        if with_sleeves:
            pygame.draw.rect(surface, body_col, (left_sx, y, sleeve_w, sleeve_h))
            pygame.draw.rect(surface, body_col, (right_sx, y, sleeve_w, sleeve_h))
            pygame.draw.rect(surface, cuff_col, (left_sx, y + sleeve_h - 3, sleeve_w, 3))
            pygame.draw.rect(surface, cuff_col, (right_sx, y + sleeve_h - 3, sleeve_w, 3))

    elif outfit_key == "almamater":
        body_col = (28, 55, 110)
        pygame.draw.rect(surface, body_col, (x, y, w, h))
        pygame.draw.polygon(surface, WHITE, [(x + 4, y), (x + w - 4, y), (x + w // 2, y + h - 4)])
        pygame.draw.circle(surface, (235, 195, 55), (x + 5, y + 6), 2)
        if with_sleeves:
            pygame.draw.rect(surface, body_col, (left_sx, y, sleeve_w, sleeve_h))
            pygame.draw.rect(surface, body_col, (right_sx, y, sleeve_w, sleeve_h))
            pygame.draw.rect(surface, WHITE, (left_sx, y + sleeve_h - 2, sleeve_w, 2))
            pygame.draw.rect(surface, WHITE, (right_sx, y + sleeve_h - 2, sleeve_w, 2))

    elif outfit_key == "piyama_bintang":
        body_col = (115, 175, 230)
        pygame.draw.rect(surface, body_col, (x, y, w, h))
        pygame.draw.circle(surface, (250, 235, 110), (x + 6, y + 6), 2)
        pygame.draw.circle(surface, (250, 235, 110), (x + w - 6, y + 12), 2)
        if with_sleeves:
            pygame.draw.rect(surface, body_col, (left_sx, y, sleeve_w, sleeve_h))
            pygame.draw.rect(surface, body_col, (right_sx, y, sleeve_w, sleeve_h))
            pygame.draw.circle(surface, (250, 235, 110), (left_sx + sleeve_w // 2, y + 5), 1)
            pygame.draw.circle(surface, (250, 235, 110), (right_sx + sleeve_w // 2, y + 5), 1)

    elif outfit_key == "jaket_street":
        body_col = (195, 45, 55)
        sleeve_col = (242, 242, 246)
        pygame.draw.rect(surface, body_col, (x, y, w, h))
        pygame.draw.rect(surface, WHITE, (x, y, 3, h))
        pygame.draw.rect(surface, WHITE, (x + w - 3, y, 3, h))
        pygame.draw.line(surface, WHITE, (x + w // 2, y), (x + w // 2, y + h), 2)
        if with_sleeves:
            pygame.draw.rect(surface, sleeve_col, (left_sx, y, sleeve_w, sleeve_h))
            pygame.draw.rect(surface, sleeve_col, (right_sx, y, sleeve_w, sleeve_h))
            pygame.draw.rect(surface, body_col, (left_sx, y + sleeve_h - 3, sleeve_w, 3))
            pygame.draw.rect(surface, body_col, (right_sx, y + sleeve_h - 3, sleeve_w, 3))

    else:
        pygame.draw.rect(surface, WHITE, (x, y, w, h))
        pygame.draw.polygon(surface, BLACK, [(x + w // 2, y + 1), (x + w // 2 - 2, y + h - 2), (x + w // 2 + 2, y + h - 2)])
        if with_sleeves:
            pygame.draw.rect(surface, (245, 245, 248), (left_sx, y, sleeve_w, sleeve_h))
            pygame.draw.rect(surface, (245, 245, 248), (right_sx, y, sleeve_w, sleeve_h))
            pygame.draw.line(surface, GRAY, (left_sx, y + sleeve_h - 1), (left_sx + sleeve_w - 1, y + sleeve_h - 1), 1)
            pygame.draw.line(surface, GRAY, (right_sx, y + sleeve_h - 1), (right_sx + sleeve_w - 1, y + sleeve_h - 1), 1)

    if with_sleeves:
        hand_r = max(2, sleeve_w // 2 + 1)
        pygame.draw.circle(surface, skin_col, (left_sx + sleeve_w // 2, y + sleeve_h + hand_r - 1), hand_r)
        pygame.draw.circle(surface, skin_col, (right_sx + sleeve_w // 2, y + sleeve_h + hand_r - 1), hand_r)


def draw_male_hair_portrait(surf):
    """Menggambar rambut karakter utama laki-laki (potongan berlayer, poni rapi, & sisi natural)."""
    hair_main = (242, 165, 45)
    hair_dark = (205, 125, 24)
    hair_light = (255, 206, 92)

    # Kontur mahkota atas & bagian belakang rambut
    pygame.draw.ellipse(surf, hair_dark, (16, 12, 32, 24))
    pygame.draw.ellipse(surf, hair_main, (17, 11, 30, 22))
    pygame.draw.polygon(surf, hair_main, [(22, 14), (27, 8), (33, 13), (39, 9), (43, 15)])

    # Wajah (digambar ulang di atas bagian belakang rambut agar batas pelipis rapi)
    pygame.draw.circle(surf, (245, 205, 175), (32, 32), 14)

    # Potongan rambut samping (jambang/side locks)
    pygame.draw.polygon(surf, hair_dark, [(17, 23), (17, 36), (21, 30)])
    pygame.draw.polygon(surf, hair_dark, [(47, 23), (47, 36), (43, 30)])

    # Poni berlayer (front bangs) yang menutupi dahi secara natural
    bangs_poly = [
        (17, 26), (19, 17), (25, 13), (32, 12), (39, 13), (45, 17), (47, 26),
        (43, 22), (40, 28), (36, 21), (32, 29), (28, 21), (24, 28), (21, 22)
    ]
    pygame.draw.polygon(surf, hair_main, bangs_poly)

    # Aksen helai & bayangan poni
    pygame.draw.line(surf, hair_dark, (24, 16), (24, 27), 1)
    pygame.draw.line(surf, hair_dark, (32, 15), (32, 28), 1)
    pygame.draw.line(surf, hair_dark, (40, 16), (40, 27), 1)
    pygame.draw.arc(surf, hair_light, (22, 14, 20, 10), 0.3, 2.8, 2)


def draw_male_hair_sprite(surface, cx, cy):
    """Menggambar rambut karakter utama laki-laki pada sprite permainan."""
    hair_main = (242, 165, 45)
    hair_dark = (205, 125, 24)
    hair_light = (255, 206, 92)

    # Kontur mahkota atas kepala
    pygame.draw.ellipse(surface, hair_main, (cx - 11, cy - 13, 22, 14))
    pygame.draw.polygon(surface, hair_main, [
        (cx - 8, cy - 10), (cx - 4, cy - 15), (cx, cy - 11), (cx + 4, cy - 15), (cx + 8, cy - 10)
    ])

    # Potongan rambut samping (side locks)
    pygame.draw.polygon(surface, hair_dark, [(cx - 11, cy - 5), (cx - 11, cy + 4), (cx - 8, cy - 1)])
    pygame.draw.polygon(surface, hair_dark, [(cx + 11, cy - 5), (cx + 11, cy + 4), (cx + 8, cy - 1)])

    # Poni berlayer di atas dahi
    bangs = [
        (cx - 11, cy - 3), (cx - 9, cy - 10), (cx, cy - 12), (cx + 9, cy - 10), (cx + 11, cy - 3),
        (cx + 8, cy - 6), (cx + 5, cy - 1), (cx + 2, cy - 6), (cx, cy), (cx - 2, cy - 6), (cx - 5, cy - 1), (cx - 8, cy - 6)
    ]
    pygame.draw.polygon(surface, hair_main, bangs)
    pygame.draw.line(surface, hair_dark, (cx - 5, cy - 9), (cx - 5, cy - 2), 1)
    pygame.draw.line(surface, hair_dark, (cx + 5, cy - 9), (cx + 5, cy - 2), 1)
    pygame.draw.line(surface, hair_light, (cx - 5, cy - 10), (cx + 5, cy - 10), 1)


def create_portrait_surface(character_type, variant=None, outfit="default"):
    """Membuat potret wajah 64x64 piksel untuk ditampilkan di kotak dialog."""
    surf = pygame.Surface((64, 64))
    surf.fill((220, 215, 200))
    pygame.draw.rect(surf, BLACK, (0, 0, 64, 64), 2)

    if character_type == "bapak_kos":
        pygame.draw.rect(surf, (25, 25, 30), (12, 42, 40, 22))
        pygame.draw.circle(surf, (235, 195, 160), (32, 30), 14)
        pygame.draw.rect(surf, BLACK, (20, 25, 10, 6))
        pygame.draw.rect(surf, BLACK, (34, 25, 10, 6))
        pygame.draw.line(surf, BLACK, (30, 27), (34, 27), 2)
        pygame.draw.ellipse(surf, (20, 20, 25), (10, 14, 44, 8))
        pygame.draw.rect(surf, (20, 20, 25), (18, 6, 28, 12))

    elif character_type == "mc_mas":
        draw_outfit_torso(surf, outfit, 18, 44, 28, 20, with_sleeves=True, skin_col=(245, 205, 175))
        draw_male_hair_portrait(surf)
        pygame.draw.circle(surf, (195, 115, 25), (27, 33), 2)
        pygame.draw.circle(surf, (195, 115, 25), (37, 33), 2)

    elif character_type == "mc_mbak":
        pygame.draw.rect(surf, (245, 185, 165), (14, 16, 36, 46))
        draw_outfit_torso(surf, outfit, 19, 44, 26, 20, with_sleeves=True, skin_col=(250, 215, 190))
        pygame.draw.circle(surf, (250, 215, 190), (32, 32), 13)
        pygame.draw.polygon(surf, (215, 40, 40), [(20, 20), (16, 6), (25, 17)])
        pygame.draw.polygon(surf, (215, 40, 40), [(44, 20), (48, 6), (39, 17)])
        pygame.draw.circle(surf, (200, 50, 50), (27, 32), 2)
        pygame.draw.circle(surf, (200, 50, 50), (37, 32), 2)

    elif character_type == "kurir":
        pygame.draw.rect(surf, OJEK_GREEN, (12, 44, 40, 20))
        pygame.draw.circle(surf, (235, 195, 160), (32, 32), 13)
        pygame.draw.arc(surf, OJEK_GREEN, (16, 12, 32, 30), 0, 3.14, 10)
        pygame.draw.rect(surf, (40, 40, 45), (20, 22, 24, 5))
        pygame.draw.circle(surf, BLACK, (27, 33), 2)
        pygame.draw.circle(surf, BLACK, (37, 33), 2)

    elif character_type == "cat":
        main_col, sub_col = CAT_VARIANTS.get(variant, ((200, 200, 200), (150, 150, 150)))
        pygame.draw.polygon(surf, main_col, [(16, 26), (20, 10), (30, 22)])
        pygame.draw.polygon(surf, sub_col, [(48, 26), (44, 10), (34, 22)])
        pygame.draw.circle(surf, main_col, (32, 36), 18)
        if variant in ("Belang Telon", "Hitam-Putih", "Siam"):
            pygame.draw.circle(surf, sub_col, (38, 36), 9)
        pygame.draw.circle(surf, BLACK, (26, 34), 3)
        pygame.draw.circle(surf, BLACK, (38, 34), 3)
        pygame.draw.polygon(surf, (235, 130, 145), [(30, 40), (34, 40), (32, 43)])

    return surf


class RoomEnvironment:
    """Mengelola latar kamar kos, 7 furnitur yang bisa di-upgrade, dan jam kalender digital."""
    def __init__(self):
        self.bed_rect = pygame.Rect(15, 395, 130, 85)
        self.wardrobe_rect = pygame.Rect(155, 260, 75, 220)
        self.window_rect = pygame.Rect(265, 95, 145, 110)
        self.desk_rect = pygame.Rect(275, 390, 135, 90)
        # Area klik presisi mengikuti gambar visual laptop di atas meja (x: 314..367, y: 361..390)
        self.laptop_rect = pygame.Rect(312, 358, 58, 35)
        self.chair_rect = pygame.Rect(236, 405, 36, 75)
        self.door_rect = pygame.Rect(710, 270, 75, 210)
        self.clock_rect = pygame.Rect(435, 72, 108, 108)
        self.flicker_alpha = 0

        # 22 Slot titik kucing tersebar rapi & anti-tumpuk
        self.spawn_slots = [
            (45, 392), (105, 392),
            (172, 252), (212, 252),
            (282, 270), (328, 270), (374, 270),
            (292, 378), (382, 378),
            (462, 194), (502, 194), (542, 194),
            (585, 318), (618, 368), (585, 418),
            (448, 440), (508, 456), (552, 456),
            (252, 476), (345, 476), (485, 476), (630, 476),
        ]

    def get_sky_color(self):
        now = datetime.now()
        hm = (now.hour, now.minute)
        if (7, 0) <= hm <= (16, 0):
            return (125, 205, 245), "Siang Cerah"
        elif ((4, 0) <= hm <= (6, 59)) or ((16, 1) <= hm <= (18, 0)):
            return (250, 150, 85), "Senja / Fajar"
        else:
            return (22, 28, 58), "Malam"

    def update(self):
        if random.random() < 0.001:
            self.flicker_alpha = random.randint(25, 55)
        else:
            self.flicker_alpha = max(0, self.flicker_alpha - 10)

    def draw_digital_clock_calendar(self, surface):
        now = datetime.now()
        hari_str = HARI_INDONESIA[now.weekday()]
        tgl_str = f"{now.day} {BULAN_INDONESIA[now.month - 1]} {now.year}"
        jam_str = now.strftime("%H:%M")

        pygame.draw.rect(surface, (32, 36, 46), self.clock_rect, border_radius=8)
        pygame.draw.rect(surface, (95, 105, 125), self.clock_rect, 3, border_radius=8)

        header_rect = pygame.Rect(self.clock_rect.left + 8, self.clock_rect.top + 8, self.clock_rect.width - 16, 26)
        pygame.draw.rect(surface, (215, 65, 65), header_rect, border_radius=4)

        day_font = pygame.font.SysFont("arial", 14, bold=True)
        time_font = pygame.font.SysFont("arial", 22, bold=True)
        date_font = pygame.font.SysFont("arial", 13, bold=True)

        day_surf = day_font.render(hari_str, True, WHITE)
        surface.blit(day_surf, (header_rect.centerx - day_surf.get_width() // 2, header_rect.centery - day_surf.get_height() // 2))

        time_surf = time_font.render(jam_str, True, (115, 240, 175))
        date_surf = date_font.render(tgl_str, True, (235, 240, 248))
        surface.blit(time_surf, (self.clock_rect.centerx - time_surf.get_width() // 2, header_rect.bottom + 10))
        surface.blit(date_surf, (self.clock_rect.centerx - date_surf.get_width() // 2, header_rect.bottom + 40))

    def draw(self, surface, furniture_levels=None):
        lv = furniture_levels or {}
        lv_kasur = lv.get("kasur", 0)
        lv_lemari = lv.get("lemari", 0)
        lv_meja = lv.get("meja", 0)
        lv_kursi = lv.get("kursi", 0)
        lv_pintu = lv.get("pintu", 0)
        lv_jendela = lv.get("jendela", 0)
        lv_rak = lv.get("rak", 0)

        surface.fill(WALL_COLOR)
        pygame.draw.rect(surface, FLOOR_COLOR, (0, 480, WIDTH, 120))
        pygame.draw.line(surface, BLACK, (0, 480), (WIDTH, 480), 2)

        # 1. JENDELA DINAMIS (Upgrade Lv 0 - 3)
        sky_color, _ = self.get_sky_color()
        pygame.draw.rect(surface, sky_color, self.window_rect)
        if sky_color == (22, 28, 58):
            pygame.draw.circle(surface, (245, 240, 190), (378, 125), 12)
        win_frame_cols = [(110, 75, 45), (240, 240, 245), (90, 130, 175), (215, 175, 55)]
        w_col = win_frame_cols[min(lv_jendela, 3)]
        pygame.draw.rect(surface, w_col, self.window_rect, 6)
        pygame.draw.line(surface, w_col, (337, 95), (337, 205), 4)
        pygame.draw.line(surface, w_col, (265, 150), (410, 150), 4)
        if lv_jendela >= 1:
            curtain_col = (230, 140, 140) if lv_jendela < 3 else (145, 85, 185)
            pygame.draw.rect(surface, curtain_col, (256, 92, 16, 118), border_radius=3)
            pygame.draw.rect(surface, curtain_col, (403, 92, 16, 118), border_radius=3)
        if lv_jendela >= 2:
            pygame.draw.rect(surface, (185, 95, 55), (282, 192, 16, 12))
            pygame.draw.circle(surface, (65, 165, 75), (290, 188), 8)
        if lv_jendela >= 3:
            for lx in range(272, 405, 18):
                pygame.draw.circle(surface, (255, 235, 120), (lx, 96), 3)

        # Dekorasi Jam & Kalender Digital di Dinding
        self.draw_digital_clock_calendar(surface)

        # 2. PINTU KAMAR KOS (Upgrade Lv 0 - 3)
        door_cols = [(155, 105, 65), (130, 82, 48), (85, 115, 145), (65, 70, 85)]
        pygame.draw.rect(surface, door_cols[min(lv_pintu, 3)], self.door_rect)
        pygame.draw.rect(surface, BLACK, self.door_rect, 2)
        if lv_pintu >= 1:
            pygame.draw.rect(surface, (245, 240, 225), (732, 315, 32, 14), border_radius=2)
        if lv_pintu >= 2:
            pygame.draw.rect(surface, (185, 225, 245), (728, 282, 40, 24))
            pygame.draw.rect(surface, BLACK, (728, 282, 40, 24), 1)
        if lv_pintu >= 3:
            pygame.draw.rect(surface, (235, 195, 65), self.door_rect, 3)
            pygame.draw.rect(surface, (30, 30, 35), (717, 360, 10, 26), border_radius=2)
            pygame.draw.circle(surface, (80, 235, 120), (722, 366), 2)
        else:
            pygame.draw.circle(surface, (230, 195, 65), (722, 380), 5)

        # 3. KASUR (Upgrade Lv 0 - 3)
        bed_frame_cols = [(120, 80, 50), (95, 65, 45), (235, 230, 220), (195, 155, 55)]
        blanket_cols = [(100, 155, 210), (95, 180, 145), (225, 135, 155), (125, 105, 195)]
        if lv_kasur >= 2:
            pygame.draw.rect(surface, bed_frame_cols[min(lv_kasur, 3)], (14, 372, 14, 48), border_radius=3)
        pygame.draw.rect(surface, bed_frame_cols[min(lv_kasur, 3)], (15, 415, 130, 65))
        pygame.draw.rect(surface, blanket_cols[min(lv_kasur, 3)], (18, 405, 124, 22))
        pygame.draw.rect(surface, WHITE, (24, 395, 32, 14), border_radius=3)
        if lv_kasur >= 1:
            pygame.draw.rect(surface, (245, 225, 175), (60, 397, 38, 10), border_radius=4)
        if lv_kasur >= 3:
            pygame.draw.rect(surface, (245, 210, 95), (90, 405, 52, 22))

        # 4. LEMARI PAKAIAN (Upgrade Lv 0 - 3)
        wardrobe_cols = [(130, 85, 50), (115, 70, 40), (235, 230, 220), (75, 80, 95)]
        pygame.draw.rect(surface, wardrobe_cols[min(lv_lemari, 3)], (155, 265, 75, 215))
        pygame.draw.rect(surface, (95, 55, 30), (152, 260, 81, 8))
        pygame.draw.rect(surface, BLACK, (155, 265, 75, 215), 2)
        pygame.draw.line(surface, BLACK, (192, 265), (192, 480), 2)
        if lv_lemari >= 1:
            pygame.draw.rect(surface, (185, 220, 240), (163, 280, 21, 120))
        if lv_lemari >= 2:
            pygame.draw.rect(surface, (215, 165, 95), (162, 240, 60, 20), border_radius=3)
            pygame.draw.rect(surface, BLACK, (162, 240, 60, 20), 1)
        if lv_lemari >= 3:
            pygame.draw.rect(surface, (235, 195, 65), (155, 265, 75, 215), 3)
        pygame.draw.circle(surface, (230, 195, 75), (186, 372), 3)
        pygame.draw.circle(surface, BLACK, (186, 372), 3, 1)
        pygame.draw.circle(surface, (230, 195, 75), (199, 372), 3)
        pygame.draw.circle(surface, BLACK, (199, 372), 3, 1)

        # 5. RAK (Dinding Kanan & Rak Bawah Jendela - Upgrade Lv 0 - 3)
        rack_cols = [(115, 80, 50), (155, 110, 65), (235, 230, 220), (205, 165, 60)]
        r_col = rack_cols[min(lv_rak, 3)]
        pygame.draw.rect(surface, r_col, (445, 204, 115, 10))
        pygame.draw.rect(surface, BLACK, (445, 204, 115, 10), 1)
        pygame.draw.rect(surface, r_col, (265, 280, 135, 10))
        pygame.draw.rect(surface, BLACK, (265, 280, 135, 10), 1)
        if lv_rak >= 1:
            for bx, bcol in [(450, (210, 70, 70)), (459, (70, 130, 210)), (468, (75, 175, 95))]:
                pygame.draw.rect(surface, bcol, (bx, 184, 7, 20))
        if lv_rak >= 2:
            pygame.draw.rect(surface, r_col, (445, 238, 115, 9))
            pygame.draw.circle(surface, (75, 175, 95), (550, 196), 7)
        if lv_rak >= 3:
            pygame.draw.polygon(surface, (245, 200, 50), [(516, 186), (528, 186), (524, 198), (520, 198)])
            pygame.draw.rect(surface, (245, 200, 50), (518, 198, 8, 6))

        # 6. KURSI BELAJAR (Upgrade Lv 0 - 3)
        if lv_kursi == 0:
            pygame.draw.rect(surface, (130, 85, 50), (242, 438, 26, 7))
            pygame.draw.line(surface, (110, 70, 40), (246, 445), (246, 480), 4)
            pygame.draw.line(surface, (110, 70, 40), (264, 445), (264, 480), 4)
        elif lv_kursi == 1:
            pygame.draw.rect(surface, (140, 90, 50), (238, 404, 6, 40))
            pygame.draw.rect(surface, (140, 90, 50), (238, 438, 30, 7))
            pygame.draw.line(surface, (110, 70, 40), (242, 445), (242, 480), 4)
            pygame.draw.line(surface, (110, 70, 40), (264, 445), (264, 480), 4)
        elif lv_kursi == 2:
            pygame.draw.rect(surface, (65, 115, 185), (236, 400, 8, 40), border_radius=3)
            pygame.draw.rect(surface, (65, 115, 185), (236, 436, 32, 9), border_radius=3)
            pygame.draw.line(surface, DARK_GRAY, (252, 445), (252, 476), 4)
            pygame.draw.line(surface, DARK_GRAY, (240, 478), (264, 478), 4)
        else:
            pygame.draw.rect(surface, (35, 38, 45), (235, 392, 9, 48), border_radius=4)
            pygame.draw.rect(surface, (215, 55, 55), (237, 396, 5, 38))
            pygame.draw.rect(surface, (35, 38, 45), (235, 436, 34, 10), border_radius=4)
            pygame.draw.line(surface, DARK_GRAY, (252, 446), (252, 476), 4)
            pygame.draw.line(surface, DARK_GRAY, (238, 478), (266, 478), 4)

        # 7. MEJA BELAJAR & LAPTOP (Upgrade Lv 0 - 3)
        desk_cols = [(145, 95, 55), (125, 80, 45), (235, 232, 225), (55, 60, 72)]
        pygame.draw.rect(surface, desk_cols[min(lv_meja, 3)], self.desk_rect)
        pygame.draw.rect(surface, BLACK, self.desk_rect, 2)
        if lv_meja >= 1:
            pygame.draw.rect(surface, (110, 70, 40), (368, 400, 34, 65), 1)
            pygame.draw.circle(surface, (230, 195, 75), (385, 420), 2)
        if lv_meja >= 2:
            pygame.draw.line(surface, DARK_GRAY, (388, 390), (388, 365), 3)
            pygame.draw.polygon(surface, (245, 200, 70), [(378, 365), (396, 365), (391, 356), (383, 356)])
        if lv_meja >= 3:
            pygame.draw.line(surface, (95, 215, 245), (277, 393), (408, 393), 2)

        # Laptop di atas meja
        pygame.draw.rect(surface, (45, 50, 60), (314, 387, 45, 3))
        pygame.draw.polygon(surface, (60, 65, 75), [(318, 388), (354, 388), (367, 361), (331, 361)])
        pygame.draw.polygon(surface, (145, 215, 250), [(322, 385), (351, 385), (362, 364), (333, 364)])

        # 8. Kipas / AC Standing
        pygame.draw.rect(surface, (235, 240, 245), (655, 340, 36, 140), border_radius=6)
        pygame.draw.rect(surface, GRAY, (655, 340, 36, 140), 2, border_radius=6)
        for strip_y in (356, 364, 372):
            pygame.draw.line(surface, (90, 175, 225), (663, strip_y), (683, strip_y), 3)

        # 9. Rumah Kucing Tingkat 3
        pygame.draw.rect(surface, (195, 165, 130), (595, 330, 14, 150))
        for tier_y in (330, 380, 430):
            pygame.draw.rect(surface, (215, 185, 145), (568, tier_y, 68, 12))
            pygame.draw.rect(surface, BLACK, (568, tier_y, 68, 12), 1)

        # 10. Kardus Kosong Bekas Paket & Mangkuk Makan/Minum Penuh
        pygame.draw.rect(surface, (190, 145, 90), (425, 448, 46, 32))
        pygame.draw.rect(surface, BLACK, (425, 448, 46, 32), 1)
        pygame.draw.rect(surface, (210, 70, 70), (505, 470, 24, 10))
        pygame.draw.ellipse(surface, (120, 75, 35), (507, 466, 20, 6))
        pygame.draw.rect(surface, (70, 130, 210), (535, 470, 24, 10))
        pygame.draw.ellipse(surface, (120, 200, 250), (537, 467, 20, 5))

        # 11. Lampu Gantung Pendek di Langit-langit
        pygame.draw.line(surface, BLACK, (400, 0), (400, 32), 3)
        pygame.draw.polygon(surface, (240, 200, 80), [(382, 48), (418, 48), (408, 32), (392, 32)])
        pygame.draw.circle(surface, (255, 245, 175), (400, 50), 7)

    def draw_flicker_overlay(self, surface):
        if self.flicker_alpha > 0:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((20, 20, 30, self.flicker_alpha))
            surface.blit(overlay, (0, 0))


class Player:
    """Karakter Utama (MC) dengan fisika loncat, interaksi duduk di kursi, dan animasi kedipan mata."""
    def __init__(self, name, gender, outfit="default"):
        self.name = name
        self.gender = gender
        self.outfit = outfit
        self.ground_y = 415.0
        self.x = 360.0
        self.y = self.ground_y
        self.vy = 0.0
        self.gravity = 1350.0
        self.jump_strength = -470.0
        self.is_grounded = True
        self.is_sitting = False

        self.width = 34
        self.height = 65
        self.speed = 240.0
        self.facing_right = True
        self.refresh_portrait()

        self.blink_timer = random.uniform(2.0, 5.0)
        self.blink_duration = 0.14
        self.is_blinking = False

    def set_outfit(self, outfit_key):
        self.outfit = outfit_key
        self.refresh_portrait()

    def refresh_portrait(self):
        p_type = "mc_mas" if self.gender == "Mas" else "mc_mbak"
        self.portrait = create_portrait_surface(p_type, outfit=self.outfit)

    def jump(self):
        if self.is_sitting:
            self.stand_up()
            return
        if self.is_grounded:
            self.vy = self.jump_strength
            self.is_grounded = False

    def sit_on_chair(self, chair_rect):
        self.is_sitting = True
        self.is_grounded = True
        self.vy = 0.0
        self.facing_right = True
        self.x = float(chair_rect.centerx - self.width // 2 + 2)
        self.y = 402.0

    def stand_up(self):
        if self.is_sitting:
            self.is_sitting = False
            self.y = self.ground_y
            self.vy = 0.0
            self.is_grounded = True

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)

    def update(self, dt, keys, locked=False):
        if not locked:
            move_left = keys[pygame.K_LEFT] or keys[pygame.K_a]
            move_right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
            want_jump = keys[pygame.K_w] or keys[pygame.K_UP]

            if self.is_sitting:
                if move_left or move_right or want_jump:
                    self.stand_up()
            else:
                dx = 0.0
                if move_left:
                    dx -= self.speed * dt
                    self.facing_right = False
                if move_right:
                    dx += self.speed * dt
                    self.facing_right = True
                self.x = max(20.0, min(WIDTH - self.width - 20.0, self.x + dx))

                if want_jump and self.is_grounded:
                    self.jump()

        if not self.is_sitting and not self.is_grounded:
            self.vy += self.gravity * dt
            self.y += self.vy * dt
            if self.y >= self.ground_y:
                self.y = self.ground_y
                self.vy = 0.0
                self.is_grounded = True

        self.blink_timer -= dt
        if self.blink_timer <= 0:
            if not self.is_blinking:
                self.is_blinking = True
                self.blink_timer = self.blink_duration
            else:
                self.is_blinking = False
                self.blink_timer = random.uniform(2.2, 5.5)

    def draw(self, surface):
        rx, ry = int(self.x), int(self.y)
        skin_col = (245, 205, 175) if self.gender == "Mas" else (250, 215, 190)
        pants_col = (65, 115, 175) if self.outfit == "piyama_bintang" else BLACK

        if self.is_sitting:
            if self.gender == "Mbak":
                pygame.draw.rect(surface, (245, 185, 165), (rx + 4, ry + 7, 22, 30))

            draw_outfit_torso(surface, self.outfit, rx + 7, ry + 20, 17, 18, with_sleeves=False, skin_col=skin_col)

            pygame.draw.rect(surface, pants_col, (rx + 10, ry + 35, 18, 8), border_radius=2)
            pygame.draw.rect(surface, pants_col, (rx + 21, ry + 35, 8, 18), border_radius=2)
            pygame.draw.rect(surface, (50, 52, 60), (rx + 21, ry + 51, 10, 4), border_radius=2)

            sleeve_col = {
                "hoodie_oren": (235, 125, 35),
                "almamater": (28, 55, 110),
                "piyama_bintang": (115, 175, 230),
                "jaket_street": (242, 242, 246),
            }.get(self.outfit, (245, 245, 248))
            pygame.draw.rect(surface, sleeve_col, (rx + 13, ry + 24, 13, 6), border_radius=2)
            pygame.draw.circle(surface, skin_col, (rx + 27, ry + 27), 3)

            head_cx, head_cy = rx + 16, ry + 11
            pygame.draw.circle(surface, skin_col, (head_cx, head_cy), 11)
            left_eye = (rx + 14, ry + 12)
            right_eye = (rx + 22, ry + 12)
        else:
            if self.gender == "Mbak":
                pygame.draw.rect(surface, (245, 185, 165), (rx + 5, ry + 8, 24, 34))

            if not self.is_grounded:
                pygame.draw.rect(surface, pants_col, (rx + 8, ry + 41, 8, 18))
                pygame.draw.rect(surface, pants_col, (rx + 18, ry + 41, 8, 16))
            else:
                pygame.draw.rect(surface, pants_col, (rx + 8, ry + 42, 18, 23))

            draw_outfit_torso(surface, self.outfit, rx + 8, ry + 22, 18, 20, with_sleeves=True, skin_col=skin_col)

            head_cx, head_cy = rx + 17, ry + 12
            pygame.draw.circle(surface, skin_col, (head_cx, head_cy), 11)
            eye_shift = 2 if self.facing_right else -2
            left_eye = (rx + 13 + eye_shift, ry + 13)
            right_eye = (rx + 21 + eye_shift, ry + 13)

        if self.is_blinking:
            pygame.draw.line(surface, BLACK, (left_eye[0] - 2, left_eye[1]), (left_eye[0] + 2, left_eye[1]), 2)
            pygame.draw.line(surface, BLACK, (right_eye[0] - 2, right_eye[1]), (right_eye[0] + 2, right_eye[1]), 2)
        else:
            eye_col = (195, 115, 25) if self.gender == "Mas" else (200, 45, 45)
            pygame.draw.circle(surface, eye_col, left_eye, 2)
            pygame.draw.circle(surface, eye_col, right_eye, 2)

        if self.gender == "Mas":
            draw_male_hair_sprite(surface, head_cx, head_cy)
        else:
            head_offset_x = -1 if self.is_sitting else 0
            head_offset_y = -1 if self.is_sitting else 0
            pygame.draw.polygon(surface, (215, 40, 40), [(rx + 9 + head_offset_x, ry + 4 + head_offset_y), (rx + 6 + head_offset_x, ry - 6 + head_offset_y), (rx + 13 + head_offset_x, ry + 2 + head_offset_y)])
            pygame.draw.polygon(surface, (215, 40, 40), [(rx + 25 + head_offset_x, ry + 4 + head_offset_y), (rx + 28 + head_offset_x, ry - 6 + head_offset_y), (rx + 21 + head_offset_x, ry + 2 + head_offset_y)])


class CatEntity:
    """Entitas kucing dengan animasi idle ringan & ekspresi marah saat telat."""
    def __init__(self, task, pos):
        self.task = task
        self.x, self.y = pos[0], pos[1] + 12
        self.variant = task.get("cat_color", "Oranye")
        self.portrait = create_portrait_surface("cat", self.variant)
        self.rect = pygame.Rect(self.x - 18, self.y - 26, 36, 28)

        self.tail_phase = random.uniform(0, math.tau)
        self.tail_speed = random.uniform(2.5, 4.2)

        self.blink_timer = random.uniform(2.0, 5.5)
        self.blink_duration = 0.14
        self.is_blinking = False

    def update(self, dt):
        speed_mult = 2.4 if self.task.get("is_overdue") else 1.0
        self.tail_phase += dt * self.tail_speed * speed_mult

        self.blink_timer -= dt
        if self.blink_timer <= 0:
            if not self.is_blinking:
                self.is_blinking = True
                self.blink_timer = self.blink_duration
            else:
                self.is_blinking = False
                self.blink_timer = random.uniform(2.5, 6.0)

    def draw(self, surface):
        main_col, sub_col = CAT_VARIANTS.get(self.variant, ((200, 200, 200), (150, 150, 150)))
        is_overdue = self.task.get("is_overdue", False)

        if is_overdue:
            pygame.draw.circle(surface, (235, 65, 65), (self.x - 2, self.y - 14), 17, 2)

        sway = math.sin(self.tail_phase) * 4.5
        tail_base = (self.x + 9, self.y - 7)
        tail_mid = (int(self.x + 15 + sway * 0.45), self.y - 14)
        tail_tip = (int(self.x + 16 + sway), self.y - 22)
        pygame.draw.line(surface, main_col, tail_base, tail_mid, 4)
        pygame.draw.line(surface, main_col, tail_mid, tail_tip, 3)
        pygame.draw.circle(surface, sub_col, tail_tip, 2)

        pygame.draw.ellipse(surface, main_col, (self.x - 11, self.y - 14, 22, 15))
        pygame.draw.circle(surface, main_col, (self.x - 4, self.y - 18), 8)

        pygame.draw.polygon(
            surface, main_col,
            [(self.x - 11, self.y - 22), (self.x - 9, self.y - 30), (self.x - 4, self.y - 24)]
        )
        pygame.draw.polygon(
            surface, sub_col,
            [(self.x + 3, self.y - 22), (self.x + 1, self.y - 30), (self.x - 3, self.y - 24)]
        )

        if self.variant in ("Belang Telon", "Hitam-Putih", "Siam", "Kuning-Putih"):
            pygame.draw.circle(surface, sub_col, (self.x + 2, self.y - 8), 5)

        eye_color = (235, 45, 45) if is_overdue else ((245, 210, 60) if self.variant == "Hitam" else BLACK)
        blink_line_color = (170, 170, 180) if self.variant == "Hitam" else BLACK
        left_eye_pos = (self.x - 7, self.y - 18)
        right_eye_pos = (self.x - 2, self.y - 18)

        if self.is_blinking and not is_overdue:
            pygame.draw.line(surface, blink_line_color, (left_eye_pos[0] - 1, left_eye_pos[1]), (left_eye_pos[0] + 1, left_eye_pos[1]), 1)
            pygame.draw.line(surface, blink_line_color, (right_eye_pos[0] - 1, right_eye_pos[1]), (right_eye_pos[0] + 1, right_eye_pos[1]), 1)
        else:
            pygame.draw.circle(surface, eye_color, left_eye_pos, 1)
            pygame.draw.circle(surface, eye_color, right_eye_pos, 1)
            if is_overdue:
                pygame.draw.line(surface, (220, 40, 40), (self.x - 9, self.y - 22), (self.x - 5, self.y - 19), 1)
                pygame.draw.line(surface, (220, 40, 40), (self.x + 1, self.y - 22), (self.x - 3, self.y - 19), 1)


class BapakKos:
    def __init__(self):
        self.x = 610
        self.y = 412
        self.portrait = create_portrait_surface("bapak_kos")

    def draw(self, surface):
        pygame.draw.rect(surface, (25, 25, 30), (self.x, self.y + 22, 34, 46))
        pygame.draw.polygon(surface, WHITE, [(self.x + 12, self.y + 22), (self.x + 22, self.y + 22), (self.x + 17, self.y + 34)])
        pygame.draw.circle(surface, (235, 195, 160), (self.x + 17, self.y + 11), 11)
        pygame.draw.rect(surface, BLACK, (self.x + 8, self.y + 8, 18, 5))
        pygame.draw.ellipse(surface, (20, 20, 25), (self.x - 2, self.y - 2, 38, 6))
        pygame.draw.rect(surface, (20, 20, 25), (self.x + 6, self.y - 10, 22, 10))


class CourierNPC:
    """NPC Kurir berjaket & helm hijau ojek."""
    def __init__(self):
        self.state = "idle"
        self.x = 760.0
        self.y = 415.0
        self.width = 34
        self.height = 65
        self.target_x = 650.0
        self.target_cat = None
        self.knock_timer = 0.0
        self.current_event = None
        self.portrait = create_portrait_surface("kurir")

        self.blink_timer = random.uniform(2.0, 5.0)
        self.blink_duration = 0.14
        self.is_blinking = False

    @property
    def is_delivering_busy(self):
        if not self.current_event:
            return False
        return self.current_event.get("action") == "deliver" and self.state in (
            "entering", "knocking", "ready_dialog", "waiting_dialog"
        )

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.width, self.height)

    def start_event(self, event_data, target_cat=None):
        self.current_event = event_data
        self.x = 755.0
        if event_data.get("action") == "overdue_pickup":
            if target_cat is None:
                self.state = "idle"
                self.current_event = None
                return
            self.target_cat = target_cat
            self.state = "overdue_walking"
        else:
            self.target_cat = None
            self.state = "entering"

    def update(self, dt):
        self.blink_timer -= dt
        if self.blink_timer <= 0:
            if not self.is_blinking:
                self.is_blinking = True
                self.blink_timer = self.blink_duration
            else:
                self.is_blinking = False
                self.blink_timer = random.uniform(2.2, 5.5)

        if self.state == "entering":
            self.x -= 145.0 * dt
            if self.x <= self.target_x:
                self.x = self.target_x
                self.state = "knocking"
                self.knock_timer = 0.9
        elif self.state == "knocking":
            self.knock_timer -= dt
            if self.knock_timer <= 0:
                self.state = "ready_dialog"
        elif self.state == "overdue_walking":
            if self.target_cat is None:
                self.state = "leaving"
                return
            goal_x = self.target_cat.rect.centerx
            diff = goal_x - self.rect.centerx
            if abs(diff) > 4:
                step = 160.0 * dt
                self.x += step if diff > 0 else -step
            if self.rect.colliderect(self.target_cat.rect) or abs(self.rect.centerx - goal_x) <= 18:
                self.state = "overdue_picked_up"
        elif self.state == "leaving":
            self.x += 160.0 * dt
            if self.x >= 775.0:
                self.state = "idle"
                self.current_event = None
                self.target_cat = None

    def draw(self, surface, font):
        if self.state == "idle":
            return
        rx, ry = int(self.x), int(self.y)
        pygame.draw.rect(surface, (35, 35, 45), (rx + 8, ry + 42, 18, 23))
        pygame.draw.rect(surface, OJEK_GREEN, (rx + 6, ry + 21, 22, 22))
        pygame.draw.circle(surface, (235, 195, 160), (rx + 17, ry + 11), 10)
        pygame.draw.arc(surface, OJEK_GREEN, (rx + 5, ry - 2, 24, 22), 0, 3.14, 7)

        eye_dir = 2 if self.state == "leaving" else -2
        le = (rx + 13 + eye_dir, ry + 12)
        re = (rx + 20 + eye_dir, ry + 12)
        if self.is_blinking:
            pygame.draw.line(surface, BLACK, (le[0] - 2, le[1]), (le[0] + 2, le[1]), 1)
            pygame.draw.line(surface, BLACK, (re[0] - 2, re[1]), (re[0] + 2, re[1]), 1)
        else:
            pygame.draw.circle(surface, BLACK, le, 2)
            pygame.draw.circle(surface, BLACK, re, 2)

        if self.state != "overdue_walking":
            box_rect = pygame.Rect(rx - 18, ry + 22, 28, 22)
            pygame.draw.rect(surface, (195, 150, 95), box_rect)
            pygame.draw.rect(surface, BLACK, box_rect, 1)
            pygame.draw.line(surface, (225, 200, 140), (rx - 18, ry + 27), (rx + 10, ry + 27), 3)
            for hole_x in (rx - 12, rx - 5, rx + 2):
                pygame.draw.circle(surface, BLACK, (hole_x, ry + 24), 1)

        if self.state == "knocking":
            txt = font.render("*TOK! TOK!*", True, BLACK)
            pygame.draw.rect(surface, WHITE, (rx - 25, ry - 28, txt.get_width() + 10, 22), border_radius=4)
            surface.blit(txt, (rx - 20, ry - 25))
        elif self.state == "overdue_walking":
            txt = font.render("Jemput Telat!", True, WHITE)
            pygame.draw.rect(surface, (215, 55, 55), (rx - 22, ry - 28, txt.get_width() + 10, 22), border_radius=4)
            surface.blit(txt, (rx - 17, ry - 25))