"""
Generates 4 clean, high-DPI conceptual diagrams for the theory-only
WiFi-DensePose research paper. NO fake data, NO experimental numbers.
Pure visual concepts for non-technical and technical readers alike.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont


def font(size, bold=False, italic=False):
    if bold and italic:
        cands = ["C:/Windows/Fonts/arialbi.ttf", "C:/Windows/Fonts/calibriz.ttf"]
    elif bold:
        cands = ["C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/calibrib.ttf"]
    elif italic:
        cands = ["C:/Windows/Fonts/ariali.ttf", "C:/Windows/Fonts/calibrii.ttf"]
    else:
        cands = ["C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/calibri.ttf"]
    for p in cands:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def rounded_box(draw, xy, radius=16, fill=(245, 247, 250), outline=(60, 72, 90), width=3):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def draw_arrow(draw, start, end, color=(40, 80, 140), width=5, head=18):
    draw.line([start, end], fill=color, width=width)
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    ang = math.atan2(dy, dx)
    p1 = (end[0] - head * math.cos(ang - 0.45), end[1] - head * math.sin(ang - 0.45))
    p2 = (end[0] - head * math.cos(ang + 0.45), end[1] - head * math.sin(ang + 0.45))
    draw.polygon([end, p1, p2], fill=color)


def draw_dashed_line(draw, start, end, color=(100, 110, 125), width=4, dash=14, gap=10):
    dx, dy = end[0] - start[0], end[1] - start[1]
    dist = math.hypot(dx, dy)
    if dist == 0:
        return
    ux, uy = dx / dist, dy / dist
    pos = 0
    while pos < dist:
        e = min(pos + dash, dist)
        draw.line(
            [(start[0] + ux * pos, start[1] + uy * pos),
             (start[0] + ux * e, start[1] + uy * e)],
            fill=color, width=width
        )
        pos += dash + gap


def draw_person(draw, cx, cy, scale=1.0, fill=(65, 115, 175), outline=(30, 55, 90)):
    s = scale
    # Head
    draw.ellipse([cx - 22*s, cy - 115*s, cx + 22*s, cy - 71*s], fill=fill, outline=outline, width=3)
    # Torso
    draw.rounded_rectangle([cx - 32*s, cy - 66*s, cx + 32*s, cy + 20*s], radius=int(14*s), fill=fill, outline=outline, width=3)
    # Arms
    draw.line([(cx - 30*s, cy - 52*s), (cx - 64*s, cy + 5*s)], fill=fill, width=int(16*s))
    draw.line([(cx + 30*s, cy - 52*s), (cx + 68*s, cy - 22*s)], fill=fill, width=int(16*s))
    # Legs
    draw.line([(cx - 16*s, cy + 20*s), (cx - 26*s, cy + 108*s)], fill=fill, width=int(18*s))
    draw.line([(cx + 16*s, cy + 20*s), (cx + 34*s, cy + 108*s)], fill=fill, width=int(18*s))


def draw_router(draw, cx, cy, label="WiFi Router"):
    # Antennas
    draw.line([(cx - 28, cy - 12), (cx - 36, cy - 58)], fill=(45, 52, 65), width=6)
    draw.line([(cx + 28, cy - 12), (cx + 36, cy - 58)], fill=(45, 52, 65), width=6)
    draw.line([(cx, cy - 12), (cx, cy - 64)], fill=(45, 52, 65), width=6)
    # Body
    rounded_box(draw, [cx - 48, cy - 16, cx + 48, cy + 22], radius=8, fill=(55, 65, 80), outline=(25, 30, 40), width=3)
    # LEDs
    for i, c in enumerate([(70, 210, 110), (70, 210, 110), (110, 185, 255)]):
        lx = cx - 26 + i * 26
        draw.ellipse([lx - 5, cy - 2, lx + 5, cy + 8], fill=c)
    draw.text((cx, cy + 44), label, fill=(25, 30, 40), font=font(22, bold=True), anchor="mm")


# =========================================================
# Diagram 1: Multipath Propagation in an Indoor Room
# =========================================================
def make_multipath():
    W, H = 1800, 860
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    d.text((W // 2, 42), "Conceptual Diagram: How WiFi Waves Travel and Bounce Inside a Room (Multipath)",
           fill=(20, 26, 36), font=font(32, bold=True), anchor="mm")

    # Room box
    d.rectangle([90, 95, W - 90, H - 105], fill=(248, 250, 253), outline=(70, 80, 95), width=8)
    # Ceiling & Floor labels
    d.text((W // 2, 125), "Ceiling (Smooth Surface Causes Reflection)", fill=(90, 100, 115), font=font(21, italic=True), anchor="mm")
    d.text((W // 2, H - 135), "Floor / Furniture (Bouncing & Scattering Surfaces)", fill=(90, 100, 115), font=font(21, italic=True), anchor="mm")

    # Furniture block
    rounded_box(d, [560, H - 245, 760, H - 160], radius=10, fill=(205, 190, 170), outline=(120, 100, 80), width=3)
    d.text((660, H - 202), "Chair / Table", fill=(65, 50, 35), font=font(20, bold=True), anchor="mm")

    # Router (TX) & Receiver (RX)
    draw_router(d, 220, 470, "Sender (TX Router)")
    draw_router(d, W - 220, 470, "Receiver (RX Node)")

    # Person in the middle
    draw_person(d, 930, 495, scale=1.35, fill=(72, 130, 190), outline=(28, 60, 100))
    d.text((930, 665), "Human Body (Mostly Water)", fill=(28, 60, 100), font=font(21, bold=True), anchor="mm")

    # Path 1: Direct Line-of-Sight (LoS)
    draw_arrow(d, (285, 455), (W - 285, 455), color=(40, 145, 85), width=5, head=18)
    d.rectangle([420, 466, 725, 498], fill=(255, 255, 255), outline=(40, 145, 85), width=2)
    d.text((572, 482), "1. Direct Path (Line-of-Sight)", fill=(25, 110, 60), font=font(19, bold=True), anchor="mm")

    # Path 2: Ceiling Reflection
    draw_dashed_line(d, (255, 420), (880, 145), color=(215, 95, 35), width=5)
    draw_arrow(d, (880, 145), (W - 255, 420), color=(215, 95, 35), width=5, head=18)
    d.rectangle([620, 185, 1140, 222], fill=(255, 255, 255), outline=(215, 95, 35), width=2)
    d.text((880, 203), "2. Reflection (Bouncing off Smooth Ceiling)", fill=(180, 70, 20), font=font(19, bold=True), anchor="mm")

    # Path 3: Body Scattering (Dynamic!)
    draw_dashed_line(d, (265, 470), (875, 395), color=(35, 95, 185), width=6)
    draw_arrow(d, (985, 395), (W - 265, 470), color=(35, 95, 185), width=6, head=20)
    # Little ripple arcs around body
    for r in [24, 42]:
        d.arc([975 - r, 395 - r, 975 + r, 395 + r], -60, 60, fill=(35, 95, 185), width=4)
    d.rectangle([1040, 325, 1480, 362], fill=(255, 255, 255), outline=(35, 95, 185), width=2)
    d.text((1260, 343), "3. Scattering (Changes When You Move)", fill=(25, 70, 150), font=font(19, bold=True), anchor="mm")

    # Path 4: Floor/Furniture bounce
    draw_dashed_line(d, (260, 495), (660, H - 245), color=(130, 80, 165), width=4)
    draw_arrow(d, (660, H - 245), (W - 265, 495), color=(130, 80, 165), width=4, head=16)

    # Bottom caption bar
    d.rectangle([90, H - 78, W - 90, H - 20], fill=(238, 243, 250), outline=(140, 155, 175), width=2)
    d.text((W // 2, H - 49),
           "Key Idea: The receiver hears ALL paths mixed together. When the person moves, Path 3 changes — revealing posture and motion.",
           fill=(25, 35, 50), font=font(21, bold=False), anchor="mm")

    img.save("diagram_multipath.png", dpi=(300, 300))


# =========================================================
# Diagram 2: End-to-End WiFi-DensePose Pipeline
# =========================================================
def make_pipeline():
    W, H = 1900, 600
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    d.text((W // 2, 42), "Step-by-Step Theory Flow: How WiFi-DensePose Turns Radio Waves into a Body Map",
           fill=(20, 26, 36), font=font(32, bold=True), anchor="mm")

    steps = [
        ("1. WiFi\nRouter", "Sends invisible\nradio waves\ninto the room", (230, 242, 255), (45, 95, 165)),
        ("2. Human\nBody", "Moves & breathes,\nbending the\nradio waves", (255, 240, 230), (200, 90, 40)),
        ("3. Reflected\nWaves (CSI)", "Receiver reads\nstrength & timing\nof every sub-wave", (235, 250, 240), (40, 135, 80)),
        ("4. Signal\nCleaning", "Removes clock\nnoise & random\nhardware errors", (245, 238, 255), (110, 70, 165)),
        ("5. AI Model\n(Translator)", "Converts radio\nnumbers into\nbody features", (255, 248, 225), (175, 125, 25)),
        ("6. 24-Part\nBody Map", "Draws head,\ntorso, arms,\nhands & legs", (232, 248, 250), (30, 125, 145)),
    ]

    box_w = 248
    gap = 46
    start_x = 90
    y0, y1 = 155, 440

    for i, (title, desc, fill, outline) in enumerate(steps):
        x0 = start_x + i * (box_w + gap)
        x1 = x0 + box_w
        rounded_box(d, [x0, y0, x1, y1], radius=18, fill=fill, outline=outline, width=4)
        # Header band
        d.rounded_rectangle([x0, y0, x1, y0 + 100], radius=16, fill=outline, outline=outline, width=1)
        d.rectangle([x0, y0 + 75, x1, y0 + 100], fill=outline)
        d.multiline_text(((x0 + x1) // 2, y0 + 50), title, fill=(255, 255, 255),
                         font=font(24, bold=True), anchor="mm", align="center", spacing=4)
        d.multiline_text(((x0 + x1) // 2, y0 + 190), desc, fill=(30, 36, 46),
                         font=font(21), anchor="mm", align="center", spacing=8)
        if i < len(steps) - 1:
            draw_arrow(d, (x1 + 4, (y0 + y1) // 2), (x1 + gap - 4, (y0 + y1) // 2),
                       color=(70, 80, 95), width=6, head=18)

    # Bottom note
    d.rectangle([90, 485, W - 90, 550], fill=(242, 244, 248), outline=(140, 150, 165), width=2)
    d.text((W // 2, 517),
           "Important: No camera is used at home during Step 1–6. Only radio waves are measured to build the 24-part DensePose map.",
           fill=(25, 35, 50), font=font(21, bold=False), anchor="mm")

    img.save("diagram_pipeline.png", dpi=(300, 300))


# =========================================================
# Diagram 3: Teacher-Student Training Concept
# =========================================================
def make_teacher_student():
    W, H = 1800, 820
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    d.text((W // 2, 42), "Teacher-Student Learning: How a Camera Trains a Camera-Free WiFi Model",
           fill=(20, 26, 36), font=font(32, bold=True), anchor="mm")

    # Left panel: TRAINING PHASE
    rounded_box(d, [70, 100, 875, H - 65], radius=20, fill=(248, 250, 255), outline=(45, 95, 165), width=4)
    d.text((472, 145), "PHASE 1: PRACTICE TIME (IN THE LAB)", fill=(35, 80, 145), font=font(25, bold=True), anchor="mm")

    rounded_box(d, [130, 200, 420, 350], radius=14, fill=(255, 242, 232), outline=(195, 85, 35), width=3)
    d.multiline_text((275, 275), "Camera\n(Teacher Eyes)", fill=(155, 60, 20), font=font(23, bold=True), anchor="mm", align="center", spacing=6)

    rounded_box(d, [515, 200, 815, 350], radius=14, fill=(235, 250, 240), outline=(40, 135, 80), width=3)
    d.multiline_text((665, 275), "Answer Key\n(24-Part Body Map)", fill=(25, 105, 55), font=font(23, bold=True), anchor="mm", align="center", spacing=6)
    draw_arrow(d, (425, 275), (510, 275), color=(195, 85, 35), width=5, head=16)

    rounded_box(d, [130, 430, 420, 580], radius=14, fill=(232, 242, 255), outline=(45, 95, 165), width=3)
    d.multiline_text((275, 505), "WiFi Signals\n(CSI Waves)", fill=(30, 75, 135), font=font(23, bold=True), anchor="mm", align="center", spacing=6)

    rounded_box(d, [515, 430, 815, 580], radius=14, fill=(245, 238, 255), outline=(110, 70, 165), width=3)
    d.multiline_text((665, 505), "WiFi AI Model\n(Student Learner)", fill=(85, 45, 135), font=font(23, bold=True), anchor="mm", align="center", spacing=6)
    draw_arrow(d, (425, 505), (510, 505), color=(45, 95, 165), width=5, head=16)
    draw_arrow(d, (665, 355), (665, 425), color=(40, 135, 80), width=5, head=16)
    d.text((748, 390), "Teaches", fill=(30, 110, 60), font=font(20, bold=True), anchor="mm")

    d.text((472, 660), "Both the camera and WiFi run at the same time.\nThe student learns to match the teacher's body map.",
           fill=(35, 45, 55), font=font(21), anchor="mm", align="center")

    # Right panel: REAL-LIFE PHASE
    rounded_box(d, [925, 100, W - 70, H - 65], radius=20, fill=(246, 252, 248), outline=(40, 135, 80), width=4)
    d.text((1327, 145), "PHASE 2: REAL LIFE (CAMERA REMOVED)", fill=(25, 105, 55), font=font(25, bold=True), anchor="mm")

    # Crossed-out camera box
    rounded_box(d, [1000, 200, 1655, 315], radius=14, fill=(245, 232, 232), outline=(180, 50, 50), width=3)
    d.text((1327, 257), "X   NO CAMERA USED  (Turned Off & Removed)", fill=(165, 35, 35), font=font(24, bold=True), anchor="mm")

    rounded_box(d, [1000, 385, 1275, 540], radius=14, fill=(232, 242, 255), outline=(45, 95, 165), width=3)
    d.multiline_text((1137, 462), "Ambient WiFi\nWaves Only", fill=(30, 75, 135), font=font(23, bold=True), anchor="mm", align="center", spacing=6)

    rounded_box(d, [1380, 385, 1655, 540], radius=14, fill=(235, 250, 240), outline=(40, 135, 80), width=3)
    d.multiline_text((1517, 462), "Trained WiFi\nBody Map Output", fill=(25, 105, 55), font=font(23, bold=True), anchor="mm", align="center", spacing=6)
    draw_arrow(d, (1280, 462), (1375, 462), color=(40, 135, 80), width=6, head=18)

    d.text((1327, 660), "Now the trained AI predicts human body posture\nusing ONLY WiFi signals — even in total darkness.",
           fill=(35, 45, 55), font=font(21), anchor="mm", align="center")

    img.save("diagram_teacher_student.png", dpi=(300, 300))


# =========================================================
# Diagram 4: The Neighbor Problem (Camera vs WiFi Waves)
# =========================================================
def make_neighbor():
    W, H = 1800, 780
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)

    d.text((W // 2, 42), "The Neighbor Problem: Why Apartment Walls Stop Cameras But Not WiFi Waves",
           fill=(20, 26, 36), font=font(32, bold=True), anchor="mm")

    # Apartment A (Left)
    d.rectangle([90, 110, 880, H - 110], fill=(242, 247, 255), outline=(60, 70, 85), width=6)
    d.text((485, 148), "APARTMENT A (Consented to Smart Sensing)", fill=(30, 70, 130), font=font(24, bold=True), anchor="mm")

    # Apartment B (Right)
    d.rectangle([920, 110, W - 90, H - 110], fill=(255, 245, 242), outline=(60, 70, 85), width=6)
    d.text((1315, 148), "APARTMENT B (Neighbor — Did NOT Consent)", fill=(165, 50, 35), font=font(24, bold=True), anchor="mm")

    # Shared Wall in the center
    d.rectangle([880, 110, 920, H - 110], fill=(95, 100, 110), outline=(45, 50, 60), width=3)
    lbl = Image.new("RGBA", (320, 42), (255, 255, 255, 0))
    ImageDraw.Draw(lbl).text((160, 21), "SHARED WALL", fill=(255, 255, 255), font=font(22, bold=True), anchor="mm")
    rot = lbl.rotate(90, expand=True)
    img.paste(rot, (879, 270), rot)

    # Router inside Apartment A near the wall
    draw_router(d, 740, 420, "Neighbor's Router")

    # Optical Camera cone blocked by wall
    rounded_box(d, [500, 245, 650, 315], radius=10, fill=(220, 225, 235), outline=(55, 65, 80), width=3)
    d.text((575, 280), "Camera", fill=(30, 35, 45), font=font(21, bold=True), anchor="mm")
    d.polygon([(650, 270), (880, 215), (880, 345)], fill=(255, 220, 180))
    d.text((765, 280), "Blocked!", fill=(155, 40, 20), font=font(21, bold=True), anchor="mm")

    # WiFi wave rings passing RIGHT THROUGH the shared wall into Apartment B!
    for r in [95, 165, 240, 320, 405, 485]:
        d.arc([740 - r, 420 - r, 740 + r, 420 + r], -26, 26, fill=(215, 70, 50), width=5)

    # Person in Apartment B unaware
    draw_person(d, 1295, 445, scale=1.25, fill=(185, 90, 75), outline=(110, 40, 30))
    d.text((1295, 600), "Private Living Space\n(No Opt-Out Switch)", fill=(135, 35, 25), font=font(21, bold=True), anchor="mm", align="center")

    # Bottom caption
    d.rectangle([90, H - 82, W - 90, H - 22], fill=(242, 244, 248), outline=(140, 150, 165), width=2)
    d.text((W // 2, H - 52),
           "You can close curtains against a camera — you cannot close curtains against radio waves crossing a shared wall.",
           fill=(25, 35, 50), font=font(21, bold=False), anchor="mm")

    img.save("diagram_neighbor_privacy.png", dpi=(300, 300))


if __name__ == "__main__":
    make_multipath()
    make_pipeline()
    make_teacher_student()
    make_neighbor()
    print("ALL_DIAGRAMS_CREATED")
