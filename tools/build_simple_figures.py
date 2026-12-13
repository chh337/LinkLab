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


# ---------------- architecture ----------------
W, H = 1800, 1150
img = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(img)
d.text((50, 32), '联动实验室 LinkLab · 系统整体架构', font=F(B, 50), fill=INK)
d.text((52, 95), 'HarmonyOS 5.0.5 / ArkTS + ArkUI / Stage 模型', font=F(R, 24), fill=MUTED)
# legend
d.rounded_rectangle((1150, 30, 1750, 112), radius=14, fill=CARD, outline=BORDER, width=2)
d.rectangle((1175, 52, 1195, 70), fill=CHEN)
d.text((1205, 48), '陈：引擎/持久化/测试', font=F(R, 20), fill=INK)
d.rectangle((1175, 82, 1195, 100), fill=XIAO)
d.text((1205, 78), '肖：界面/场景/演示', font=F(R, 20), fill=INK)

layers = [
    (145, '表现层'),
    (375, '业务层'),
    (605, '数据层'),
    (835, '基础设施与测试'),
]
for top, name in layers:
    d.rounded_rectangle((40, top, 1760, top + 200), radius=20, fill=(241, 245, 250), outline=(228, 235, 244), width=2)
    d.text((60, top + 10), name, font=F(B, 28), fill=INK)

# presentation
box(d, 60, 190, 520, 135, '总览 Dashboard', '环境仪表 / 演练 / 设备', '肖')
box(d, 640, 190, 520, 135, '规则 / 编辑器', '规则卡 / 条件动作 / 校验', '肖')
box(d, 1220, 190, 520, 135, '场景 / 日志', '3 场景 / 执行链 / 冲突', '肖')

# business
box(d, 60, 420, 520, 135, 'RuleEngine + Conflict', '排序 / 求值 / 优先级裁决', '陈')
box(d, 640, 420, 520, 135, 'RuleValidator', '阈值 / 重复 / 合法性', '陈')
box(d, 1220, 420, 520, 135, 'DeviceState + Scenario', '4 类设备 / 快照', '陈')

# data
box(d, 60, 650, 520, 135, 'StateCodec', 'JSON 编解码 / 迁移', '陈')
box(d, 640, 650, 520, 135, 'PreferencesStore', 'linklab_store 读写', '陈')
box(d, 1220, 650, 520, 135, 'PersistedState v1', 'rules/devices/logs/env', '共')

# runtime
box(d, 60, 880, 520, 135, 'EntryAbility', '窗口 / 页面入口', '共')
box(d, 640, 880, 520, 135, 'Hypium / Node 测试', '12 + 12 条用例', '陈')
box(d, 1220, 880, 520, 135, 'DevEco Previewer', '真实运行 / 截图录屏', '肖')

for x in (320, 900, 1480):
    for y1, y2 in ((325, 415), (555, 645), (785, 875)):
        d.line((x, y1, x, y2), fill=(150, 168, 190), width=3)
        d.polygon([(x, y2), (x - 8, y2 - 14), (x + 8, y2 - 14)], fill=(150, 168, 190))
img.save(os.path.join(OUT, 'architecture_simple.png'), quality=95)

# ---------------- flow ----------------
W, H = 1800, 840
img = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(img)
d.text((44, 28), '规则引擎执行流程', font=F(B, 50), fill=INK)
d.text((46, 90), 'runRules(rules, devices, env, scenarioName, now)', font=F(R, 23), fill=MUTED)
steps = [
    ('1 输入', '规则 + 设备 + 环境'),
    ('2 排序', 'priority 降序 / id 升序'),
    ('3 求值', 'ALL / ANY 条件'),
    ('4 提案', '命中规则展开动作'),
    ('5 分组', 'deviceId + property'),
    ('6 裁决', '高优先级胜出'),
    ('7 应用', '副本执行 / clamp'),
    ('8 日志', '冲突 / 顺序 / 前后值'),
]
for i, (title, sub) in enumerate(steps):
    col = i % 4
    row = i // 4
    x = 55 + col * 435
    y = 160 + row * 300
    d.rounded_rectangle((x, y, x + 390, y + 190), radius=16, fill=CARD, outline=BORDER, width=2)
    d.rounded_rectangle((x, y, x + 390, y + 8), radius=4, fill=CHEN if i < 6 else XIAO)
    d.text((x + 20, y + 24), title, font=F(B, 32), fill=INK)
    d.text((x + 20, y + 78), sub, font=F(R, 21), fill=MUTED)
    if col < 3:
        ax = x + 390
        d.line((ax + 5, y + 95, ax + 35, y + 95), fill=(150, 168, 190), width=3)
        d.polygon([(ax + 35, y + 95), (ax + 24, y + 87), (ax + 24, y + 103)], fill=(150, 168, 190))
# down arrow from row 1 end to row 2 start
d.line((1710, 350, 1710, 395), fill=(150, 168, 190), width=3)
d.line((1710, 395, 1715, 395), fill=(150, 168, 190), width=3)
d.polygon([(1710, 410), (1702, 396), (1718, 396)], fill=(150, 168, 190))
img.save(os.path.join(OUT, 'flow_simple.png'), quality=95)
print('saved')
