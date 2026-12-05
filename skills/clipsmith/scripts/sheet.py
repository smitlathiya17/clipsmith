# /// script
# dependencies = ["pillow"]
# ///
"""Contact sheet of frames, each stamped with its source second, so you can SEE a stretch of video.
Usage: uv run sheet.py <video> <start_s> <end_s> <step_s> <out.jpg> [--grid]
--grid draws a 100 px source-pixel grid (labelled) to read crop coordinates [w,h,x,y]."""
import io, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
src, s, e, step, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
grid = "--grid" in sys.argv
TW = 960 if grid else 320
def font(sz):
    for p in ["/System/Library/Fonts/Helvetica.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/arial.ttf"]:
        try: return ImageFont.truetype(p, sz)
        except OSError: pass
    return ImageFont.load_default()
F = font(22)
frames, t = [], s
while t <= e + 1e-6:
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1",
                          "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    im = Image.open(io.BytesIO(raw)).convert("RGB"); sw, sh = im.size
    im = im.resize((TW, round(sh * TW / sw))); d = ImageDraw.Draw(im); k = TW / sw
    if grid:
        for gx in range(0, sw, 100):
            d.line([(gx * k, 0), (gx * k, im.height)], fill=(255, 0, 255), width=1); d.text((gx * k + 2, 30), str(gx), fill=(255, 255, 0), font=F)
        for gy in range(0, sh, 100):
            d.line([(0, gy * k), (TW, gy * k)], fill=(255, 0, 255), width=1); d.text((2, gy * k + 2), str(gy), fill=(255, 255, 0), font=F)
    d.rectangle([0, 0, 90, 26], fill=(0, 0, 0)); d.text((4, 2), f"{t:.1f}", fill=(255, 255, 0), font=F)
    frames.append(im); t += step
cols = 1 if grid else 5
w, h = frames[0].size; rows = (len(frames) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w, rows * h))
for i, im in enumerate(frames):
    sheet.paste(im, ((i % cols) * w, (i // cols) * h))
sheet.save(out, quality=85); print(out, len(frames), "frames")
