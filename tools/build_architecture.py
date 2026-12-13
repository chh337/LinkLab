from PIL import Image, ImageDraw, ImageFont
import os

OUT = r'D:\cxdownload\work\report_assets'
os.makedirs(OUT, exist_ok=True)

W, H = 2400, 1500
BG = (247, 249, 252)
INK = (23, 37, 54)
MUTED = (95, 118, 148)
CHEN = (24, 160, 143)
XIAO = (45, 126, 210)
SHARED = (122, 136, 158)
CARD = (255, 255, 255)
BORDER = (216, 226, 239)

font_path = r'C:\Windows\Fonts\msyh.ttc'
bold_path = r'C:\Windows\Fonts\msyhbd.ttc'
F_TITLE = ImageFont.truetype(bold_path, 58)
F_SUB = ImageFont.truetype(font_path, 26)
F_LAYER = ImageFont.truetype(bold_path, 30)
F_BOX = ImageFont.truetype(bold_path, 28)
F_SMALL = ImageFont.truetype(font_path, 23)
F_LEGEND = ImageFont.truetype(font_path, 20)


def rr(draw, box, radius=20, fill=CARD, outline=BORDER, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def box(draw, x, y, w, h, title, sub, owner):
    color = CHEN if owner == '陈' else XIAO if owner == '肖' else SHARED
    rr(draw, (x, y, x + w, y + h))
    draw.rounded_rectangle((x, y, x + 8, y + h), radius=4, fill=color)
    draw.text((x + 22, y + 16), title, font=F_BOX, fill=INK)
    draw.text((x + 22, y + 54), sub, font=F_SMALL, fill=MUTED)
    draw.rounded_rectangle((x + w - 56, y + 14, x + w - 16, y + 42), radius=8,
                           fill=(236, 248, 246) if owner == '陈' else (234, 243, 253) if owner == '肖'
                           else (240, 243, 247))
    draw.text((x + w - 46, y + 18), owner, font=F_SMALL, fill=color)


def arrow(draw, x1, y1, x2, y2):
    draw.line((x1, y1, x2, y2), fill=(150, 168, 190), width=3)
    draw.polygon([(x2, y2), (x2 - 7, y2 - 13), (x2 + 7, y2 - 13)], fill=(150, 168, 190))


img = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(img)
d.text((80, 54), '联动实验室 LinkLab · 系统整体架构', font=F_TITLE, fill=INK)
d.text((82, 120), 'HarmonyOS 5.0.5 / ArkTS + ArkUI / Stage 模型 · 个人负责范围以颜色标识',
       font=F_SUB, fill=MUTED)

layers = [
    (170, 400, '表现层  Presentation', 'ArkUI 页面、组件与交互状态'),
    (500, 750, '业务层  Domain & Rule Engine', '条件判断、冲突裁决、设备联动'),
    (850, 1090, '数据层  Persistence', '状态快照、序列化、Preferences'),
    (1190, 1360, '基础设施与测试  Runtime & Test', 'Ability、预览器、自动化测试'),
]
for (top, bottom, name, desc) in layers:
    d.rounded_rectangle((70, top, W - 70, bottom), radius=26, fill=(241, 245, 250), outline=(228, 235, 244), width=2)
    d.text((96, top + 16), name, font=F_LAYER, fill=INK)
    d.text((96, top + 52), desc, font=F_SMALL, fill=MUTED)

box(d, 110, 245, 400, 120, '总览 Dashboard', '环境仪表 / 演练 / 设备', '肖')
box(d, 540, 245, 400, 120, '规则 Rules', '规则卡 / 启停 / 冲突', '肖')
box(d, 970, 245, 400, 120, '场景 Scenarios', '3 场景 / 载入 / 快照', '肖')
box(d, 1400, 245, 400, 120, '日志 Logs', '触发链 / 冲突 / 顺序', '肖')
box(d, 1830, 245, 400, 120, '规则编辑器', '条件 / 动作 / 优先级', '肖')

box(d, 110, 590, 450, 140, 'RuleEngine', '排序 / 求值 / 提案', '陈')
box(d, 600, 590, 450, 140, 'ConflictResolver', '同属性分组 / 优先级', '陈')
box(d, 1090, 590, 410, 140, 'RuleValidator', '阈值 / 重复 / 合法性', '陈')
box(d, 1540, 590, 330, 140, 'DeviceState', '4 类设备 / 限幅', '陈')
box(d, 1910, 590, 320, 140, 'Scenario', '环境 + 设备快照', '肖')

box(d, 110, 928, 420, 145, 'StateCodec', 'JSON 编解码 / 迁移', '陈')
box(d, 580, 928, 420, 145, 'PreferencesStore', 'linklab_store 读写', '陈')
box(d, 1050, 928, 430, 145, 'PersistedState v1', 'rules/devices/logs/env', '共')
box(d, 1530, 928, 350, 145, 'Demo Fixtures', '默认规则 / 场景', '肖')
box(d, 1920, 928, 310, 145, '截图与录屏', '真实预览证据', '肖')

box(d, 110, 1268, 410, 90, 'EntryAbility', '窗口与页面入口', '共')
box(d, 560, 1268, 430, 90, 'Hypium 本地测试', '12 条业务用例', '陈')
box(d, 1030, 1268, 430, 90, 'Node 逻辑测试', '12 条正常/边界/异常', '陈')
box(d, 1500, 1268, 400, 90, 'DevEco Previewer', '运行、交互与录屏', '肖')
box(d, 1940, 1268, 290, 90, '测试报告与证据', '日志 / 覆盖率 / 截图', '共')

for x in (310, 740, 1170, 1600, 2030):
    arrow(d, x, 365, x, 580)
for x in (330, 730, 1120, 1600, 1900):
    arrow(d, x, 730, x, 918)
for x in (310, 780, 1250, 1700, 2050):
    arrow(d, x, 1073, x, 1258)

d.rounded_rectangle((1660, 70, 2320, 150), radius=16, fill=CARD, outline=BORDER, width=2)
d.rounded_rectangle((1690, 92, 1710, 112), radius=4, fill=CHEN)
d.text((1722, 86), '陈浩浩：引擎/持久化/测试', font=F_LEGEND, fill=INK)
d.rounded_rectangle((1690, 120, 1710, 140), radius=4, fill=XIAO)
d.text((1722, 114), '肖志成：界面/场景/演示', font=F_LEGEND, fill=INK)
d.rounded_rectangle((1990, 92, 2010, 112), radius=4, fill=SHARED)
d.text((2022, 86), '共同：入口/契约/集成', font=F_LEGEND, fill=INK)

img.save(os.path.join(OUT, 'architecture.png'), quality=95)
print('architecture saved')
