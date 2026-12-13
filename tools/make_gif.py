import os
from PIL import Image, ImageDraw, ImageFont

FRAME_DIR = r'D:\cxdownload\work\demo_frames'
OUT = r'D:\cxdownload\work\report_assets\demo_realtime.gif'
W, H = 480, 958
FOOT = 24
DURATION_MS = 180
TOTAL = 20.0

files = sorted(name for name in os.listdir(FRAME_DIR) if name.endswith('.jpg'))
font = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 12)
frames = []
for idx, name in enumerate(files):
    app = Image.open(os.path.join(FRAME_DIR, name)).convert('RGB')
    canvas = Image.new('RGB', (W, H + FOOT), (7, 11, 20))
    canvas.paste(app, (0, 0))
    draw = ImageDraw.Draw(canvas)
    progress = idx / max(1, len(files) - 1)
    draw.rectangle((0, H + FOOT - 4, W, H + FOOT), fill=(20, 31, 48))
    draw.rectangle((0, H + FOOT - 4, int(W * progress), H + FOOT), fill=(57, 225, 195))
    elapsed = progress * TOTAL
    draw.text((8, H + 4), f'LinkLab 演示  {elapsed:04.1f}s / {TOTAL:.0f}s', font=font, fill=(142, 164, 192))
    frames.append(canvas.convert('P', palette=Image.ADAPTIVE, colors=128))

frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=DURATION_MS, loop=0, optimize=False,
               disposal=1)
print('saved', OUT, len(frames), 'frames', os.path.getsize(OUT))
