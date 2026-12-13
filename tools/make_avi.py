"""Build a real-time MJPEG AVI from captured demo frames (no external ffmpeg)."""
import os
import struct

from PIL import Image

FRAME_DIR = r'D:\cxdownload\work\demo_frames'
OUT = r'D:\cxdownload\work\report_assets\demo.avi'
FPS = 5
WIDTH = 480
HEIGHT = 958


def chunk(tag: bytes, data: bytes) -> bytes:
    out = tag + struct.pack('<I', len(data)) + data
    if len(data) % 2:
        out += b'\x00'
    return out


def list_chunk(kind: bytes, payload: bytes) -> bytes:
    return b'LIST' + struct.pack('<I', len(payload) + 4) + kind + payload


files = sorted(name for name in os.listdir(FRAME_DIR) if name.endswith('.jpg'))
frames = []
for name in files:
    img = Image.open(os.path.join(FRAME_DIR, name)).convert('RGB').resize((WIDTH, HEIGHT), Image.LANCZOS)
    import io
    buf = io.BytesIO()
    img.save(buf, format='JPEG', quality=86)
    frames.append(buf.getvalue())

max_frame = max(len(frame) for frame in frames)
micro = int(1000000 / FPS)
avih = struct.pack('<14I', micro, max_frame * FPS, 0, 0x10, len(frames), 0, 1, max_frame,
                   WIDTH, HEIGHT, 0, 0, 0, 0)
strh = struct.pack('<4s4sIHHIIIIIIII4h', b'vids', b'MJPG', 0, 0, 0, 0, 1, FPS, 0, len(frames),
                   max_frame, 0xFFFFFFFF, 0, 0, 0, WIDTH, HEIGHT)
strf = struct.pack('<IiiHH4sIiiII', 40, WIDTH, HEIGHT, 1, 24, b'MJPG', WIDTH * HEIGHT * 3,
                   0, 0, 0, 0)
hdrl = list_chunk(b'hdrl', chunk(b'avih', avih) + list_chunk(b'strl', chunk(b'strh', strh) + chunk(b'strf', strf)))

movi_payload = b''
index = b''
for frame in frames:
    offset = len(movi_payload) + 4
    movi_payload += chunk(b'00dc', frame)
    index += struct.pack('<4sIII', b'00dc', 0x10, offset, len(frame))
movi = list_chunk(b'movi', movi_payload)
idx1 = chunk(b'idx1', index)
body = b'AVI ' + hdrl + movi + idx1

with open(OUT, 'wb') as handle:
    handle.write(b'RIFF' + struct.pack('<I', len(body)) + body)

print('wrote', OUT, len(frames), 'frames', os.path.getsize(OUT), 'bytes')
