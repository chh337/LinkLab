import os
import time
from PIL import Image, ImageGrab

BBOX = (1360, 471, 1762, 1274)
TARGET_W = 480
DURATION = 24.0
INTERVAL = 0.18
FRAME_DIR = r'D:\cxdownload\work\demo_frames'
OUT_WEBP = r'D:\cxdownload\work\report_assets\demo.webp'
OUT_GIF = r'D:\cxdownload\work\report_assets\demo.gif'

os.makedirs(FRAME_DIR, exist_ok=True)
for name in os.listdir(FRAME_DIR):
    os.remove(os.path.join(FRAME_DIR, name))

start = time.time()
count = 0
while time.time() - start < DURATION:
    img = ImageGrab.grab(bbox=BBOX)
    ratio = TARGET_W / img.width
    img = img.resize((TARGET_W, int(img.height * ratio)), Image.LANCZOS).convert('RGB')
    img.save(os.path.join(FRAME_DIR, f'f{count:04d}.jpg'), quality=86)
    count += 1
    time.sleep(INTERVAL)

files = sorted(os.listdir(FRAME_DIR))
frames = [Image.open(os.path.join(FRAME_DIR, f)).convert('RGB') for f in files]
frames[0].save(OUT_WEBP, save_all=True, append_images=frames[1:], duration=180, loop=0, quality=80, method=4)

# A shorter GIF slideshow on key changes for preview in tools that cannot play WebP.
step = max(1, len(frames) // 12)
key = frames[::step]
key[0].save(OUT_GIF, save_all=True, append_images=key[1:], duration=1200, loop=0, optimize=True)
print('captured', len(frames), 'webp+', len(key), 'gif frames')
