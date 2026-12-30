"""Create branded 9:16 promo artwork and optional short MP4 previews."""
from __future__ import annotations
import subprocess
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

WIDTH, HEIGHT = 1080, 1920
BRAND = "91.3 Ayclt FM"
SLOGAN = "La Marque TX #1 Hit Music Station"

def _font(size: int, bold: bool = False):
    candidates = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"]
        if bold else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"]
    )
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()

def render_promo(*, station_name: str, show_title: str, start: datetime,
                 dj_image: Path, output: Path, listening_url: str) -> None:
    portrait = Image.open(dj_image).convert("RGB")
    portrait = ImageOps.fit(portrait, (WIDTH, 1050), method=Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (WIDTH, HEIGHT), "#101522")
    canvas.paste(portrait, (0, 0))
    overlay = Image.new("RGBA", (WIDTH, 1050), (0, 0, 0, 0))
    pixels = overlay.load()
    for y in range(1050):
        alpha = int(20 + 185 * (y / 1049) ** 1.7)
        for x in range(WIDTH):
            pixels[x, y] = (7, 12, 24, alpha)
    canvas.paste(overlay, (0, 0), overlay)
    draw = ImageDraw.Draw(canvas)
    white, muted, accent = "#FFFFFF", "#D9E1EF", "#E2E2E2"
    draw.rounded_rectangle((64, 72, 510, 154), radius=28, fill="#111827")
    draw.text((92, 91), BRAND, font=_font(40, True), fill=white)
    draw.text((72, 1040), "COMING UP", font=_font(38, True), fill=accent)
    title = show_title or "Live DJ Show"
    words, lines, line = title.split(), [], ""
    for word in words:
        trial = f"{line} {word}".strip()
        if draw.textbbox((0, 0), trial, font=_font(82, True))[2] > 930 and line:
            lines.append(line)
            line = word
        else:
            line = trial
    if line:
        lines.append(line)
    y = 1110
    for part in lines[:2]:
        draw.text((72, y), part, font=_font(82, True), fill=white, stroke_width=1, stroke_fill="#101522")
        y += 104
    local_start = start.astimezone()
    draw.text((74, y + 26), local_start.strftime("%A • %I:%M %p").lstrip("0"),
              font=_font(43, True), fill=muted)
    draw.text((74, y + 104), station_name, font=_font(42, True), fill=white)
    draw.line((74, 1630, 1006, 1630), fill="#64748B", width=3)
    draw.text((74, 1680), SLOGAN, font=_font(34, True), fill=white)
    draw.text((74, 1750), listening_url, font=_font(28), fill=muted)
    draw.text((74, 1830), "TUNE IN • STAY CONNECTED", font=_font(27, True), fill=accent)
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output, format="PNG", optimize=True)

def render_reel(image_path: Path, output_path: Path, duration: int = 12) -> bool:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    command = [
        "ffmpeg", "-y", "-loop", "1", "-i", str(image_path),
        "-vf", f"scale=1188:2112,zoompan=z='min(zoom+0.0007,1.035)':d={duration * 30}:s=1080x1920:fps=30,format=yuv420p",
        "-t", str(duration), "-an", "-c:v", "libx264", "-preset", "veryfast",
        "-movflags", "+faststart", str(output_path),
    ]
    try:
        subprocess.run(command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=180)
        return True
    except (FileNotFoundError, subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return False
