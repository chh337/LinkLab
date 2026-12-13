from PIL import Image, ImageDraw, ImageFont
import os

OUT = r'D:\cxdownload\work\report_assets'
W, H = 2400, 1250
BG = (247, 249, 252)
INK = (23, 37, 54)
MUTED = (95, 118, 148)
TEAL = (24, 160, 143)
BLUE = (45, 126, 210)
AMBER = (220, 140, 40)
CARD = (255, 255, 255)
BORDER = (216, 226, 239)

F_TITLE = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 50)
F_SUB = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 23)
F_STEP = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 23)
F_SMALL = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 18)
F_MONO = ImageFont.truetype(r'C:\Windows\Fonts\consola.ttf', 18)

img = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(img)
d.text((80, 50), '规则引擎执行流程与冲突裁决', font=F_TITLE, fill=INK)
d.text((82, 114), 'runRules(rules, devices, env, scenarioName, now) 的确定性执行链', font=F_SUB, fill=MUTED)

steps = [
    ('1  输入快照', 'EnvState + 设备数组\n+ 规则数组', TEAL),
    ('2  优先级排序', 'priority 降序\n同优先级按 id 升序', TEAL),
    ('3  条件求值', 'ALL / ANY\n逐条比较环境指标', TEAL),
    ('4  动作提案', '每条命中规则\n展开为设备动作', BLUE),
    ('5  冲突分组', '按 deviceId + property\n聚合提案', AMBER),
    ('6  优先级裁决', '高优先级胜出\n同级按规则顺序', AMBER),
    ('7  应用与限幅', '复制设备后修改\nclamp 到属性范围', TEAL),
    ('8  生成日志', '触发链 / 冲突 / 动作\n/ 前后值 / 顺序', TEAL),
]
x0, y0, w, h, gap = 85, 230, 255, 190, 27
for i, (title, body, color) in enumerate(steps):
    x = x0 + i * (w + gap)
    d.rounded_rectangle((x, y0, x + w, y0 + h), radius=18, fill=CARD, outline=BORDER, width=2)
    d.rounded_rectangle((x, y0, x + w, y0 + 8), radius=4, fill=color)
    d.text((x + 18, y0 + 24), title, font=F_STEP, fill=INK)
    d.multiline_text((x + 18, y0 + 66), body, font=F_SMALL, fill=MUTED, spacing=7, align='left')
    if i < len(steps) - 1:
        ax = x + w + 4
        d.line((ax, y0 + h // 2, ax + gap - 10, y0 + h // 2), fill=(150, 168, 190), width=3)
        d.polygon([(ax + gap - 10, y0 + h // 2), (ax + gap - 22, y0 + h // 2 - 8),
                   (ax + gap - 22, y0 + h // 2 + 8)], fill=(150, 168, 190))

# Example strip
d.rounded_rectangle((85, 500, W - 85, 735), radius=22, fill=CARD, outline=BORDER, width=2)
d.text((115, 525), '真实示例：夏夜闷热 31°C / 76% / 60 lux', font=F_STEP, fill=INK)
lines = [
    ('命中', 'P9 高温制冷（温度 > 28） · P7 暗光开灯（光照 < 300） · P3 深夜柔光（光照 < 80）'),
    ('冲突', 'P7 主灯亮度=70% 与 P3 主灯亮度=20% 同时控制 light.brightness'),
    ('裁决', 'P7 优先级 7 > P3 优先级 3，保留 70%，P3 记入 losers'),
    ('动作', '1 空调.开关 关闭→开启  2 空调.设定温度 26→24  3 主灯.开关 关闭→开启  4 主灯.亮度 60→70'),
]
yy = 575
for tag, text in lines:
    d.rounded_rectangle((115, yy - 3, 190, yy + 25), radius=7, fill=(235, 246, 244))
    d.text((135, yy), tag, font=F_SMALL, fill=TEAL)
    d.text((205, yy), text, font=F_SMALL, fill=INK)
    yy += 38

# Design notes
d.rounded_rectangle((85, 780, 1160, 1165), radius=22, fill=CARD, outline=BORDER, width=2)
d.text((115, 805), '确定性保证', font=F_STEP, fill=INK)
notes = [
    '• 不修改入参：先 clone 设备，再应用动作',
    '• 不依赖真实硬件：环境与设备均为 Mock 数据',
    '• 所有动作 clamp 到属性范围，越界不崩溃',
    '• 冲突只记录“目标值不同”的提案，同值不误报',
    '• 日志写入 state.logs 后由 Preferences 持久化',
]
yy = 850
for note in notes:
    d.text((118, yy), note, font=F_SMALL, fill=MUTED)
    yy += 38

d.rounded_rectangle((1200, 780, W - 85, 1165), radius=22, fill=CARD, outline=BORDER, width=2)
d.text((1230, 805), '接口契约', font=F_STEP, fill=INK)
code = [
    'runRules(rules, devices, env,',
    '        scenarioName, now): RunResult',
    '',
    'RunResult { devices, log, changed }',
    'RunLog { matchedRules, conflicts,',
    '         actions, env, note }',
    '',
    'validateRule(rule, devices): string[]',
]
yy = 850
for line in code:
    d.text((1230, yy), line, font=F_MONO, fill=(45, 60, 80))
    yy += 30

img.save(os.path.join(OUT, 'rule_engine_flow.png'), quality=95)
print('flow saved')
