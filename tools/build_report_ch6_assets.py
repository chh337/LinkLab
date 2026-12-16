from PIL import Image, ImageDraw, ImageFont
import os

OUT = r'D:\cxdownload\work\report_assets'
BG = (246, 248, 251)
INK = (22, 36, 53)
MUTED = (92, 112, 138)
CHEN = (24, 160, 143)
XIAO = (45, 126, 210)
CARD = (255, 255, 255)
BORDER = (210, 220, 234)
B = r'C:\Windows\Fonts\msyhbd.ttc'
R = r'C:\Windows\Fonts\msyh.ttc'


def F(path, size):
    return ImageFont.truetype(path, size)


def load(name, box):
    im = Image.open(os.path.join(OUT, name)).convert('RGB')
    return im.crop(box)


def label(d, x, y, text, color=INK, size=28):
    d.text((x, y), text, font=F(B, size), fill=color)


def pair(names, labels, out, crop=(0, 0, 900, 1200), panel=(520, 630)):
    ims = [load(n, crop).resize(panel, Image.LANCZOS) for n in names]
    gap = 26
    top = 62
    w = panel[0] * 2 + gap * 3
    h = top + panel[1] + gap
    canvas = Image.new('RGB', (w, h), BG)
    d = ImageDraw.Draw(canvas)
    x = gap
    for im, text in zip(ims, labels):
        label(d, x, 16, text, size=26)
        canvas.paste(im, (x, top))
        d.rectangle((x - 2, top - 2, x + im.width + 1, top + im.height + 1), outline=BORDER, width=2)
        x += im.width + gap
    canvas.save(os.path.join(OUT, out), quality=95)
    print(out, canvas.size)


def roadmap(title, subtitle, items, out, accent):
    W, H = 1680, 760
    canvas = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(canvas)
    d.text((54, 36), title, font=F(B, 50), fill=INK)
    d.text((56, 100), subtitle, font=F(R, 24), fill=MUTED)
    # timeline
    y = 250
    x0, x1 = 280, 1400
    d.line((x0, y + 90, x1, y + 90), fill=(170, 186, 205), width=4)
    for i, (head, body) in enumerate(items):
        cx = x0 + i * (x1 - x0) // 2
        d.ellipse((cx - 16, y + 74, cx + 16, y + 106), fill=accent)
        bx = cx - 230
        d.rounded_rectangle((bx, y - 20, bx + 460, y + 285), radius=18, fill=CARD, outline=BORDER, width=2)
        d.text((bx + 24, y + 5), head, font=F(B, 30), fill=accent)
        # wrap body at ~15 Chinese chars
        words = body
        lines = words.split('\n')
        for j, line in enumerate(lines[:4]):
            d.text((bx + 24, y + 68 + j * 45), line, font=F(R, 24), fill=INK)
    d.text((56, 690), '资料路径：HarmonyOS 官方文档 / 本机 SDK .d.ts / DevEco 日志与测试证据', font=F(R, 22), fill=MUTED)
    canvas.save(os.path.join(OUT, out), quality=95)
    print(out, canvas.size)


def evidence_b():
    W, H = 1600, 880
    canvas = Image.new('RGB', (W, H), (15, 23, 36))
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((36, 36, W - 36, H - 36), radius=22, fill=(18, 28, 43), outline=(43, 60, 82), width=2)
    d.text((76, 62), 'LinkLabUiContract · Hypium', font=F(B, 40), fill=(94, 234, 212))
    d.text((76, 118), '界面依赖的数据契约测试 / 手工验收记录', font=F(R, 24), fill=(150, 170, 195))
    rows = [
        ('scenario_snapshot_isolated', 'Success', '原场景亮度 60；副本改 99 后原场景不变'),
        ('scenario_save_round_trip', 'Success', '场景数 3 → 4；名称、20/40/300 环境恢复'),
        ('device_status_text', 'Success', '已关闭 / 24°C / 开合 100% / 2 档'),
    ]
    y = 190
    for name, status, desc in rows:
        d.text((80, y), name, font=F(B, 28), fill=(235, 242, 250))
        d.text((820, y), status, font=F(B, 28), fill=(94, 234, 212))
        d.text((80, y + 40), desc, font=F(R, 22), fill=(150, 170, 195))
        y += 120
    d.line((80, y - 10, W - 80, y - 10), fill=(43, 60, 82), width=2)
    d.text((80, y + 20), '手工验收：光照 80/79 冲突标记 · 编辑器空名称拦截 · 重启恢复', font=F(R, 24), fill=(255, 196, 120))
    d.text((80, H - 78), '证据：docs/test-evidence/hypium_test_result.txt · docs/screenshots', font=F(R, 21), fill=(120, 140, 163))
    canvas.save(os.path.join(OUT, 'test_evidence_b.png'), quality=95)
    print('test_evidence_b.png', canvas.size)


if __name__ == '__main__':
    pair(['app_rules.png', 'app_editor.png'], ['规则：P7 冲突标记', '编辑器：条件 / 动作 / 优先级'],
         'app_rule_editor_pair.png')
    pair(['app_scenarios.png', 'app_editor.png'], ['场景：3 组快照', '编辑器：设备 / 条件 / 动作'],
         'app_scenario_editor_pair.png')
    # logs focus
    im = load('app_logs.png', (0, 0, 900, 1150))
    im.save(os.path.join(OUT, 'app_logs_focus.png'), quality=95)
    print('app_logs_focus.png', im.size)
    roadmap('后续学习路线：引擎与数据', '从当前规则引擎继续往下走的三步',
            [('近期 1–2 周', 'RDB 表结构、事务与迁移\n把日志改成可查询的历史记录'),
             ('中期 1–2 月', '规则 DSL、跨属性冲突\n支持可配置的冲突策略'),
             ('长期', '多设备协同、边缘计算与端侧智能\n把单步执行扩展为场景编排')],
            'roadmap_engine.png', CHEN)
    roadmap('后续学习路线：ArkUI 与交互', '从 V1 状态管理继续往下走的三步',
            [('近期 1–2 周', '@ObservedV2 / @Trace\n把设备卡与日志改成可观察模型'),
             ('中期 1–2 月', '响应式断点、LazyForEach\n更细组件拆分与平板布局'),
             ('长期', 'UI 自动化、真机性能与无障碍\nPreviewer 验收升级为回归流水线')],
            'roadmap_ui.png', XIAO)
    evidence_b()
