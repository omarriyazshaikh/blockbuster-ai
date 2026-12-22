import argparse
import json
import math
import os
import textwrap
from pathlib import Path

import imageio.v2 as imageio
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 720, 1280
FPS = 24

def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def wrap_lines(draw, text, fnt, max_width):
    words = str(text).split()
    lines, current = [], ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textbbox((0, 0), trial, font=fnt)[2] <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines

def draw_character(draw, x, y, scale, shirt, hair, label, step, facing=1):
    # Original toy-like block character; simple bobbing creates motion.
    bob = int(math.sin(step * 2.2) * 7)
    x, y = int(x), int(y + bob)
    s = scale
    # shadow
    draw.ellipse((x-42*s, y+185*s, x+42*s, y+205*s), fill=(12, 15, 25))
    # legs
    draw.rectangle((x-29*s, y+95*s, x-5*s, y+185*s), fill=(35, 43, 60))
    draw.rectangle((x+5*s, y+95*s, x+29*s, y+185*s), fill=(35, 43, 60))
    # boots
    draw.rectangle((x-34*s, y+174*s, x-3*s, y+190*s), fill=(18, 19, 25))
    draw.rectangle((x+3*s, y+174*s, x+34*s, y+190*s), fill=(18, 19, 25))
    # torso and arms
    draw.rectangle((x-43*s, y+5*s, x+43*s, y+105*s), fill=shirt, outline=(8, 10, 15), width=max(1, int(2*s)))
    draw.rectangle((x-65*s, y+12*s, x-43*s, y+95*s), fill=shirt)
    draw.rectangle((x+43*s, y+12*s, x+65*s, y+95*s), fill=shirt)
    # square head
    draw.rectangle((x-37*s, y-75*s, x+37*s, y+3*s), fill=(222, 177, 139), outline=(35, 25, 22), width=max(1, int(2*s)))
    draw.rectangle((x-39*s, y-80*s, x+39*s, y-55*s), fill=hair)
    # eyes
    draw.rectangle((x-22*s, y-35*s, x-12*s, y-25*s), fill=(20, 25, 30))
    draw.rectangle((x+12*s, y-35*s, x+22*s, y-25*s), fill=(20, 25, 30))
    # name plate
    f = font(max(12, int(14*s)), True)
    bbox = draw.textbbox((0,0), label, font=f)
    draw.rounded_rectangle((x-(bbox[2]-bbox[0])/2-8, y+198*s, x+(bbox[2]-bbox[0])/2+8, y+222*s), radius=6, fill=(5,8,15))
    draw.text((x-(bbox[2]-bbox[0])/2, y+199*s), label, font=f, fill="white")

def background(scene, t):
    color = scene.get("background", "night")
    palettes = {
        "night": ((8, 13, 30), (24, 34, 55)),
        "forest": ((5, 25, 24), (20, 58, 48)),
        "road": ((18, 22, 32), (54, 48, 43)),
        "motel": ((27, 15, 35), (68, 35, 52)),
        "day": ((54, 100, 145), (145, 180, 194)),
    }
    top, bottom = palettes.get(color, palettes["night"])
    arr = np.zeros((H, W, 3), dtype=np.uint8)
    for yy in range(H):
        a = yy / H
        arr[yy, :, :] = [int(top[i]*(1-a)+bottom[i]*a) for i in range(3)]
    im = Image.fromarray(arr)
    d = ImageDraw.Draw(im, "RGBA")
    # distant silhouettes
    for i in range(8):
        bx = (i*113 - int(t*8)) % (W+140) - 70
        bh = 140 + (i*47)%190
        d.rectangle((bx, H-360-bh, bx+90, H-360), fill=(4, 8, 15, 150))
    # ground and moon
    d.rectangle((0, H-360, W, H), fill=(8, 11, 19, 220))
    if color != "day":
        d.ellipse((520, 115, 625, 220), fill=(220, 228, 235, 190))
    return im

def render_scene(scene, title, out_frames, scene_index, total_scenes):
    duration = float(scene.get("duration", 6))
    frames = max(1, int(duration * FPS))
    for fi in range(frames):
        t = fi / FPS
        im = background(scene, t)
        d = ImageDraw.Draw(im, "RGBA")
        # atmospheric lights
        for j in range(5):
            lx = int((j*177 + t*15) % W)
            d.ellipse((lx-3, 350+j*60, lx+3, 356+j*60), fill=(255, 220, 150, 110))
        # heading
        title_font = font(31, True)
        d.rounded_rectangle((35, 45, W-35, 112), radius=18, fill=(0,0,0,145), outline=(255,255,255,35))
        d.text((55, 62), title[:42], font=title_font, fill=(255,255,255,245))
        # characters
        action = scene.get("action", "standing")
        shift = 22 if action in ("walking", "running") else 0
        draw_character(d, 245 + math.sin(t*1.7)*shift, 720, 1.25, (43,72,108), (42,28,24), "ALEX", t)
        draw_character(d, 475 - math.sin(t*1.7)*shift, 720, 1.25, (92,57,42), (24,20,18), "JAMIE", t+1)
        # location strip
        loc = scene.get("location", "Unknown location")
        d.rounded_rectangle((38, 890, W-38, 945), radius=12, fill=(0,0,0,150))
        d.text((58, 903), loc.upper()[:48], font=font(22, True), fill=(210,220,235))
        # dialogue / narration card
        narration = scene.get("narration", "")
        dialogue = scene.get("dialogue", "")
        lines = wrap_lines(d, narration, font(29, True), W-100)
        d.rounded_rectangle((35, 990, W-35, 1190), radius=22, fill=(0,0,0,205), outline=(255,255,255,55), width=2)
        yy = 1015
        for line in lines[:3]:
            d.text((58, yy), line, font=font(29, True), fill="white", stroke_width=1, stroke_fill=(0,0,0))
            yy += 39
        if dialogue:
            dlg_lines = wrap_lines(d, dialogue, font(23), W-110)
            yy = min(yy+8, 1130)
            for line in dlg_lines[:2]:
                d.text((58, yy), line, font=font(23), fill=(255,218,150))
                yy += 31
        # progress
        d.rounded_rectangle((38, 1220, W-38, 1230), radius=5, fill=(255,255,255,65))
        d.rounded_rectangle((38, 1220, 38+(W-76)*(fi+1)/frames, 1230), radius=5, fill=(255,205,110,230))
        out_frames.append(np.asarray(im.convert("RGB")))

def main():
    parser = argparse.ArgumentParser(description="Generate a vertical block-style story short from a JSON script.")
    parser.add_argument("--script", default="scripts/sample_story.json", help="Path to story JSON")
    parser.add_argument("--output", default="output/roblox_story.mp4", help="Output MP4 path")
    args = parser.parse_args()
    script_path = Path(args.script)
    if not script_path.exists():
        raise SystemExit(f"Script not found: {script_path}")
    data = json.loads(script_path.read_text(encoding="utf-8"))
    scenes = data.get("scenes", [])
    if not scenes:
        raise SystemExit("Your JSON needs a non-empty 'scenes' list.")
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    frames = []
    for i, scene in enumerate(scenes):
        print(f"Rendering scene {i+1}/{len(scenes)}: {scene.get('location','Scene')}")
        render_scene(scene, data.get("title", "A BLOCKBUSTER STORY"), frames, i, len(scenes))
    writer = imageio.get_writer(str(output), fps=FPS, codec="libx264", quality=8, macro_block_size=1)
    try:
        for frame in frames:
            writer.append_data(frame)
    finally:
        writer.close()
    print(f"\nDone! Video saved to: {output.resolve()}")

if __name__ == "__main__":
    main()
