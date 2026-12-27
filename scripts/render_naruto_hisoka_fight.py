import math
import os
import random
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageFont


W, H = 1280, 720
FPS = 24
DURATION = 60
OUT_DIR = "output/naruto_hisoka_fight"
FRAMES_DIR = "/tmp/naruto_hisoka_frames"

random.seed(2026)
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(FRAMES_DIR, exist_ok=True)


def font(size, bold=False):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ]
    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


FONT_S = font(20)
FONT_M = font(34, True)
FONT_L = font(62, True)
FONT_XL = font(92, True)


def lerp(a, b, t):
    return a + (b - a) * t


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def draw_text(draw, xy, text, fnt, fill, anchor="mm"):
    draw.text(xy, text, font=fnt, fill=fill, anchor=anchor,
              stroke_width=2, stroke_fill=(8, 7, 18))


def background(draw, t, shake_x=0, shake_y=0):
    draw.rectangle((0, 0, W, H), fill=(8, 10, 27))
    horizon = 510
    for y in range(horizon):
        k = y / horizon
        col = (
            int(lerp(9, 42, k)),
            int(lerp(11, 18, k)),
            int(lerp(33, 70, k)),
        )
        draw.rectangle((0, y, W, y + 1), fill=col)
    draw.rectangle((0, horizon, W, H), fill=(24, 20, 32))

    for i in range(14):
        x = (i * 137 - int(t * 20)) % (W + 180) - 90
        h = 60 + (i * 43) % 130
        draw.polygon(
            [(x - 80, horizon), (x - 28, horizon - h),
             (x + 12, horizon), (x + 58, horizon - h * 0.72),
             (x + 96, horizon)],
            fill=(12, 15, 29),
        )

    for i in range(34):
        x = (i * 83 + int(t * (8 + i % 4))) % W
        y = (i * 47 + int(t * (5 + i % 3))) % horizon
        alpha = 100 + (i * 31) % 155
        draw.ellipse((x - 2, y - 2, x + 2, y + 2),
                     fill=(alpha, alpha, 210))


def draw_naruto(draw, x, y, scale=1.0, pose=0.0, aura=0):
    x, y, s = int(x), int(y), scale
    if aura:
        draw.ellipse((x - 78*s, y - 175*s, x + 78*s, y + 28*s),
                     outline=(60, 180, 255), width=max(2, int(7*s)))

    # Legs
    draw.polygon([(x-32*s, y-20*s), (x-10*s, y-18*s),
                  (x-18*s, y+82*s), (x-46*s, y+82*s)],
                 fill=(32, 43, 74))
    draw.polygon([(x+10*s, y-20*s), (x+34*s, y-18*s),
                  (x+48*s, y+82*s), (x+18*s, y+82*s)],
                 fill=(32, 43, 74))
    # Torso
    draw.polygon([(x-48*s, y-150*s), (x+48*s, y-150*s),
                  (x+42*s, y-25*s), (x-42*s, y-25*s)],
                 fill=(228, 124, 24))
    draw.rectangle((x-48*s, y-70*s, x+48*s, y-48*s), fill=(30, 45, 76))
    # Head
    draw.ellipse((x-38*s, y-205*s, x+38*s, y-125*s), fill=(244, 193, 142))
    # Spiky hair
    for px, py in [(-42,-205),(-25,-226),(0,-232),(25,-225),(43,-205),
                   (-48,-180),(48,-180)]:
        draw.polygon([(x, y-158*s), (x+(px*s), y+(py+205)*s),
                      (x+(px*0.45*s), y-205*s)], fill=(252, 210, 48))
    # Leaf headband
    draw.rectangle((x-44*s, y-193*s, x+44*s, y-178*s),
                   fill=(42, 45, 72))
    draw.ellipse((x-12*s, y-191*s, x+12*s, y-168*s),
                 outline=(186, 196, 210), width=2)
    # Whisker marks
    for side in (-1, 1):
        for dy in (-12, 0, 12):
            draw.line((x+side*18*s, y-158*s+dy*s,
                       x+side*36*s, y-162*s+dy*s),
                      fill=(76, 48, 43), width=max(1, int(2*s)))
    # Eyes
    draw.ellipse((x-20*s, y-174*s, x-8*s, y-166*s),
                 fill=(30, 95, 150))
    draw.ellipse((x+8*s, y-174*s, x+20*s, y-166*s),
                 fill=(30, 95, 150))
    # Arms
    arm = math.sin(pose) * 18
    draw.line((x-42*s, y-125*s, x-82*s, y-70*s+arm*s),
              fill=(228, 124, 24), width=int(20*s))
    draw.line((x+42*s, y-125*s, x+82*s, y-70*s-arm*s),
              fill=(228, 124, 24), width=int(20*s))
    draw.ellipse((x-92*s, y-82*s+arm*s, x-72*s, y-62*s+arm*s),
                  fill=(244, 193, 142))
    draw.ellipse((x+72*s, y-82*s-arm*s, x+92*s, y-62*s-arm*s),
                  fill=(244, 193, 142))


def draw_hisoka(draw, x, y, scale=1.0, pose=0.0, aura=0):
    x, y, s = int(x), int(y), scale
    if aura:
        draw.ellipse((x-78*s, y-175*s, x+78*s, y+28*s),
                     outline=(255, 46, 164), width=max(2, int(7*s)))
    # Legs
    draw.polygon([(x-30*s, y-18*s), (x-8*s, y-18*s),
                  (x-16*s, y+82*s), (x-44*s, y+82*s)],
                 fill=(52, 38, 73))
    draw.polygon([(x+8*s, y-18*s), (x+30*s, y-18*s),
                  (x+44*s, y+82*s), (x+16*s, y+82*s)],
                 fill=(52, 38, 73))
    # Outfit
    draw.polygon([(x-48*s, y-150*s), (x+48*s, y-150*s),
                  (x+38*s, y-25*s), (x-38*s, y-25*s)],
                 fill=(111, 42, 141))
    for i in range(-3, 4):
        draw.polygon([(x+i*12*s, y-145*s), (x+(i+1)*12*s, y-145*s),
                      (x+(i+1)*12*s, y-30*s), (x+i*12*s, y-30*s)],
                     fill=(226, 70, 169))
    # Head
    draw.ellipse((x-38*s, y-205*s, x+38*s, y-125*s),
                 fill=(244, 213, 202))
    # Hair
    draw.polygon([(x-48*s, y-190*s), (x-22*s, y-238*s),
                  (x-5*s, y-206*s), (x+18*s, y-242*s),
                  (x+42*s, y-192*s), (x+30*s, y-220*s),
                  (x+48*s, y-206*s)], fill=(178, 42, 145))
    # Face marks
    draw.ellipse((x-29*s, y-170*s, x-12*s, y-158*s),
                 fill=(70, 50, 62))
    draw.ellipse((x+12*s, y-170*s, x+29*s, y-158*s),
                 fill=(70, 50, 62))
    # Eyes
    draw.ellipse((x-18*s, y-176*s, x-7*s, y-166*s), fill=(52, 205, 180))
    draw.ellipse((x+7*s, y-176*s, x+18*s, y-166*s), fill=(52, 205, 180))
    # Mouth
    draw.arc((x-18*s, y-154*s, x+18*s, y-138*s),
             20, 160, fill=(130, 45, 69), width=max(1, int(3*s)))
    # Arms
    arm = math.sin(pose) * 16
    draw.line((x-40*s, y-125*s, x-78*s, y-66*s+arm*s),
              fill=(111, 42, 141), width=int(20*s))
    draw.line((x+40*s, y-125*s, x+78*s, y-66*s-arm*s),
              fill=(111, 42, 141), width=int(20*s))
    draw.ellipse((x-88*s, y-78*s+arm*s, x-68*s, y-58*s+arm*s),
                 fill=(244, 213, 202))
    draw.ellipse((x+68*s, y-78*s-arm*s, x+88*s, y-58*s-arm*s),
                 fill=(244, 213, 202))


def cards(draw, cx, cy, t, count=8):
    for i in range(count):
        angle = t * 1.8 + i * math.tau / count
        radius = 130 + 25 * math.sin(t * 2 + i)
        x = cx + math.cos(angle) * radius
        y = cy + math.sin(angle) * radius * 0.45
        size = 12
        draw.polygon([(x-size*1.4, y), (x, y-size),
                      (x+size*1.4, y), (x, y+size)],
                     fill=(245, 78, 175), outline=(255, 220, 236))


def chakra(draw, cx, cy, t, color):
    for i in range(18):
        ang = i * 2.399 + t * (0.7 + i % 3 * 0.15)
        r = 60 + (i * 37 + int(t * 100)) % 170
        x = cx + math.cos(ang) * r
        y = cy + math.sin(ang) * r * 0.5
        draw.ellipse((x-3, y-3, x+3, y+3), fill=color)


def impact(draw, cx, cy, t, radius=100):
    pulse = radius + int(t * 220)
    for r, alpha in [(pulse, 255), (pulse + 22, 140), (pulse + 44, 55)]:
        draw.ellipse((cx-r, cy-r*0.45, cx+r, cy+r*0.45),
                     outline=(220, alpha, 255), width=5)


def main():
    total = FPS * DURATION
    for frame in range(total):
        t = frame / FPS
        phase = t / DURATION
        shake_x = shake_y = 0
        if 28 < t < 29 or 42 < t < 43:
            shake_x = random.randint(-12, 12)
            shake_y = random.randint(-8, 8)

        im = Image.new("RGB", (W, H), (8, 10, 27))
        draw = ImageDraw.Draw(im)
        background(draw, t)

        # Split opening title
        if t < 7:
            k = ease(min(t / 2.5, 1))
            y = int(lerp(420, 325, k))
            draw_text(draw, (W//2, y), "SHINOBI  //  KING", FONT_XL,
                      (238, 241, 255))
            draw_text(draw, (W//2, y+82), "A 60 SECOND CLOSING BATTLE",
                      FONT_M, (255, 182, 70))
        elif t < 14:
            draw_text(draw, (W//2, 95), "THE LAST ARENA", FONT_L,
                      (235, 232, 255))
            nx = 380 + int(100 * ease((t-7)/7))
            hx = 900 - int(100 * ease((t-7)/7))
            draw_naruto(draw, nx, 540, 1.05, t*2, 1)
            draw_hisoka(draw, hx, 540, 1.05, -t*2, 1)
            draw_text(draw, (nx, 630), "NARUTO", FONT_M, (255, 176, 62))
            draw_text(draw, (hx, 630), "HISOKA", FONT_M, (255, 94, 190))
        elif t < 28:
            k = ease((t-14)/14)
            nx = 380 + int(180*k)
            hx = 900 - int(180*k)
            pose = t * 5
            draw_naruto(draw, nx, 548, 1.15, pose, 1)
            draw_hisoka(draw, hx, 548, 1.15, -pose, 1)
            chakra(draw, nx, 390, t, (55, 155, 255))
            cards(draw, hx, 390, t)
            if 20 < t < 24:
                impact(draw, 640, 420, t-20)
            draw_text(draw, (640, 94), "CLOSING DISTANCE", FONT_L,
                      (255, 228, 180))
        elif t < 42:
            k = ease((t-28)/14)
            nx = 560 - int(80*k)
            hx = 720 + int(80*k)
            draw_naruto(draw, nx, 550, 1.2, t*6, 1)
            draw_hisoka(draw, hx, 550, 1.2, -t*6, 1)
            # Crossed energy trails
            for i in range(12):
                y = 330 + i*12
                x1 = 250 + i*44 + int(math.sin(t*4+i)*12)
                x2 = 1030 - i*44 - int(math.sin(t*4+i)*12)
                draw.line((x1, y, 640, y-20),
                          fill=(55, 145, 255), width=3)
                draw.line((x2, y, 640, y-20),
                          fill=(255, 55, 170), width=3)
            if 32 < t < 34:
                impact(draw, 640, 390, t-32, 150)
            draw_text(draw, (640, 94), "CHAKRA  ×  NEN", FONT_L,
                      (245, 237, 255))
        elif t < 52:
            k = ease((t-42)/10)
            nx = 480 + int(160*k)
            hx = 800 - int(160*k)
            draw_naruto(draw, nx, 560, 1.25, t*7, 1)
            draw_hisoka(draw, hx, 560, 1.25, -t*7, 1)
            # Final clash
            for i in range(26):
                ang = i * math.tau / 26 + t*2
                r = 90 + (i*19)%180
                cx = 640 + math.cos(ang)*r
                cy = 400 + math.sin(ang)*r*0.7
                col = (70, 170, 255) if i % 2 else (255, 65, 180)
                draw.ellipse((cx-4, cy-4, cx+4, cy+4), fill=col)
            if 46 < t < 49:
                impact(draw, 640, 410, t-46, 180)
            draw_text(draw, (640, 92), "NO RETREAT", FONT_L,
                      (255, 240, 210))
        else:
            draw_naruto(draw, 520, 548, 1.18, t*2, 1)
            draw_hisoka(draw, 760, 548, 1.18, -t*2, 1)
            cards(draw, 760, 390, t, 12)
            if t < 56:
                draw_text(draw, (640, 92), "FINAL SECONDS", FONT_L,
                          (255, 248, 218))
            else:
                draw.rectangle((300, 240, 980, 470),
                               fill=(10, 12, 32, 220),
                               outline=(255, 210, 120), width=4)
                draw_text(draw, (640, 310), "TO BE CONTINUED",
                          FONT_L, (255, 248, 230))
                draw_text(draw, (640, 390), "NARUTO  •  HISOKA",
                          FONT_M, (255, 182, 86))

        # HUD
        draw.rectangle((28, 28, 290, 68), outline=(105, 160, 255), width=2)
        draw_text(draw, (55, 48), f"00:{int(t):02d}", FONT_M,
                  (200, 224, 255), "la")
        bar = int(245 * (t % 5) / 5)
        draw.rectangle((980, 40, 1225, 50), fill=(50, 55, 82))
        draw.rectangle((980, 40, 980+bar, 50), fill=(255, 92, 180))

        if shake_x or shake_y:
            im = im.transform(
                (W, H), Image.Transform.AFFINE,
                (1, 0, shake_x, 0, 1, shake_y),
                resample=Image.Resampling.BILINEAR,
                fillcolor=(8, 10, 27),
            )

        im.save(f"{FRAMES_DIR}/{frame:05d}.jpg",
                quality=90, optimize=False, progressive=False)
        if frame % 240 == 0:
            print(f"Rendered {frame/FPS:.0f}s")

    video = f"{OUT_DIR}/fight.mp4"
    audio = f"{OUT_DIR}/soundtrack.wav"
    audio_filter = (
        "aevalsrc=0.025*sin(2*PI*(55+3*sin(0.15*t))*t)"
        "+0.012*sin(2*PI*110*t)+0.006*sin(2*PI*220*t)"
        ":s=48000:d=60"
    )
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-i", audio_filter,
        "-ac", "2", "-c:a", "pcm_s16le", audio
    ], check=True)

    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-r", str(FPS), "-i", f"{FRAMES_DIR}/%05d.jpg",
        "-i", audio,
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-movflags", "+faststart", video
    ], check=True)
    print(video)


if __name__ == "__main__":
    main()
