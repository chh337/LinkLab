# -*- coding: utf-8 -*-
"""Fill the official personal report template with LinkLab content."""
import json
import os
import sys
import textwrap

sys.path.insert(0, r'D:\Users\haohao\Documents\deepseek-harness\default-workspace')
import docx_util as U

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.text.paragraph import Paragraph

TEMPLATE = r'D:\cxdownload\鸿蒙高级应用开发工程师认证_期末大作业个人报告模板.docx'
ROOT = r'D:\cxdownload\work\SmartDormLink'
ASSETS = r'D:\cxdownload\work\report_assets'
OUT_DIR = r'D:\cxdownload'
OLD_DIR = r'D:\cxdownload\work\old_reports'
COMMIT_FILE = os.path.join(ROOT, 'docs', 'commit-records.json')


def read(path):
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()


def extract(text, start, end):
    a = text.index(start)
    b = text.index(end, a + len(start))
    return text[a:b].strip('\n')


def set_run(run, size=12, bold=False, color='000000', font='宋体', latin='Times New Roman'):
    run.font.name = latin
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts')
        rpr.append(rfonts)
    rfonts.set(qn('w:ascii'), latin)
    rfonts.set(qn('w:hAnsi'), latin)
    rfonts.set(qn('w:eastAsia'), font)


def clear_para(para):
    for r in list(para.runs):
        r._element.getparent().remove(r._element)


def body(para, text):
    clear_para(para)
    para.style = 'Normal'
    pf = para.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.first_line_indent = Pt(24)
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.line_spacing = Pt(22)
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    run = para.add_run(text)
    set_run(run, size=12)


def cover_line(para, label, value):
    clear_para(para)
    r1 = para.add_run(label)
    set_run(r1, size=15)
    r2 = para.add_run(value)
    set_run(r2, size=15, bold=True)


def cell_text(cell, text, size=9.0, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ''
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    run = p.add_run(str(text))
    set_run(run, size=size, bold=bold)


def fill_table(table, rows, size=9.0):
    while len(table.rows) < len(rows) + 1:
        table.add_row()
    for ri, row in enumerate(rows, start=1):
        for ci, val in enumerate(row):
            cell_text(table.rows[ri].cells[ci], val, size=size)


def add_figure_before(anchor, path, width_cm):
    p = anchor.insert_paragraph_before()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(path, width=Cm(width_cm))
    U.keep_with_next(p)
    anchor.paragraph_format.keep_with_next = False


def find_caption(doc, prefix):
    for p in doc.paragraphs:
        if p.text.strip().startswith(prefix):
            return p
    raise ValueError('caption not found: ' + prefix)


def add_code_after(anchor, code, size=8.2):
    raw_lines = code.strip('\n').split('\n')
    lines = []
    for line in raw_lines:
        if U._units(line) <= 86:
            lines.append(line)
        else:
            lines.extend(textwrap.wrap(line, width=86, subsequent_indent='    ',
                                       break_long_words=True, break_on_hyphens=False))
    cur = anchor
    for line in lines:
        new_p = OxmlElement('w:p')
        cur._p.addnext(new_p)
        para = Paragraph(new_p, anchor._parent)
        pf = para.paragraph_format
        pf.first_line_indent = Pt(0)
        pf.left_indent = Cm(0.5)
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        pf.line_spacing = Pt(11.5)
        run = para.add_run(line if line else ' ')
        set_run(run, size=size, font='Consolas', latin='Consolas')
        shade = OxmlElement('w:shd')
        shade.set(qn('w:val'), 'clear')
        shade.set(qn('w:color'), 'auto')
        shade.set(qn('w:fill'), 'F3F5F7')
        para._p.get_or_add_pPr().append(shade)
        cur = para
    # small spacer after code
    new_p = OxmlElement('w:p')
    cur._p.addnext(new_p)
    para = Paragraph(new_p, anchor._parent)
    para.paragraph_format.space_before = Pt(0)
    para.paragraph_format.space_after = Pt(0)
    para.paragraph_format.line_spacing = Pt(6)


def add_para_after_table(table, text):
    p = OxmlElement('w:p')
    table._tbl.addnext(p)
    para = Paragraph(p, table._parent)
    body(para, text)
    return para


def files_for(message):
    if message.startswith('chore: scaffold'):
        return 'AppScope、module.json5、resources、build-profile'
    if message.startswith('feat(model)'):
        return 'model/Models.ets、model/Defaults.ets'
    if message.startswith('feat(engine)'):
        return 'logic/RuleEngine.ets'
    if message.startswith('feat(persistence)'):
        return 'logic/StateCodec.ets、data/PreferencesStore.ets'
    if message.startswith('feat(ui)'):
        return 'pages/Index.ets'
    if message.startswith('test(ui)'):
        return 'test/LinkLabUiContract.test.ets'
    if message.startswith('test(core)'):
        return 'test/LinkLab.test.ets、tests/'
    if message.startswith('docs(demo)'):
        return 'docs/screenshots、docs/media'
    if message.startswith('docs: add requirements'):
        return 'README、docs/软件需求说明书.md、docs/figures'
    if message.startswith('docs: record'):
        return 'docs/commit-records.json'
    if message.startswith('chore: add report'):
        return 'tools/build_reports.py'
    return 'docs、tools'


def commits_for(author):
    with open(COMMIT_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    rows = []
    for c in data:
        if c['author'] == author:
            rows.append((c['hash'], c['message'], files_for(c['message'])))
    return rows


def fill_project_table(doc, member):
    table = doc.tables[4]
    rows = [
        ('作品名称', '联动实验室 LinkLab'),
        ('指定主题', '联动实验室'),
        ('姓名（学号）', f"{member['name']}（{member['sid']}）"),
        ('GitHub账号', member['github']),
        ('GitHub仓库链接', 'https://github.com/chh337/LinkLab'),
        ('小组成员', member['partner']),
        ('开发环境', 'DevEco Studio 5.0.13.230 / HarmonyOS SDK 5.0.5（API 17）'),
    ]
    fill_table(table, rows, size=10.0)
    for row in table.rows:
        cell_text(row.cells[0], row.cells[0].text, size=10.0, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)


def fill_modules(doc, member):
    table = doc.tables[5]
    if member['role'] == 'engine':
        rows = [
            ('领域模型 / 种子数据', '定义规则、条件、动作、设备、场景、日志与持久化快照；提供 4 设备/5 规则/3 场景默认数据', 'JSON/对象 → 强类型模型', '陈浩浩'),
            ('规则引擎 / 冲突裁决', '优先级排序、ALL/ANY 求值、动作提案、同属性冲突裁决、限幅与日志生成', '规则 + 环境 + 设备 → RunResult', '陈浩浩'),
            ('状态编解码 / 持久化', 'PersistedState 编解码、缺省/损坏/旧数据迁移、Preferences 读写', 'PersistedState ↔ JSON/Prefs', '陈浩浩'),
            ('表现层 / 交互', '总览、规则、场景、日志四个页签，规则编辑器、设备卡片、场景与日志可视化', '用户操作 → 页面状态', '肖志成'),
            ('入口与集成', 'EntryAbility 窗口与页面入口，四个业务接口的集成联调', 'Ability → Index', '共同'),
        ]
    else:
        rows = [
            ('总览 / 设备卡片', '环境三环仪表、三路滑杆、运行/重置/实时开关、4 张设备卡片', 'Env/Device → UI 状态', '肖志成'),
            ('规则页 / 编辑器', '规则卡片、启停、冲突标记、条件/动作/优先级编辑、校验反馈', 'Rule → 可编辑表单', '肖志成'),
            ('场景页 / 日志页', '3 组场景、当前标记、载入/另存/覆盖；执行链、冲突原因、动作顺序', 'Scenario/RunLog → UI', '肖志成'),
            ('规则引擎 / 持久化', '条件求值、冲突裁决、状态快照与 Preferences 读写', '规则/设备/环境 → RunResult/PersistedState', '陈浩浩'),
            ('入口与集成', 'EntryAbility 窗口与页面入口，四个业务接口的集成联调', 'Ability → Index', '共同'),
        ]
    fill_table(table, rows, size=8.8)


def fill_data(doc, member):
    table = doc.tables[6]
    rows = [
        ('AutomationRule', 'id: string；priority: number；matchMode: all/any；conditions: Condition[]；actions: RuleAction[]', '一条带优先级的联动规则', '随 PersistedState 写入 Preferences JSON'),
        ('Condition / RuleAction', 'metric/op/value；deviceId/property/value', '条件与设备动作', '嵌入 AutomationRule'),
        ('DeviceState', 'power: boolean；brightness/targetTemp/openPercent/level: number', '4 类设备状态与属性限幅', '设备数组 JSON；启动时恢复'),
        ('RunLog / PersistedState', 'env、matchedRules、conflicts、actions；version、rules、devices、scenarios、logs、env', '执行证据与完整快照', 'JSON，日志最多 50 条'),
    ]
    fill_table(table, rows, size=8.6)
    add_para_after_table(table, '数据对象以 Models.ets 为唯一来源，页面不维护平行结构。DeviceState 的 setProperty 统一做 clamp，'
                                '避免越界值进入日志；PersistedState 增加 env 字段后，重启时不再出现“场景名是夏夜闷热、数值却是默认 28”的割裂。')


def fill_interfaces(doc, member):
    table = doc.tables[7]
    rows = [
        ('runRules', 'rules: AutomationRule[]；devices: DeviceState[]；env: EnvState；scenarioName: string；now: number', 'RunResult（devices/log/changed）', '无规则命中返回空 matchedRules；同属性不同值进入冲突裁决；动作值 clamp'),
        ('validateRule', 'rule: AutomationRule；devices: DeviceState[]', 'string[] 错误列表', '空名称、优先级越界、阈值越界、重复控制均返回可读错误'),
        ('StateCodec.encode / decode', 'PersistedState / string', 'string / PersistedState | null', '损坏 JSON 返回 null；缺少 env 按场景迁移；场景少于 2 组补默认'),
        ('PreferencesStore.save / load', 'PersistedState / 无', 'boolean / PersistedState | null', 'Context 初始化失败返回 false；读取失败返回 null，页面回退种子数据'),
    ]
    fill_table(table, rows, size=8.4)


def fill_commits(doc, member):
    table = doc.tables[8]
    rows = commits_for(member['name'])
    if not rows:
        rows = [('（推送后生成）', '见仓库 git log', '—')]
    fill_table(table, rows, size=8.6)


def fill_tests(doc, member):
    table = doc.tables[9]
    if member['role'] == 'engine':
        rows = [
            ('正常', '31/76/60，默认 5 条规则；点击运行演练', '命中 P9/P7/P3；主灯亮度冲突由 P7 以 70% 胜出；空调 24°C；4 个动作', 'Hypium normal_summer_night：Success；日志显示 3 条命中、1 处冲突、4 个动作'),
            ('边界', '仅保留 P9，温度 28 与 28.5 两组', '28 不满足“>28”命中 0；28.5 命中 1', 'boundary_temperature：Success；两个断言均通过'),
            ('异常', 'decode("{broken")、decode("{}")、空字符串', '返回 null，页面回退种子数据，不崩溃', 'persistence_bad_json：Success；三个输入均返回 null'),
        ]
    else:
        rows = [
            ('正常', '33/50/900 点击运行；场景卡载入夏夜闷热', '双条件 P8 命中，窗帘 0%；原场景快照不被修改', 'T02/T10：Success；窗帘 0%，scenario.devices[0].brightness 仍为 60'),
            ('边界', '光照 80 与 79；设备状态文案', '80 不命中“<80”，79 命中；空调 24°C、窗帘 100%、加湿器 2 档文案正确', 'T04/T12：Success；断言全部通过'),
            ('异常', '编辑器空名称/非法优先级；损坏 JSON 恢复', '保存被拦截并显示错误；坏数据回退默认场景', 'T06/T08：Success；错误列表非空，decode 返回 null'),
        ]
    fill_table(table, rows, size=8.6)


def fill_cover(doc, member):
    cover_line(doc.paragraphs[11], '     学生姓名：         ', member['name'])
    cover_line(doc.paragraphs[12], '     学    号：         ', member['sid'])


def base_report(member):
    doc = Document(TEMPLATE)
    fill_cover(doc, member)
    fill_project_table(doc, member)
    fill_modules(doc, member)
    fill_data(doc, member)
    fill_interfaces(doc, member)
    fill_commits(doc, member)
    fill_tests(doc, member)
    for p in doc.paragraphs:
        text = p.text.strip()
        if p.style.name == 'Heading 2' and text == '接口设计':
            p.paragraph_format.page_break_before = True
    for table in doc.tables:
        for row in table.rows:
            trPr = row._tr.get_or_add_trPr()
            cant = OxmlElement('w:cantSplit')
            trPr.append(cant)
    return doc


def report_a():
    member = {
        'name': '陈浩浩', 'sid': '20230313101', 'github': 'chh337',
        'partner': '肖志成（xzc100，20230313119）', 'role': 'engine',
    }
    doc = base_report(member)
    prompts = [p for p in doc.paragraphs if p.style.name == '填写提示蓝色']
    assert len(prompts) == 15, len(prompts)
    body(prompts[0], 'LinkLab 面向智能宿舍场景，用户是希望用少量规则管理灯光、空调、窗帘和加湿器的学生。'
                '应用把“环境满足什么条件时执行哪些设备动作”抽象为可编辑规则：用户先在总览调节温度、湿度、光照，'
                '再运行规则引擎，页面立即显示哪些规则命中、哪些设备发生变化；如果两条规则争抢同一设备属性，'
                '应用按优先级裁决，并把冲突双方、胜出值和执行顺序写入日志。用户还可以把当前环境和设备快照保存为场景，'
                '下次一键复现；退出应用后重新打开，规则、设备、场景、日志与环境都会恢复。')
    body(prompts[1], '已完成主题三的全部硬性要求：4 类设备（主灯/空调/窗帘/加湿器）、3 项环境数据（温度/湿度/光照）、'
                '5 条默认规则（P9 高温制冷、P8 强光遮阳双条件、P7 暗光开灯、P5 干燥加湿、P3 深夜柔光）、规则增删改启停、'
                '规则引擎、同属性冲突裁决、3 组场景、设备/环境快照、执行日志与 Preferences 持久化。'
                '实际操作为：场景页载入“夏夜闷热”→总览运行演练→观察主灯 70%、空调 24°C 和冲突提示→日志页查看 4 个动作→'
                '规则页看到 P7 冲突标记→退出重开确认“已恢复上次进度”。尚未完成的内容是真实硬件接入和云同步，'
                '当前环境与设备均为本地 Mock 数据，规则执行是确定性的单步计算。')
    body(prompts[2], '应用由表现层、业务层、数据层和基础设施四部分组成。表现层是 ArkUI 页面与组件，负责环境仪表、规则卡片、'
                '场景/日志展示和编辑器；业务层是 RuleEngine、ConflictResolver、RuleValidator 与 DeviceState，负责条件求值、'
                '动作提案、冲突裁决和限幅；数据层是 StateCodec 与 PreferencesStore，负责快照编解码、容错迁移和本地存储；'
                '基础设施层是 EntryAbility、DevEco Previewer 与 Hypium/Node 测试。一次“运行演练”的数据流是：页面把 rules/devices/env '
                '传给 runRules，引擎返回新的 devices、RunLog 和 changed，页面替换设备数组、把日志插入 logs[0]，'
                '再由 StateCodec 编码为 PersistedState 写入 Preferences。图中绿色为本人负责，蓝色为肖志成负责。')
    add_figure_before(find_caption(doc, '图2.1'), os.path.join(ASSETS, 'architecture_simple.png'), 13.0)
    body(prompts[3], '模块表说明各部分如何协同完成一次演练：表现层只负责收集输入和渲染结果；业务层不访问 UI、不读写 JSON，'
                '输入规则/设备/环境，输出 RunResult；数据层只接受 PersistedState，负责 JSON 与 Preferences；'
                '基础设施层提供 Ability 入口和测试/预览环境。模块之间通过四个接口连接：runRules、validateRule、'
                'StateCodec、PreferencesStore。开发中的一次典型衔接是“运行演练”：肖志成在总览按钮中调用 runRules，'
                '本人保证返回的 devices 是新数组、log 包含 matchedRules/conflicts/actions；页面用返回值替换状态后，'
                '设备卡片和日志页同步更新。')
    body(prompts[4], '本人负责业务与数据层：Models.ets 领域模型、Defaults.ets 种子数据、RuleEngine.ets 条件求值与冲突裁决、'
                'RuleValidator 校验、StateCodec.ets 编解码与容错、PreferencesStore.ets 持久化，以及 Hypium/Node 测试与最终集成。'
                '关键设计决定有三个：第一，引擎做成纯函数，入参不被修改，UI 用返回值替换设备数组；第二，冲突裁决不按“最后执行”，'
                '而按 priority 降序、同优先级按 id 升序稳定裁决；第三，PersistedState 增加 env 字段并在 decode 中做旧数据迁移，'
                '避免重启后环境与场景不一致。对应源码位置为 entry/src/main/ets/model、logic、data 三个目录。')
    body(prompts[5], '本人负责的核心业务是“规则执行”。用户点击运行后，应用先过滤停用规则并按优先级排序；再逐条计算条件，'
                'ALL 要求全部成立，ANY 任一成立；命中规则展开为设备动作提案，按 deviceId + property 分组；'
                '同组出现不同目标值时判定冲突，组内第一条胜出；最后在设备副本上按顺序执行动作，clamp 到属性范围并生成 RunLog。'
                '重要状态变化是 devices 从旧数组替换为新数组、lastLog 从空变为本次 RunLog；边界情况包括空规则、无命中、'
                '同优先级冲突、动作值越界和未知设备，分别返回空结果、空日志、按 id 裁决、限幅和跳过。')
    add_figure_before(find_caption(doc, '图3.1'), os.path.join(ASSETS, 'flow_simple.png'), 13.0)
    body(prompts[6], 'runRules 在“运行演练”和实时联动中被调用，输入是规则、设备、环境、场景名和时间戳，返回新设备数组、'
                'RunLog 与变化数量；validateRule 在编辑器保存时调用，返回错误数组，为空才写入 rules；'
                'StateCodec.encode/decode 在每次持久化和启动恢复时调用；PreferencesStore.save/load 负责实际文件读写。'
                '这些接口连接 UI 与业务/数据层。输入不符合预期时：空规则返回空 matchedRules；未知设备跳过动作；'
                '动作值越界 clamp；损坏 JSON 返回 null，页面回退 seedState，不把异常抛到 UI。')
    body(prompts[7], '核心代码选取 RuleEngine.ets 的 ruleMatches 与 resolveConflicts。前者解决“条件组合如何判断”，'
                '后者解决“同一设备属性被多条规则控制时谁赢”。ruleMatches 先判空，再按 ALL/ANY 统计命中数；'
                'resolveConflicts 先按 deviceId::property 分组，只在目标值不同时创建 ConflictRecord，胜出者固定为组内第一条，'
                '因为提案已按优先级排序。这样裁决与排序解耦，测试可以单独构造同级冲突。')
    rule_src = read(os.path.join(ROOT, 'entry', 'src', 'main', 'ets', 'logic', 'RuleEngine.ets'))
    add_code_after(prompts[7], extract(rule_src, 'export function ruleMatches', 'export function sortRules') + '\n\n' +
                   extract(rule_src, 'function resolveConflicts', 'function chooseWinners'))
    body(prompts[8], '技术选择上，ArkTS 的静态类型让 Rule/Condition/Action 在编译期就能发现字段错误；Map 用于按设备+属性分组，'
                '数组 clone 保证引擎不修改页面状态；ArkUI 的 @State 与 ForEach 负责“运行后页面立即更新”；'
                'Preferences 适合保存少量、启动即用的结构化状态，API 简单，不需要建表。局限是 Preferences 没有事务和复杂查询，'
                '数据量大时整体读写变慢，所以日志限制 50 条；预览器与真机数据目录不同，不能用“预览器没恢复”直接判断真机失败。'
                '这些限制在报告中如实说明，并通过 StateCodec 容错和 Hypium/Node 两层测试降低风险。')
    body(prompts[9], '测试围绕规则引擎的正常、边界和异常输入设计：正常用例验证夏夜场景的 3 条命中、1 处冲突和 4 个动作；'
                '边界用例验证温度 28/28.5、光照 80/79 的比较符边界；异常用例验证空名称、非法优先级、越界阈值、重复动作和损坏 JSON。'
                '测试数据直接构造 EnvState/AutomationRule，不依赖 UI 或真实硬件；Hypium 在 DevEco 本地测试任务中运行，'
                'Node 测试把同一份 Models/Defaults/RuleEngine/StateCodec 编译为 CommonJS 后运行，两层结果互相印证。')
    body(prompts[10], '实际执行结果：Hypium 12/12 通过（Tests run: 12, Failure: 0, Error: 0），Node 12/12 通过；'
                '行覆盖率 80.8%、函数 75.6%、分支 62.9%。关键断言包括 matchedRules.length=3、conflicts[0].winnerRuleId=rule_dark_light、'
                'devices[1].power=true、温度 28 不命中/28.5 命中、损坏 JSON 返回 null。测试原文见附录与 docs/test-evidence。')
    body(prompts[11], '开发中一次真实问题是“日志已更新、设备卡片仍显示已关闭”。定位后发现不是引擎算错，而是 ArkUI 的 ForEach 只用 device.id 作 key，'
                '设备对象属性变化后 key 不变，@Builder 拿到旧值；同时 PersistedState 最初漏了 env，重启后场景名与数值不一致。'
                '修复分两步：把 key 改为 id+power+brightness+targetTemp+openPercent+level 的复合 key；在 PersistedState 增加 env，'
                'decode 时缺少 env 就按 activeScenarioId 的场景环境迁移。修复后运行演练卡片立即变为亮度 70%/24°C，'
                '重启预览器显示“已恢复上次进度”且环境为 31/76/60。')
    body(prompts[12], '完整用户流程为：场景页载入“夏夜闷热”→总览运行演练→观察冲突提示与设备变化→日志页查看执行链→规则页查看冲突标记→'
                '打开编辑器新建规则。页面响应包括 Toast、保存状态、设备卡片刷新、冲突红色标记和日志动作序号；'
                '数据变化包括 devices 被新数组替换、logs[0] 插入本次 RunLog、lastLog 更新。最终完成一次从环境输入到设备联动、'
                '再到执行证据的完整任务。')
    add_figure_before(find_caption(doc, '图6.1'), os.path.join(ASSETS, 'app_triptych.png'), 14.0)
    body(prompts[13], '选取“夏夜闷热”场景的数据：载入后 env 为 31/76/60，4 台设备恢复场景快照；运行演练后 devices 变为主灯 70%、空调 24°C；'
                'applyScenario 和 runSimulation 都会调用 persist，把 PersistedState 写入 Preferences 的 linklab_state_v1。'
                '关闭并重开预览器后，页面顶部显示“已恢复上次进度”，环境仍为 31/76/60，设备仍为主灯 70%、空调 24°C，'
                '日志仍可查看。若 Preferences 不可用，页面显示“本地存储不可用”并退回内存模式，不崩溃。')
    add_figure_before(find_caption(doc, '图6.2'), os.path.join(ASSETS, 'app_recovery_pair.png'), 11.5)
    body(prompts[14], '这次作业让我把“规则”从一段 if-else 变成了可排序、可解释、可测试、可持久化的业务对象。最难的不是条件判断，'
                '而是定义冲突：什么算冲突、谁赢、为什么赢、输了怎么记录。把这些问题固定成 Proposal/ConflictRecord/ActionRecord 后，'
                '界面只需要展示结果，测试也可以直接构造输入。另一个收获是持久化不能最后再补：StateCodec 的字段、默认值、迁移和测试'
                '必须和业务模型一起设计，否则很容易出现“界面正常、重启丢数据”。')
    body(prompts[14], '对 Preferences 的认识是：它适合少量、结构化、启动即用的状态，API 简单，但没有事务、复杂查询和跨设备同步，'
                             '数据量大时整体读写会变慢，因此本项目把日志限制在 50 条，并用 StateCodec 做版本与容错。'
                             '查资料时我优先看本机 SDK 的 @ohos.data.preferences.d.ts 和 ArkUI 组件 d.ts，再对照官方文档与 DevEco 日志，'
                             '不只看博客。未来想继续学习 RDB 与数据迁移、ArkUI 状态管理 V2、规则 DSL 与跨属性冲突；'
                             '资料路径是 HarmonyOS 官方文档、@ohos.data.relationalStore.d.ts、ArkUI 状态管理章节和 Hypium 文档。')
    out = os.path.join(OUT_DIR, '鸿蒙高级应用开发工程师认证-20230313101-陈浩浩-期末大作业报告.docx')
    doc.save(out)
    return out


def report_b():
    member = {
        'name': '肖志成', 'sid': '20230313119', 'github': 'xzc100',
        'partner': '陈浩浩（chh337，20230313101）', 'role': 'ui',
    }
    doc = base_report(member)
    prompts = [p for p in doc.paragraphs if p.style.name == '填写提示蓝色']
    assert len(prompts) == 15, len(prompts)
    body(prompts[0], 'LinkLab 面向智能宿舍场景，用户是希望用少量规则管理灯光、空调、窗帘和加湿器的学生。'
                '本人负责应用的表现层：把环境仪表、设备状态、规则卡片、场景快照和执行日志组织成一套可操作的界面，'
                '让用户能完成“载入场景→调节环境→运行演练→查看冲突与日志→编辑规则→重启恢复”的完整流程。'
                '界面采用深色控制台风格，用青色主色、橙/蓝/黄/紫区分设备类型，用环形仪表和状态比例条降低读数成本。')
    body(prompts[1], '已完成 4 个页签（总览/规则/场景/日志）、规则编辑器、4 张设备卡片、3 组场景卡片、日志冲突与动作序列、'
                '空状态、Toast 和保存状态提示。用户操作路径为：场景页载入“夏夜闷热”→总览运行演练→主灯 70%、空调 24°C、'
                '冲突提示出现→日志页查看 4 个动作与冲突原因→规则页看到 P7 冲突标记→新建/编辑规则。'
                '运行证据为 DevEco Previewer 真实截图与 108 帧录屏；尚未完成的是平板/2in1 的断点适配和 UI 自动化测试，'
                '当前按 360vp 手机宽度设计。')
    body(prompts[2], '应用由表现层、业务层、数据层和基础设施四部分组成。表现层是本人负责的 ArkUI 页面与组件；'
                '业务层是 RuleEngine/ConflictResolver/RuleValidator/DeviceState；数据层是 StateCodec/PreferencesStore；'
                '基础设施层是 EntryAbility、DevEco Previewer 与 Hypium/Node 测试。一次“运行演练”的数据流是：'
                '总览按钮把 rules/devices/env 传给 runRules，引擎返回新 devices、RunLog 和 changed；页面替换 devices、'
                '把 RunLog 插入 logs[0]，再由 StateCodec/PreferencesStore 保存。图中绿色为陈浩浩负责，蓝色为本人负责。')
    add_figure_before(find_caption(doc, '图2.1'), os.path.join(ASSETS, 'architecture_simple.png'), 13.0)
    body(prompts[3], '模块表说明界面如何与业务/数据层协同：总览负责环境与设备，规则页负责规则与编辑器，场景页负责快照，'
                '日志页负责执行证据；业务层提供 runRules/validateRule，数据层提供 StateCodec/PreferencesStore。'
                '开发中的一次衔接是“载入场景”：场景页读取 Scenario.env/devices，调用 clone 后替换页面状态，再 persist；'
                '运行演练时只调用 runRules，不在页面里复制条件判断。这样界面与引擎的边界清晰，出现问题时可以判断是数据、'
                '引擎还是渲染层的问题。')
    body(prompts[4], '本人负责表现层与交互：Index.ets 的四个页签、规则编辑器、设备卡片、场景/日志可视化、深色视觉系统、'
                '真实预览截图与演示录屏，以及 3 条界面数据契约测试。关键设计决定有三个：第一，所有状态修改采用“克隆—修改—替换”，'
                '避免直接改嵌套字段不刷新；第二，ForEach 使用包含设备状态的复合 key，解决“日志更新但卡片不动”；'
                '第三，编辑器只展示设备合法属性（主灯开关/亮度、空调开关/温度、窗帘开合度、加湿器开关/档位），从源头减少非法组合。'
                '对应源码位置为 entry/src/main/ets/pages/Index.ets。')
    body(prompts[5], '本人负责的核心业务是“用户操作→页面状态→业务结果”的交互链。用户从场景页载入“夏夜闷热”，页面克隆场景的 env 和 devices；'
                '回到总览点击运行，页面调用 runRules，拿到新设备数组后替换 @State devices，并插入 logs[0]；'
                '设备卡片按复合 key 重建，显示亮度 70%、24°C；日志页展示冲突 winner/loser 与 1–4 动作；'
                '规则页用 lastLog 判断并显示“冲突”标记。重要状态变化包括 activeTab 切换、activeScenarioId 切换、'
                'lastLog/hasLastLog 更新；边界情况包括空规则、无命中、场景快照共享引用、编辑器非法输入。')
    add_figure_before(find_caption(doc, '图3.1'), os.path.join(ASSETS, 'flow_simple.png'), 13.0)
    body(prompts[6], '界面只通过四个接口访问业务/数据层：runRules 在运行演练/实时联动时调用，返回 devices/log/changed；'
                'validateRule 在编辑器保存时调用，返回错误数组；StateCodec.encode/decode 在持久化与启动恢复时使用；'
                'PreferencesStore.save/load 负责实际读写。输入不符合预期时：validateRule 的错误逐条显示在编辑器底部；'
                '损坏 JSON 由 decode 返回 null，页面回退种子数据并显示“已创建默认数据”；保存失败显示“保存失败”，不阻塞交互。')
    body(prompts[7], '核心代码选取设备卡片、复合 key 和场景卡片。设备卡片解决“如何在一张小卡片里同时表达设备类型、开关、状态和在线感”；'
                '复合 key 解决“设备属性变化后 ForEach 不重建”的真实问题；场景卡片解决“环境数值+设备快照+当前标记+载入/覆盖”'
                '在一张卡片内的信息组织。以下代码来自 pages/Index.ets。')
    index_src = read(os.path.join(ROOT, 'entry', 'src', 'main', 'ets', 'pages', 'Index.ets'))
    add_code_after(prompts[7], extract(index_src, 'function deviceCardKey', '@Entry') + '\n\n' +
                   extract(index_src, '  @Builder\n  DeviceCard', '  @Builder\n  RulesPage'))
    body(prompts[8], '技术选择上，ArkUI 的 @State + @Builder 适合页面级状态和可读的区块拆分；ForEach 的 key 决定复用，'
                '所以设备卡片用状态复合 key，规则卡片用 enabled/priority/summary 复合 key。深色主题用 linearGradient、'
                'Progress Ring、Toggle、Slider、Select 等组件组合，既减少自定义绘制，又保证交互一致。'
                '局限是 V1 的观察是浅层的，直接改数组元素不一定刷新；@Builder 参数是值传递，key 不变时不会重建。'
                'Previewer 的系统状态栏是白色宿主行为，截图时裁掉；预览器也不是真机，不能替代真机性能测试。')
    body(prompts[9], '本人负责的测试以“界面依赖的数据契约”为主：T02 验证双条件规则在盛夏午后命中并关闭窗帘；'
                'T04 验证光照 80/79 的边界；T10 验证载入场景后修改设备副本不会污染原场景；T11 验证新增场景编码/解码后数量、'
                '环境与名称保持；T12 验证主灯关/空调 24°C/窗帘 100%/加湿器 2 档的状态文案。测试数据直接构造 EnvState/Scenario/DeviceState，'
                '不依赖渲染，但在页面上用真实点击与截图核对相同语义。')
    body(prompts[10], '实际执行结果：Hypium 12/12 通过，其中 T02/T04/T10/T11/T12 由本人负责或参与；'
                'T10 的断言 scenario.devices[0].brightness=60、loaded[0].brightness=99 均通过；T12 的四个状态文案均正确。'
                '手工验收在 DevEco Previewer 中完成：滑杆可拖动、运行有 Toast、设备卡片刷新、冲突标记出现、日志动作顺序 1–4、'
                '编辑器可打开、场景“当前”标记随载入切换。截图与录屏见 docs/screenshots 与 docs/media。')
    body(prompts[11], '开发中最有代表性的问题是“运行演练后日志已更新、设备卡片仍显示已关闭”。最初怀疑引擎没有返回新设备，'
                '但日志中的 actions 已显示主灯 70%、空调 24°C，说明数据正确。继续对比渲染路径，发现 ForEach 只用 device.id 作 key，'
                '设备对象属性变化后 key 不变，@Builder 拿到旧值。修复为 id+power+brightness+targetTemp+openPercent+level 的复合 key；'
                '规则卡片同样加入 enabled/priority/summary。修复后设备卡片立即刷新，场景切换与规则启停也同步更新。'
                '这次问题让我理解：key 不是“唯一标识”就够了，还要覆盖会影响渲染的字段。')
    body(prompts[12], '完整用户流程为：场景页载入“夏夜闷热”→总览运行演练→主灯 70%、空调 24°C、冲突提示出现→日志页查看冲突原因与 4 个动作→'
                '规则页看到 P7 的“冲突”标记→打开编辑器新建规则。页面响应包括 Toast、保存状态、设备卡片刷新、冲突红色标记、'
                '日志动作序号与前后值；最终完成一次从环境输入到设备联动、再到执行证据的完整任务。')
    add_figure_before(find_caption(doc, '图6.1'), os.path.join(ASSETS, 'app_triptych.png'), 14.0)
    body(prompts[13], '选取“夏夜闷热”场景的数据：载入后 env 为 31/76/60，4 台设备恢复场景快照；运行后 devices 变为主灯 70%、空调 24°C；'
                '页面在 applyScenario 和 runSimulation 后调用 persist，把 PersistedState 写入 Preferences。'
                '关闭并重开预览器后，顶部显示“已恢复上次进度”，环境、设备、日志均恢复；若 Preferences 不可用，'
                '页面显示“本地存储不可用”并退回内存模式，不崩溃。')
    add_figure_before(find_caption(doc, '图6.2'), os.path.join(ASSETS, 'app_recovery_pair.png'), 11.5)
    body(prompts[14], '这次作业让我从“把页面画出来”走到“让页面和数据一起正确工作”。最深的体会是：界面不是业务的皮肤，'
                '而是业务状态的投影；状态怎么组织、key 怎么设计、异步加载怎么处理，都会直接影响用户看到的正确性。'
                '我负责的部分没有复杂算法，但每一个交互都要和引擎、持久化对齐：场景载入必须 clone、运行后必须替换数组、'
                '编辑器必须校验后再保存、日志必须把冲突讲清楚。把这些细节做扎实，作品才像一个完整的 App。')
    body(prompts[14], '对 ArkUI 状态管理的认识是：@State 适合页面级、可枚举状态，改状态即刷新；但 V1 观察是浅层的，'
                             '直接改数组元素或对象属性不一定触发刷新，必须替换引用；@Builder 参数是值传递，ForEach key 不变时不会重建。'
                             '查资料时我优先看本机 ArkUI 组件 d.ts 和官方文档，再用 Previewer 实际点击与日志验证，不只看博客。'
                             '未来想继续学习 @ObservedV2/@Trace、响应式断点布局、LazyForEach 与 UI 自动化测试；'
                             '资料路径是 ArkUI 状态管理文档、DevEco ArkUI Inspector、Profiler 与 Hypium 文档。')
    out = os.path.join(OUT_DIR, '鸿蒙高级应用开发工程师认证-20230313119-肖志成-期末大作业报告.docx')
    doc.save(out)
    return out


if __name__ == '__main__':
    os.makedirs(OLD_DIR, exist_ok=True)
    for name in ['鸿蒙高级应用开发工程师认证-20230313101-陈浩浩-期末大作业报告.docx',
                 '鸿蒙高级应用开发工程师认证-20230313119-肖志成-期末大作业报告.docx']:
        old = os.path.join(OUT_DIR, name)
        if os.path.exists(old):
            os.replace(old, os.path.join(OLD_DIR, name))
    print(report_a())
    print(report_b())
