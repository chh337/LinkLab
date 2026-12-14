from PIL import Image, ImageDraw, ImageFont
import os

OUT = r'D:\cxdownload\work\report_assets'
BG = (247, 249, 252)
INK = (23, 37, 54)
MUTED = (92, 112, 138)
CHEN = (24, 160, 143)
XIAO = (45, 126, 210)
SHARED = (122, 136, 158)
CARD = (255, 255, 255)
BORDER = (214, 224, 237)
B = r'C:\Windows\Fonts\msyhbd.ttc'
R = r'C:\Windows\Fonts\msyh.ttc'


def F(path, size):
    return ImageFont.truetype(path, size)


def box(d, x, y, w, h, title, sub, owner, fs=34, ss=23):
    color = CHEN if owner == '陈' else XIAO if owner == '肖' else SHARED
    d.rounded_rectangle((x, y, x + w, y + h), radius=16, fill=CARD, outline=BORDER, width=2)
    d.rounded_rectangle((x, y, x + 8, y + h), radius=4, fill=color)
    d.text((x + 22, y + 18), title, font=F(B, fs), fill=INK)
    d.text((x + 22, y + 18 + fs + 10), sub, font=F(R, ss), fill=MUTED)
    d.rounded_rectangle((x + w - 48, y + 12, x + w - 12, y + 40), radius=8,
                        fill=(235, 248, 246) if owner == '陈' else (234, 243, 253) if owner == '肖'
                        else (240, 243, 247))
    d.text((x + w - 40, y + 16), owner, font=F(R, 20), fill=color)


# ---------------- UI architecture ----------------
W, H = 1800, 1150
img = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(img)
d.text((50, 32), 'LinkLab 界面与状态流', font=F(B, 50), fill=INK)
d.text((52, 95), 'ArkUI V1 / @State / @Builder / ForEach / 360vp 手机', font=F(R, 24), fill=MUTED)
d.rounded_rectangle((1120, 30, 1750, 112), radius=14, fill=CARD, outline=BORDER, width=2)
d.rectangle((1145, 52, 1163, 70), fill=XIAO)
d.text((1173, 48), '肖：页面/交互/验收', font=F(R, 20), fill=INK)
d.rectangle((1145, 82, 1163, 100), fill=CHEN)
d.text((1173, 78), '陈：引擎/持久化/接口', font=F(R, 20), fill=INK)

layers = [
    (145, '页面层'),
    (375, '状态与交互层'),
    (605, '接口与数据层'),
    (835, '运行与验证层'),
]
for top, name in layers:
    d.rounded_rectangle((40, top, 1760, top + 200), radius=20, fill=(241, 245, 250), outline=(228, 235, 244), width=2)
    d.text((60, top + 10), name, font=F(B, 28), fill=INK)

box(d, 60, 190, 520, 135, '总览 Dashboard', '三环仪表 / 滑杆 / 4 张设备卡', '肖')
box(d, 640, 190, 520, 135, '规则 / 编辑器', '启停 / 冲突标记 / 条件动作', '肖')
box(d, 1220, 190, 520, 135, '场景 / 日志', '场景卡 / 执行链 / 冲突原因', '肖')

box(d, 60, 420, 520, 135, '@State 页面状态', 'activeTab / devices / logs', '肖')
box(d, 640, 420, 520, 135, '克隆—替换', '场景快照隔离 / 数组整体换新', '肖')
box(d, 1220, 420, 520, 135, '复合 key 重建', '设备/规则卡片按状态字段刷新', '肖')

box(d, 60, 650, 520, 135, 'runRules / validateRule', '页面只传数据，不复制判断', '陈')
box(d, 640, 650, 520, 135, 'StateCodec', 'PersistedState / JSON', '陈')
box(d, 1220, 650, 520, 135, 'PreferencesStore', 'linklab_store 读写', '陈')

box(d, 60, 880, 520, 135, 'EntryAbility', '窗口与页面入口', '共')
box(d, 640, 880, 520, 135, 'DevEco Previewer', '真实点击 / 截图 / 录屏', '肖')
box(d, 1220, 880, 520, 135, '测试与证据', 'Hypium 12 条 / 手工验收', '共')

for x in (320, 900, 1480):
    for y1, y2 in ((325, 415), (555, 645), (785, 875)):
        d.line((x, y1, x, y2), fill=(150, 168, 190), width=3)
        d.polygon([(x, y2), (x - 8, y2 - 14), (x + 8, y2 - 14)], fill=(150, 168, 190))
img.save(os.path.join(OUT, 'architecture_ui.png'), quality=95)

# ---------------- UI flow ----------------
W, H = 1800, 840
img = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(img)
d.text((44, 28), '用户操作与页面状态流', font=F(B, 50), fill=INK)
d.text((46, 90), '一次“夏夜闷热”演练中的页面变化', font=F(R, 23), fill=MUTED)
steps = [
    ('1 载入场景', '场景卡 → clone env/devices'),
    ('2 调节环境', '滑杆结束 → env + persist'),
    ('3 点击运行', '按钮 → runRules'),
    ('4 替换设备', 'devices = result.devices'),
    ('5 写入日志', 'logs[0] → RunLog'),
    ('6 标记冲突', '规则卡读取 lastLog'),
    ('7 编辑规则', 'validateRule → saveRule'),
    ('8 重启恢复', 'loadState → 已恢复上次进度'),
]
for i, (title, sub) in enumerate(steps):
    col = i % 4
    row = i // 4
    x = 55 + col * 435
    y = 160 + row * 300
    d.rounded_rectangle((x, y, x + 390, y + 190), radius=16, fill=CARD, outline=BORDER, width=2)
    d.rounded_rectangle((x, y, x + 390, y + 8), radius=4, fill=XIAO if i < 4 else CHEN)
    d.text((x + 20, y + 24), title, font=F(B, 32), fill=INK)
    d.text((x + 20, y + 78), sub, font=F(R, 21), fill=MUTED)
    if col < 3:
        ax = x + 390
        d.line((ax + 5, y + 95, ax + 35, y + 95), fill=(150, 168, 190), width=3)
        d.polygon([(ax + 35, y + 95), (ax + 24, y + 87), (ax + 24, y + 103)], fill=(150, 168, 190))
# snake connector down on the right
d.line((1710, 350, 1710, 400), fill=(150, 168, 190), width=3)
d.line((1710, 400, 300, 400), fill=(150, 168, 190), width=3)
d.line((300, 400, 300, 450), fill=(150, 168, 190), width=3)
d.polygon([(300, 462), (292, 448), (308, 448)], fill=(150, 168, 190))
img.save(os.path.join(OUT, 'flow_ui.png'), quality=95)
print('saved')
