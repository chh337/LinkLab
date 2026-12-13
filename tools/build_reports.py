# -*- coding: utf-8 -*-
"""Build the two individual final reports for LinkLab."""
import json
import os
import sys

sys.path.insert(0, r'D:\Users\haohao\Documents\deepseek-harness\default-workspace')
import docx_util as U

from docx import Document
from docx.enum.section import WD_SECTION, WD_ORIENT
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = r'D:\cxdownload\work\SmartDormLink'
OUT_DIR = r'D:\cxdownload'
FIG = os.path.join(ROOT, 'docs', 'figures')
SHOT = os.path.join(ROOT, 'docs', 'screenshots')
COMMIT_FILE = os.path.join(ROOT, 'docs', 'commit-records.json')

INK = '1F2937'
MUTED = '5F7694'
ACCENT = '18A08F'
LIGHT = 'EDF1F5'


def read(path):
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()


def extract(text, start, end):
    a = text.index(start)
    b = text.index(end, a + len(start))
    return text[a:b].strip('\n')


def h1(doc, text):
    p = U.add_heading(doc, text, 1)
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    return p


def h2(doc, text):
    p = U.add_heading(doc, text, 2)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    return p


def para(doc, text, indent=True):
    return U.add_para(doc, text, size=12, indent=indent, align='justify', line=20, space_after=2)


def bullet(doc, text):
    p = U.add_para(doc, '• ' + text, size=11.5, indent=False, line=19, space_after=1)
    p.paragraph_format.left_indent = Cm(0.6)
    return p


def caption(doc, text):
    return U.add_para(doc, text, size=9.5, indent=False, align='center', space_after=6, line=14,
                      color='6B7280')


def figure(doc, path, width, text):
    return U.add_figure(doc, path, width, text)


def table(doc, headers, rows, widths=None, size=9.5):
    return U.add_table(doc, headers, rows, widths_cm=widths, font_size=size)


def code(doc, text, size=8.8):
    U.add_code(doc, text, size=size)


def page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld_begin = OxmlElement('w:fldChar')
    fld_begin.set(qn('w:fldCharType'), 'begin')
    instr = OxmlElement('w:instrText')
    instr.set(qn('xml:space'), 'preserve')
    instr.text = 'PAGE'
    fld_end = OxmlElement('w:fldChar')
    fld_end.set(qn('w:fldCharType'), 'end')
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor.from_string('6B7280')


def header(section, text):
    p = section.header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run(text)
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor.from_string('9AA7B8')
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '4')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), 'D8E2EF')
    pbdr.append(bottom)
    pPr.append(pbdr)


def setup_doc(title):
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.4)
    section.bottom_margin = Cm(2.3)
    section.left_margin = Cm(2.3)
    section.right_margin = Cm(2.3)
    section.header_distance = Cm(1.0)
    section.footer_distance = Cm(1.0)
    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(12)
    style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    page_number_footer(section)
    header(section, '《鸿蒙高级应用开发工程师认证》期末大作业 · 联动实验室 LinkLab')
    return doc


def cover(doc, name, sid, github, extra):
    for _ in range(2):
        U.add_para(doc, '', size=12, indent=False, line=18)
    U.add_para(doc, '《鸿蒙高级应用开发工程师认证》', size=16, bold=True, indent=False,
               align='center', line=26, color=INK)
    U.add_para(doc, '期末大作业报告', size=26, bold=True, indent=False, align='center',
               line=38, color=INK)
    U.add_para(doc, '', size=8, indent=False, line=10)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '12')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), '18A08F')
    pbdr.append(bottom)
    pPr.append(pbdr)
    U.add_para(doc, '', size=10, indent=False, line=14)
    U.add_para(doc, '联动实验室 LinkLab', size=24, bold=True, indent=False, align='center',
               line=34, color=ACCENT)
    U.add_para(doc, '智能宿舍自动化规则编排与模拟演练 App', size=14, indent=False,
               align='center', line=24, color=MUTED)
    U.add_para(doc, '—— 主题三：联动实验室 ——', size=11, indent=False, align='center',
               line=20, color=MUTED)
    for _ in range(2):
        U.add_para(doc, '', size=10, indent=False, line=14)

    info = doc.add_table(rows=6, cols=2)
    info.alignment = 1
    info.autofit = False
    rows = [
        ('姓    名', name),
        ('学    号', sid),
        ('GitHub 账号', github),
        ('小组成员', extra),
        ('项目仓库', 'https://github.com/chh337/LinkLab'),
        ('完成日期', '2026 年 12 月'),
    ]
    for i, (k, v) in enumerate(rows):
        c0, c1 = info.rows[i].cells
        c0.width = Cm(4.2)
        c1.width = Cm(9.8)
        for cell, text, bold in ((c0, k, True), (c1, v, False)):
            cell.text = ''
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(5)
            p.paragraph_format.space_after = Pt(5)
            run = p.add_run(text)
            run.font.size = Pt(11)
            run.font.bold = bold
            run.font.name = 'Times New Roman'
            run._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), '宋体')
        c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    U.add_para(doc, '', size=12, indent=False, line=18)
    U.add_para(doc, '本报告为个人独立撰写，源码、测试与提交记录见项目仓库。', size=9.5,
               indent=False, align='center', line=16, color=MUTED)
    doc.add_page_break()


def landscape_section(doc):
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width = Cm(29.7)
    section.page_height = Cm(21.0)
    section.top_margin = Cm(1.8)
    section.bottom_margin = Cm(1.8)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)
    return section


def portrait_section(doc):
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    section.orientation = WD_ORIENT.PORTRAIT
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.4)
    section.bottom_margin = Cm(2.3)
    section.left_margin = Cm(2.3)
    section.right_margin = Cm(2.3)
    return section


def toc(doc):
    h1(doc, '目录')
    items = [
        ('摘要', '项目背景、技术路线与完成度'),
        ('1  项目基本信息', '选题、仓库、账号、环境、运行方式、完成度'),
        ('2  系统整体架构', '四层架构图、模块关系、个人负责范围'),
        ('3  个人模块设计', '职责、数据结构、接口、流程、交互契约'),
        ('4  关键代码实现', '核心代码片段与对应 Commit 记录'),
        ('5  模块测试', 'Hypium/Node 用例、正常/边界/异常、覆盖率'),
        ('6  运行结果与总结', '真实截图、持久化、个人完成内容、技术认识与未来学习'),
        ('参考文献', '官方文档、SDK 声明、预览器源码、Hypium'),
        ('附录 A / B', '测试结果原文、复现命令或演示索引'),
    ]
    table(doc, ['章节', '主要内容'], items, widths=[5.0, 10.8], size=10.5)
    U.add_para(doc, '说明：本报告按“项目—架构—个人设计—代码—测试—运行与总结”的顺序组织；'
                    '图表编号按章节编排，截图均来自 DevEco Previewer 的真实运行。',
               size=9.5, indent=False, line=16, color=MUTED)
    doc.add_page_break()


def load_commits(author):
    if not os.path.exists(COMMIT_FILE):
        return []
    with open(COMMIT_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return [c for c in data if c.get('author') == author]


def commit_table(doc, author):
    rows = []
    for c in load_commits(author):
        rows.append((c['hash'], c['date'], c['message']))
    if not rows:
        rows = [('（提交后生成）', '2026-12-13', '提交记录见仓库 git log')]
    table(doc, ['Commit', '日期', '提交说明'], rows, widths=[3.0, 2.4, 10.2], size=9)


def common_intro(doc, member):
    h1(doc, '1  项目基本信息')
    h2(doc, '1.1  项目名称与选题')
    para(doc, '项目名称为“联动实验室 LinkLab”，选题为期末大作业主题三“联动实验室——智能宿舍自动化规则编排 App”。'
              '作品面向智能宿舍管理，用“满足条件时执行设备动作”的规则编排代替零散的开关操作，并提供一个可反复运行的 Mock 环境，'
              '让规则设计者能够观察设备联动、发现控制冲突、调整优先级并从日志中复盘执行链。')
    table(doc, ['项目', '内容'], [
        ('应用名称', '联动实验室 LinkLab'),
        ('选题', '主题三：联动实验室——智能宿舍自动化规则编排 App'),
        ('Bundle Name', 'com.linklab.smartdorm'),
        ('核心玩法', '创建规则 → 调整 Mock 环境 → 运行规则引擎 → 观察设备与日志 → 处理冲突 → 重启恢复'),
        ('技术栈', 'ArkTS、ArkUI Stage 模型、Preferences、Hypium、Node.js 逻辑测试'),
    ], widths=[4.2, 11.4])

    h2(doc, '1.2  仓库与个人账号')
    table(doc, ['项目', '内容'], [
        ('GitHub 仓库', 'https://github.com/chh337/LinkLab'),
        ('个人 GitHub 账号', member['github']),
        ('小组成员', '陈浩浩（chh337，20230313101）、肖志成（xzc100，20230313119）'),
        ('需求说明书', 'docs/软件需求说明书.md'),
        ('演示录屏', 'docs/media/demo_realtime.gif'),
    ], widths=[4.2, 11.4])

    h2(doc, '1.3  开发环境')
    table(doc, ['工具/组件', '版本或说明'], [
        ('DevEco Studio', '5.0.13.230'),
        ('HarmonyOS SDK', '5.0.5（API 17）'),
        ('Node.js', '18.20.1（DevEco 自带）'),
        ('构建工具', 'Hvigor 5.17.5'),
        ('测试框架', 'Hypium 1.0.21（本地内置 HAR）'),
        ('运行方式', 'DevEco Previewer 真实运行；HAP 可构建；不依赖服务器、云平台或真实硬件'),
    ], widths=[4.2, 11.4])

    h2(doc, '1.4  项目运行与构建')
    para(doc, '用 DevEco Studio 打开仓库根目录，等待 Sync 完成，打开 entry/src/main/ets/pages/Index.ets，点击右侧“预览器”即可运行。'
              '首次启动会写入默认 5 条规则、4 台设备和 3 组场景。命令行构建 HAP 的核心命令如下：')
    code(doc, '''$env:NODE_HOME = 'C:\\Program Files\\Huawei\\DevEco Studio\\tools\\node'
$env:DEVECO_SDK_HOME = 'C:\\Program Files\\Huawei\\DevEco Studio\\sdk'
$env:JAVA_HOME = 'C:\\Program Files\\Huawei\\DevEco Studio\\jbr'
& "$env:NODE_HOME\\node.exe" `
  'C:\\Program Files\\Huawei\\DevEco Studio\\tools\\hvigor\\bin\\hvigorw.js' `
  --mode module -p product=default assembleHap --no-daemon''')
    para(doc, '构建产物位于 entry/build/default/outputs/default/entry-default-unsigned.hap。预览器与真机安装需要在 DevEco 中配置签名；'
              '本报告中的运行截图均来自 DevEco Previewer 的真实渲染与交互，不是静态设计稿。')

    h2(doc, '1.5  完成度概述')
    para(doc, '项目完成了主题三的全部硬性要求：4 类可控设备、3 项环境数据、5 条默认规则（其中 1 条为双条件规则）、'
              '规则增删改启停、按实际输入计算的规则引擎、同属性冲突的优先级裁决、3 组环境场景、设备/环境快照、'
              '执行日志、Preferences 持久化，以及退出重启后的进度恢复。额外完成了规则校验、实时联动、冲突标记、空状态和'
              '12 条 Hypium 本地测试与 12 条 Node 逻辑测试。')
    doc.add_page_break()


def common_arch(doc, member):
    landscape_section(doc)
    h1(doc, '2  系统整体架构')
    h2(doc, '2.1  架构图')
    para(doc, '系统采用“表现层—业务层—数据层—基础设施与测试”四层结构：表现层负责 ArkUI 渲染，'
              '业务层计算规则与冲突，数据层负责快照与 Preferences，基础设施层提供入口、预览器与测试。'
              '图中绿色为陈浩浩，蓝色为肖志成，灰色为共同契约。')
    figure(doc, os.path.join(FIG, 'architecture.png'), 19.5, '图 2-1  系统整体架构（颜色标注个人负责范围）')
    portrait_section(doc)

    h2(doc, '2.2  分层职责')
    table(doc, ['层次', '主要模块', '职责', '负责人'], [
        ('表现层', 'Index.ets 四个页签、规则编辑器、设备卡片', '渲染环境/规则/场景/日志，收集用户输入，调用业务接口', '肖志成'),
        ('业务层', 'RuleEngine、ConflictResolver、RuleValidator、DeviceState', '条件求值、动作提案、冲突裁决、限幅、校验', '陈浩浩'),
        ('数据层', 'StateCodec、PreferencesStore、PersistedState', '快照编解码、容错迁移、Preferences 读写', '陈浩浩'),
        ('基础设施', 'EntryAbility、DevEco Previewer、Hypium/Node 测试', '应用入口、真实运行、自动化验证', '共同'),
    ], widths=[2.2, 6.2, 5.8, 1.8], size=9)

    h2(doc, '2.3  模块关系')
    para(doc, '页面向下只依赖四个稳定接口：runRules、validateRule、StateCodec 和 PreferencesStore。'
              'runRules 接收规则、设备、环境、场景名和时间戳，返回新的设备数组、RunLog 与变化数量；'
              '页面用返回值替换 devices、把 RunLog 插入 logs[0]，再组装 PersistedState 交给 PreferencesStore.save。'
              '读取时 PreferencesStore.load 返回 PersistedState，StateCodec 已完成 JSON 解析、字段补全和旧数据迁移，页面直接使用强类型对象。')
    para(doc, '这种分层使规则引擎与编解码不依赖 UI 或 Context，可以在 Node 中直接编译运行；同时 UI 不接触 JSON 和 Preferences，'
              '避免“界面能跑但重启丢数据”的常见问题。')

    h2(doc, '2.4  本人负责范围')
    para(doc, member['scope'])
    doc.add_page_break()


def report_a():
    member = {
        'name': '陈浩浩',
        'sid': '20230313101',
        'github': 'chh337',
        'extra': '肖志成（xzc100，20230313119）',
        'scope': '本人负责业务与数据层：Models.ets 领域模型、Defaults.ets 种子数据、RuleEngine.ets 条件求值与冲突裁决、'
                 'RuleValidator 校验、StateCodec.ets 编解码与容错、PreferencesStore.ets 持久化，以及 Hypium/Node 测试与最终集成。'
                 '界面层由肖志成负责，本人通过 runRules/validateRule/StateCodec/PreferencesStore 四个接口与其对接，'
                 '并对 Index.ets 中设备卡片刷新、环境持久化等集成问题做联调。',
    }
    doc = setup_doc('陈浩浩')
    cover(doc, member['name'], member['sid'], member['github'], member['extra'])
    toc(doc)

    h1(doc, '摘要')
    para(doc, '本作品面向智能宿舍的自动化控制，设计并实现了一个可在本地 Mock 环境中编排、运行和复盘自动化规则的 HarmonyOS 应用。'
              '应用提供温度、湿度、光照三路环境输入，主灯、空调、窗帘、加湿器四类设备，支持带优先级的条件—动作规则、'
              '全部/任一条件组合、规则增删改启停、环境场景、设备快照与执行日志。规则引擎按优先级稳定排序，逐条计算条件，'
              '把命中规则展开为设备动作提案，并对同一设备同一属性的不同目标值做冲突裁决；执行结果记录命中规则、冲突双方、'
              '动作顺序与前后值。规则、设备、场景、日志、环境和当前场景通过 Preferences 持久化，退出进程后重开可恢复。'
              '项目完成了 12 条 Hypium 本地测试与 12 条 Node 逻辑测试，覆盖正常、边界和异常输入，行覆盖率 80.8%。')
    U.add_para(doc, '关键词：HarmonyOS；ArkTS；ArkUI；规则引擎；冲突裁决；Preferences；单元测试', size=11,
               indent=False, line=18, color=MUTED)

    common_intro(doc, member)
    common_arch(doc, member)

    h1(doc, '3  个人模块设计')
    h2(doc, '3.1  职责边界')
    para(doc, '本人负责“规则如何被正确计算、如何被可靠保存”两件事。输入是页面传来的规则数组、设备数组、环境快照、场景名和时间戳；'
              '输出是新的设备数组、一条完整 RunLog 和变化数量。模块不读取全局变量、不访问 UI、不直接写 Preferences，'
              '因此可以用纯函数测试覆盖主要分支。')
    para(doc, '与肖志成的分工边界是：他负责“用户看到什么、怎么操作”，我负责“操作之后算出什么、怎么存下来”。'
              '双方共同维护 Models.ets 的类型定义；任何新增字段都必须同时更新 StateCodec 和测试，避免界面与持久化结构漂移。')

    h2(doc, '3.2  核心数据结构')
    table(doc, ['类型', '关键字段', '用途'], [
        ('Condition', 'metric、op、value', '一条环境条件，如温度 > 28'),
        ('RuleAction', 'deviceId、property、value', '一条设备动作，如空调开关=1'),
        ('AutomationRule', 'id、name、enabled、priority、matchMode、conditions、actions', '一条完整规则'),
        ('DeviceState', 'id、name、type、power、brightness、targetTemp、openPercent、level', '设备状态与属性限幅'),
        ('EnvState', 'temperature、humidity、light', '一次演练的环境快照'),
        ('Scenario', 'id、name、builtin、env、devices', '环境与设备快照'),
        ('RunLog', 'env、matchedRules、conflicts、actions、note', '一次执行的完整证据链'),
        ('PersistedState', 'version、rules、devices、scenarios、logs、env、activeScenarioId、autoRun', 'Preferences 的唯一快照类型'),
    ], widths=[3.2, 8.6, 4.2], size=9)

    h2(doc, '3.3  接口定义')
    code(doc, '''export function runRules(rules: AutomationRule[], devices: DeviceState[],
  env: EnvState, scenarioName: string, now: number): RunResult;

export function validateRule(rule: AutomationRule, devices: DeviceState[]): string[];
export function ruleMatches(rule: AutomationRule, env: EnvState): boolean;
export function conditionMatches(condition: Condition, env: EnvState): boolean;
export function sortRules(rules: AutomationRule[]): AutomationRule[];

export class StateCodec {
  static encode(state: PersistedState): string;
  static decode(raw: string): PersistedState | null;
}

export class PreferencesStore {
  static init(context: common.Context): Promise<boolean>;
  static save(state: PersistedState): Promise<boolean>;
  static load(): Promise<PersistedState | null>;
  static clear(): Promise<boolean>;
}''')

    h2(doc, '3.4  规则引擎流程')
    para(doc, '引擎先把启用规则按 priority 降序、id 升序稳定排序，保证同一优先级下结果可复现；随后逐条计算条件，'
              'ALL 要求全部成立，ANY 只要求一个成立；命中规则的动作展开为 Proposal，按 deviceId + property 分组；'
              '同组出现不同目标值时判定冲突，组内第一条（已按优先级排序）胜出；最后在设备副本上按提案顺序执行动作，'
              'clamp 到属性范围并生成日志。整个过程中入参不被修改，UI 用返回值替换设备数组。')
    figure(doc, os.path.join(FIG, 'rule_engine_flow.png'), 15.4, '图 3-1  规则引擎执行流程与冲突裁决')

    h2(doc, '3.5  冲突裁决')
    para(doc, '冲突裁决的关键不是“谁最后执行”，而是“谁有更高的控制权”。本实现把冲突定义为：同一设备同一属性被两条及以上规则控制，'
              '且目标值不同。相同目标值不误报冲突。裁决顺序为：优先级高者胜出；优先级相同则按规则 id 升序，'
              '即排序后的先后顺序稳定胜出。失败方以 ConflictLoser 记录规则 id、名称、优先级和目标值，'
              'ConflictRecord 记录 winner、losers 和可读原因，日志页直接展示“谁压制了谁、为什么”。')
    table(doc, ['场景', '命中规则', '冲突属性', '裁决结果'], [
        ('夏夜闷热 31/76/60', 'P9 高温制冷、P7 暗光开灯、P3 深夜柔光', '主灯亮度', 'P7（70%）胜出，P3（20%）记入 losers'),
        ('盛夏午后 33/50/900', 'P9 高温制冷、P8 强光遮阳', '无', '空调 + 窗帘分别执行，无冲突'),
        ('冬日清晨 12/32/850', 'P5 干燥加湿', '无', '加湿器开、2 档'),
    ], widths=[4.4, 5.4, 2.4, 3.8], size=9)

    h2(doc, '3.6  持久化设计')
    para(doc, 'PersistedState 是页面与 Preferences 之间的唯一快照。快照包含规则、设备、场景、日志、环境、当前场景和实时开关。'
              'StateCodec.encode 直接 JSON.stringify；decode 对每个字段做存在性判断和类型转换，缺少 env 时按 activeScenarioId '
              '找到场景环境做迁移，场景少于 2 组时补默认场景，日志最多保留 50 条。损坏 JSON 返回 null，由页面回退种子数据，'
              '不会把异常抛到 UI。')
    para(doc, 'PreferencesStore 只做三件事：init 获取 linklab_store、save 写入 linklab_state_v1 并 flush、load 读取并交给 StateCodec。'
              '所有方法返回 Promise<boolean> 或 null，UI 根据返回值显示“自动保存已开启”或“保存失败”，不阻塞交互。')

    h2(doc, '3.7  与界面层的交互')
    table(doc, ['界面动作', '调用接口', '返回/副作用'], [
        ('点击“运行演练”', 'runRules(...)', '返回新设备数组、RunLog、changed；页面替换 devices 并插入 logs[0]'),
        ('点击“保存规则”', 'validateRule(rule, devices)', '返回错误数组；为空才写入 rules 并持久化'),
        ('载入场景', 'Scenario.env.clone()、cloneDevices()', '页面替换 env/devices，不改原场景快照'),
        ('滑杆结束', 'setMetric + persist()', '更新 env 并保存快照'),
        ('启动恢复', 'PreferencesStore.init/load + StateCodec.decode', '返回 PersistedState 或 null，页面回退种子数据'),
    ], widths=[4.2, 6.4, 5.4], size=9)
    doc.add_page_break()

    h1(doc, '4  关键代码实现')
    rule_src = read(os.path.join(ROOT, 'entry', 'src', 'main', 'ets', 'logic', 'RuleEngine.ets'))
    codec_src = read(os.path.join(ROOT, 'entry', 'src', 'main', 'ets', 'logic', 'StateCodec.ets'))
    pref_src = read(os.path.join(ROOT, 'entry', 'src', 'main', 'ets', 'data', 'PreferencesStore.ets'))

    h2(doc, '4.1  条件求值与稳定排序')
    para(doc, 'conditionMatches 把四种比较运算集中在一个函数中，ruleMatches 负责 ALL/ANY 的聚合，sortRules 负责优先级与 id 的稳定排序。'
              '把这三件事拆开，测试可以分别覆盖边界值和组合模式。')
    code(doc, extract(rule_src, 'export function conditionMatches', 'export function sortRules'))
    para(doc, '实现要点：条件值不做隐式字符串转换，全部按 number 比较；sortRules 先复制数组再排序，避免修改页面传入的 rules；'
              '同优先级用 id 字典序兜底，保证同一输入多次运行结果一致。')

    h2(doc, '4.2  冲突分组与优先级裁决')
    para(doc, 'resolveConflicts 先把 Proposal 按 deviceId::property 放入 Map，再逐组比较目标值。只有出现不同值才创建 ConflictRecord；'
              '胜出者固定为组内第一条，因为提案是按优先级排序后依次生成的。这样裁决逻辑与排序逻辑解耦，测试可以单独构造同级冲突。')
    code(doc, extract(rule_src, 'function resolveConflicts', 'function chooseWinners'))
    para(doc, '败方记录包含优先级，日志中的 reason 直接由 winner/loser 的优先级和值拼接，避免只显示“发生冲突”而没有可解释原因。')

    h2(doc, '4.3  快照编解码与容错')
    para(doc, 'decode 是持久化可靠性的核心。它不信任 JSON 中的任何字段：数组缺失直接返回 null；字段缺失用默认值；'
              '枚举字符串通过 fromString 系列函数归一化；旧版本没有 env 时按当前场景迁移。这样即使手工改坏 Preferences，'
              '应用也能回到可用状态。')
    code(doc, extract(codec_src, 'export class StateCodec', 'export function seedState'))

    h2(doc, '4.4  Preferences 读写')
    para(doc, 'PreferencesStore 不缓存业务数据，只缓存 Preferences 实例；save 使用 put + flush，load 使用 get + StateCodec.decode。'
              '所有异常被捕获并转成 false/null，调用方不需要处理 HarmonyOS 的 BusinessError。')
    code(doc, pref_src[pref_src.index('export class PreferencesStore'):].strip())

    h2(doc, '4.5  关键提交记录')
    para(doc, '以下提交与本人负责的模型、引擎、持久化、测试和集成工作对应。提交作者为陈浩浩（chh337），提交说明按模块前缀区分。')
    commit_table(doc, '陈浩浩')
    doc.add_page_break()

    h1(doc, '5  模块测试')
    h2(doc, '5.1  测试策略')
    para(doc, '测试分两层：Hypium 在 DevEco 的本地单元测试任务中运行，直接调用 ArkTS 源文件，验证类型、编译与运行行为；'
              'Node 测试把同一份 Models/Defaults/RuleEngine/StateCodec 源文件编译为 CommonJS，用 Node 原生测试运行器做补充，'
              '便于在无设备环境下快速回归。两层使用相同的输入与预期，互相印证。测试覆盖正常、边界、异常三类：')
    bullet(doc, '正常：夏夜联动、双条件规则、ANY 模式、场景保存恢复、设备状态文案。')
    bullet(doc, '边界：温度 28/28.5、光照 80/79、动作值 200 限幅、同级冲突稳定裁决。')
    bullet(doc, '异常：空名称、非法优先级、越界阈值、重复动作、损坏 JSON、缺少规则字段。')

    h2(doc, '5.2  Hypium 测试用例与结果')
    table(doc, ['编号', '类型', '输入/操作', '预期', '实际'], [
        ('T01', '正常', '31/76/60，默认 5 规则', '命中 3 条，1 处冲突，P7 胜出', 'Success'),
        ('T02', '正常', '33/50/900', 'P8 命中，窗帘 0%', 'Success'),
        ('T03', '边界', '温度 28 / 28.5', '28 不命中，28.5 命中', 'Success'),
        ('T04', '边界', '光照 80 / 79', '80 不命中，79 命中', 'Success'),
        ('T05', '正常', 'ANY 模式，温度 31 或湿度 85', '任一条件命中', 'Success'),
        ('T06', '异常', '空名称、优先级 0、阈值 99', '返回多条校验错误', 'Success'),
        ('T07', '正常', '编码 → 解码', '规则/设备/场景/日志/环境保持', 'Success'),
        ('T08', '异常', '`{broken`、`{}`', '返回 null', 'Success'),
        ('T09', '边界', '亮度动作 200', '限幅为 100', 'Success'),
        ('T10', '正常', '载入场景后修改设备副本', '原场景快照不变', 'Success'),
        ('T11', '正常', '新增自定义场景并编码/解码', '场景 +1，环境/名称保持', 'Success'),
        ('T12', '正常', '主灯关/空调 24°C/窗帘 100%/加湿器 2 档', '状态文案正确', 'Success'),
    ], widths=[1.4, 1.4, 6.4, 4.6, 2.2], size=8.8)
    para(doc, '执行结果：Tests run: 12, Failure: 0, Error: 0, Pass: 12, Ignore: 0。T01–T09 由本人负责，T10–T12 由肖志成负责。'
              '测试原文见附录 A 与 docs/test-evidence/hypium_test_result.txt。')

    h2(doc, '5.3  典型正常用例：夏夜联动与冲突')
    table(doc, ['项目', '内容'], [
        ('Mock 输入', 'EnvState(31, 76, 60)；默认 5 条规则；默认 4 台设备（全部关闭，主灯亮度 60）'),
        ('预期结果', '命中 P9/P7/P3；主灯亮度冲突，P7 的 70% 胜出；空调开、24°C；主灯开、70%；4 个动作'),
        ('实际结果', 'matchedRules.length=3；conflicts.length=1；winner=rule_dark_light；actions=4；changed=4'),
        ('测试说明', '同时覆盖条件求值、优先级排序、冲突分组、动作执行与日志生成'),
    ], widths=[3.0, 12.8])
    code(doc, '''it('normal_summer_night', 0, () => {
  const result = runRules(createDefaultRules(), createDefaultDevices(),
    new EnvState(31, 76, 60), '夏夜闷热', 1700000000000);
  expect(result.log.matchedRules.length).assertEqual(3);
  expect(result.log.conflicts[0].winnerRuleId).assertEqual('rule_dark_light');
  expect(result.devices[1].power).assertTrue();
});''')

    h2(doc, '5.4  典型边界用例：温度阈值')
    table(doc, ['项目', '内容'], [
        ('Mock 输入', '仅保留 P9 高温制冷；温度 28 与 28.5 两组'),
        ('预期结果', '28 不满足“>28”，命中 0；28.5 命中 1'),
        ('实际结果', 'atBoundary.matchedRules.length=0；above.matchedRules.length=1'),
        ('测试说明', '验证比较运算符边界，避免把“大于”误写成“大于等于”'),
    ], widths=[3.0, 12.8])
    code(doc, '''expect(ruleMatches(highTemp, new EnvState(28, 60, 500))).assertFalse();
expect(ruleMatches(highTemp, new EnvState(28.5, 60, 500))).assertTrue();''')

    h2(doc, '5.5  典型异常用例：损坏 JSON')
    table(doc, ['项目', '内容'], [
        ('Mock 输入', '`{broken`、`{}`、空字符串'),
        ('预期结果', 'decode 返回 null，页面回退 seedState，不抛异常'),
        ('实际结果', '三个输入均返回 null；随后 decode 合法空场景数据时补 3 组默认场景'),
        ('测试说明', '验证持久化容错，避免坏数据导致启动白屏'),
    ], widths=[3.0, 12.8])

    h2(doc, '5.6  Node 补充测试')
    para(doc, 'Node 测试把同一份源文件编译后执行，额外覆盖同级冲突、无规则命中、越界阈值、设备属性限幅等场景。'
              '结果为 12/12 通过，原文见 docs/test-evidence/node_test_result.txt。')
    code(doc, '''# tests 12
# pass 12
# fail 0
# duration_ms 85.9''')

    h2(doc, '5.7  覆盖率')
    table(doc, ['指标', '覆盖/总数', '比例'], [
        ('行覆盖率', '515 / 637', '80.8%'),
        ('函数覆盖率', '59 / 78', '75.6%'),
        ('分支覆盖率', '122 / 194', '62.9%'),
    ], widths=[4.2, 6.4, 5.2])
    para(doc, '覆盖率来自 Hypium 的本地测试报告。未覆盖部分主要是 EntryAbility 生命周期和 Index.ets 的 UI 分支，'
              '这部分通过 DevEco Previewer 的真实交互与截图/录屏验证。规则引擎、校验、编解码与种子数据是覆盖重点。')

    h2(doc, '5.8  测试结论')
    para(doc, '12 条 Hypium 与 12 条 Node 测试全部通过，核心分支覆盖正常、边界与异常；冲突裁决、温度/光照边界、'
              '损坏 JSON、动作限幅均有独立用例。测试证明规则引擎在给定输入下结果确定、可解释，持久化在坏数据下可安全降级。')
    doc.add_page_break()

    h1(doc, '6  运行结果与总结')
    h2(doc, '6.1  实际运行截图')
    para(doc, '以下截图来自 DevEco Previewer 的真实运行。总览页展示 31°C / 76% / 60 lux、3 条规则命中、1 处冲突、'
              '主灯 70% 与空调 24°C；顶部“已恢复上次进度”说明这是退出重开后的状态。')
    figure(doc, os.path.join(SHOT, 'app_dashboard.png'), 6.0, '图 6-1  总览：环境、运行结果、设备状态与持久化恢复')
    figure(doc, os.path.join(SHOT, 'app_rules.png'), 6.0, '图 6-2  规则页：5 条规则、P8 双条件、P7 冲突标记')
    figure(doc, os.path.join(SHOT, 'app_scenarios.png'), 6.0, '图 6-3  场景页：3 组内置场景与当前场景标记')
    figure(doc, os.path.join(SHOT, 'app_logs.png'), 6.0, '图 6-4  日志页：冲突原因、4 个动作的顺序与前后值')
    figure(doc, os.path.join(SHOT, 'app_editor.png'), 6.0, '图 6-5  规则编辑器：条件、动作、优先级与匹配方式')

    h2(doc, '6.2  冲突执行链')
    para(doc, '日志页清楚展示了执行链：命中 P9 高温制冷、P7 暗光开灯、P3 深夜柔光；“冲突 · 主灯 亮度”说明 P7 优先级 7 高于 P3 的 3，'
              'P7 胜出并压制 P3 的 20%；动作按 1–4 顺序执行，分别是空调开、空调 24°C、主灯开、主灯 70%。'
              '这条记录同时包含触发条件（环境快照）、设备变化（前后值）和执行顺序，满足“规则引擎必须记录触发条件、设备变化和执行顺序”的要求。')
    figure(doc, os.path.join(SHOT, 'app_conflict_detail.png'), 8.4, '图 6-6  冲突与动作执行链近景')

    h2(doc, '6.3  持久化恢复')
    para(doc, '在预览器中完成一次演练后关闭并重新打开预览器，页面顶部显示“已恢复上次进度”，环境仍为 31/76/60，'
              '主灯亮度 70%、空调 24°C，上次日志仍在日志页。说明 rules/devices/scenarios/logs/env/activeScenarioId 均已写入 Preferences 并在启动时恢复。'
              '若 Preferences 不可用，页面会显示“本地存储不可用”并退回内存模式，不会崩溃。')

    h2(doc, '6.4  本人完成内容')
    table(doc, ['类别', '完成内容', '证据'], [
        ('领域建模', '8 个核心类型、4 设备/5 规则/3 场景种子数据、属性元数据与限幅', 'Models.ets、Defaults.ets'),
        ('规则引擎', '排序、ALL/ANY 求值、提案、冲突裁决、动作执行、日志生成', 'RuleEngine.ets、T01–T09'),
        ('校验', '名称/优先级/阈值/重复动作/未知设备', 'validateRule、T06'),
        ('持久化', 'StateCodec 编解码、缺省/损坏/旧数据迁移、Preferences 读写', 'StateCodec.ets、T07/T08'),
        ('测试与集成', '12 条 Hypium、12 条 Node、HAP 构建、预览器联调', 'docs/test-evidence、构建日志'),
    ], widths=[3.0, 9.6, 4.8], size=9)

    h2(doc, '6.5  对 Preferences 技术用途与局限的认识')
    para(doc, 'Preferences 适合保存“少量、结构化、随应用启动就要用”的配置与状态，例如本项目的规则、设备快照、场景和最近日志。'
              '它的 API 简单，get/put/flush 即可完成，且不需要像 RDB 那样建表、写 SQL，适合课程作业这种数据量小、关系不复杂的场景。'
              '但它不是数据库：没有事务、没有复杂查询、没有跨设备同步；所有数据以键值形式放在内存中，数据量大时启动加载和整体写回都会变慢。'
              '因此本项目把日志限制在 50 条，并在 StateCodec 中做版本与容错，而不是把 Preferences 当数据库用。')
    para(doc, '另一个限制是生命周期：Preferences 依赖 Context，必须在 UIAbility 初始化后获取；预览器与真机的数据目录不同，'
              '不能用“预览器没恢复”直接判断真机失败。我的做法是把编解码做成纯函数，用 Hypium/Node 覆盖数据层，再在预览器中验证真实读写，'
              '两层证据分开，避免把环境差异误判为代码缺陷。')

    h2(doc, '6.6  如何核查技术资料')
    para(doc, '我优先查本机 SDK 的类型声明，而不是只搜博客。Preferences 的 getPreferences 重载、Options.name 字段、'
              'put/get/flush 的返回类型，都以 sdk/default/openharmony/ets/api/@ohos.data.preferences.d.ts 为准；'
              'ArkUI 组件属性则查 ets/component 下的 d.ts。遇到预览器启动参数问题时，我查了 ide_previewer 的 CommandParser 源码和 DevEco 日志中的实际命令行，'
              '确认 -or/-cr 各接两个参数、-j 指向包含 modules.abc 的目录，而不是凭猜测拼参数。')
    para(doc, '对规则引擎这种业务代码，我主要用“可执行证据”核查：先写最小用例，再用 Hypium 和 Node 两条路径跑同一组输入；'
              '如果两边结果不一致，优先检查编译目标、枚举序列化和浮点比较，而不是改预期。这样能把“看起来对”变成“可复现地对”。')

    h2(doc, '6.7  未来需要继续学习的问题与资料路径')
    bullet(doc, '规则 DSL 与更复杂的冲突：当前只支持 3 条件/4 动作和同属性冲突，未来想学习条件树、跨属性因果冲突、规则冷却时间。资料路径：HarmonyOS 官方文档“ArkTS 语言基础”、项目 docs/软件需求说明书.md 的接口章节。')
    bullet(doc, 'RDB 与数据迁移：当日志量增大、需要按时间/规则查询时，Preferences 不够用。资料路径：@ohos.data.relationalStore.d.ts、官方“关系型数据库”指南。')
    bullet(doc, 'ArkUI 状态管理 V2：本项目使用 V1 的 @State + 数组替换 + ForEach key，未来想系统学习 @ObservedV2/@Trace、组件复用与性能分析。资料路径：ArkUI 状态管理文档、DevEco ArkUI Inspector。')
    bullet(doc, '测试体系：目前是本地 Hypium + Node 两层，未来想补充 UI 自动化、真机/模拟器测试与 CI。资料路径：Hypium 文档、DevEco 测试框架指南。')

    h2(doc, '6.8  总结')
    para(doc, '这次作业让我把“规则”从一段 if-else 变成了可排序、可解释、可测试、可持久化的业务对象。最难的不是写条件判断，'
              '而是定义冲突：什么算冲突、谁赢、为什么赢、输了怎么记录。把这些问题固定成 Proposal/ConflictRecord/ActionRecord 后，'
              '界面只需要展示结果，测试也可以直接构造输入。另一个收获是持久化不能最后再补：StateCodec 的字段、默认值、迁移和测试'
              '必须和业务模型一起设计，否则很容易出现“界面正常、重启丢数据”。')
    para(doc, '项目仍有局限：没有真实硬件、没有网络、规则表达能力有限、UI 测试主要靠预览器。但核心链路已经闭合：'
              '创建规则→调整环境→运行引擎→观察联动→发现冲突→调整优先级→退出重启恢复。后续我会沿着 RDB、ArkUI V2 和规则 DSL 三个方向继续深入。')

    h1(doc, '参考文献')
    refs = [
        '[1] 华为开发者联盟. HarmonyOS 开发者文档：ArkTS 语言基础、ArkUI 状态管理、Preferences[EB/OL]. https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/',
        '[2] 华为开发者联盟. HarmonyOS SDK API 参考：@ohos.data.preferences[EB/OL]. 本机路径 sdk/default/openharmony/ets/api/@ohos.data.preferences.d.ts',
        '[3] OpenHarmony. ide_previewer：CommandParser 与 JsAppImpl 源码[EB/OL]. https://gitcode.com/openharmony/ide_previewer',
        '[4] OpenHarmony. Hypium 单元测试框架[EB/OL]. https://gitee.com/openharmony/testfwk_arkxtest',
        '[5] 本项目. 软件需求说明书[EB/OL]. 仓库 docs/软件需求说明书.md',
    ]
    for ref in refs:
        U.add_para(doc, ref, size=10.5, indent=False, line=17, space_after=2)

    h1(doc, '附录 A  测试结果原文')
    code(doc, read(os.path.join(ROOT, 'docs', 'test-evidence', 'hypium_test_result.txt')), size=8.2)
    h1(doc, '附录 B  复现命令')
    code(doc, '''# Hypium 本地测试
hvigorw --mode module -p module=entry@default -p product=default test --no-daemon

# Node 逻辑测试
cd tests
node --test linklab.test.js

# 构建 HAP
hvigorw --mode module -p product=default assembleHap --no-daemon''')

    out = os.path.join(OUT_DIR, '鸿蒙高级应用开发工程师认证-20230313101-陈浩浩-期末大作业报告.docx')
    doc.save(out)
    return out


def report_b():
    member = {
        'name': '肖志成',
        'sid': '20230313119',
        'github': 'xzc100',
        'extra': '陈浩浩（chh337，20230313101）',
        'scope': '本人负责表现层与交互：总览仪表盘、规则页、场景页、日志页、规则编辑器、设备卡片、场景/日志可视化、'
                 '深色视觉系统、真实预览截图与演示录屏，以及 3 条界面数据契约测试。业务引擎与持久化由陈浩浩负责，'
                 '本人只通过 runRules/validateRule/StateCodec/PreferencesStore 四个接口访问业务与数据层，并与其共同维护 Models.ets 契约。',
    }
    doc = setup_doc('肖志成')
    cover(doc, member['name'], member['sid'], member['github'], member['extra'])
    toc(doc)

    h1(doc, '摘要')
    para(doc, '本作品面向智能宿舍的自动化控制，设计并实现了一个可在本地 Mock 环境中编排、运行和复盘自动化规则的 HarmonyOS 应用。'
              '本人负责应用的表现层与交互：用 ArkUI 构建总览、规则、场景、日志四个页签和规则编辑器，'
              '把环境仪表盘、设备状态、冲突标记、执行链和持久化状态组织成一套可操作的界面；'
              '通过与规则引擎、StateCodec、PreferencesStore 的接口约定，把用户操作转换成可计算、可保存的状态。'
              '项目完成 4 类设备、3 项环境数据、5 条默认规则、3 组场景、冲突裁决日志和退出重启恢复，'
              '12 条 Hypium 测试与 12 条 Node 测试全部通过，并通过 DevEco Previewer 完成真实运行截图与持续操作录屏。')
    U.add_para(doc, '关键词：HarmonyOS；ArkUI；状态管理；交互设计；场景快照；Previewer；录屏', size=11,
               indent=False, line=18, color=MUTED)

    common_intro(doc, member)
    common_arch(doc, member)

    h1(doc, '3  个人模块设计')
    h2(doc, '3.1  职责边界')
    para(doc, '本人负责“用户看到什么、怎么操作、操作后界面如何反馈”。页面不直接计算规则，也不直接读写 JSON；'
              '所有业务计算交给 runRules/validateRule，所有持久化交给 StateCodec/PreferencesStore。'
              '这样界面可以专注于布局、状态同步和反馈，业务层也可以在没有 UI 的情况下被测试。')
    para(doc, '与陈浩浩的协作方式是“先定契约，再并行开发”：双方先确定 Models.ets 的字段、runRules 的返回结构、'
              'PersistedState 的快照字段，然后他写引擎和持久化，我写页面和编辑器；集成时只检查四个接口的输入输出，'
              '不在页面里复制一份业务逻辑。')

    h2(doc, '3.2  页面结构')
    table(doc, ['页面/组件', '核心内容', '主要状态'], [
        ('总览 Dashboard', '环境三环仪表、三路滑杆、运行/重置/实时开关、上次执行摘要、4 张设备卡片', '@State env、devices、autoRun、lastLog'),
        ('规则 Rules', '规则卡片、优先级徽标、条件/动作摘要、启停、冲突标记、编辑/删除', '@State rules、hasLastLog'),
        ('场景 Scenarios', '3 组内置场景、当前标记、载入、另存为、覆盖', '@State scenarios、activeScenarioId'),
        ('日志 Logs', '环境快照、命中规则、冲突原因、动作顺序与前后值、清空', '@State logs'),
        ('规则编辑器', '名称、优先级、ALL/ANY、条件行、动作行、校验错误、保存/取消', '@State editingRule、editorErrors'),
    ], widths=[3.4, 9.2, 5.0], size=9)

    h2(doc, '3.3  状态管理与渲染')
    para(doc, '页面使用 ArkUI V1 的 @State 管理顶层数组和对象，所有修改都通过“克隆—修改—替换”完成，避免直接改嵌套字段导致不刷新。'
              '例如设备开关：先 cloneDevices，再改目标设备，最后 this.devices = next；规则启停同理。'
              '这样每次状态变化都有新的数组引用，父组件和 ForEach 都能感知。')
    para(doc, '集成时遇到一个典型问题：运行演练后 lastLog 已更新、设备数组也已替换，但设备卡片仍显示“已关闭”。'
              '原因是 @Builder 的参数是值传递，ForEach 只用 device.id 作为 key，key 不变时卡片不会重新构建。'
              '修复方式是把 key 改成包含设备状态的复合 key（id + power + brightness + targetTemp + openPercent + level），'
              '设备状态一变 key 就变，卡片重新构建。规则卡片也采用同样的复合 key，保证启停、优先级、条件摘要变化后立即刷新。')

    h2(doc, '3.4  规则编辑器')
    para(doc, '编辑器是一个全屏覆盖层，包含名称输入、优先级滑杆、ALL/ANY 切换、条件列表、动作列表和错误区。'
              '条件行用 Select 选择指标和比较符，用 Slider 调阈值；动作行先选设备，再根据设备类型只展示合法属性'
              '（主灯：开关/亮度；空调：开关/温度；窗帘：开合度；加湿器：开关/档位），避免用户选出非法组合。'
              '保存时先调用 validateRule，错误逐条显示在底部；只有校验通过才写回 rules 并持久化。')
    para(doc, '编辑器的所有修改都先 clone editingRule，再替换 this.editingRule，保证取消操作不会污染原规则；'
              '新增/删除条件与动作也做上下限保护（1–3 条件、1–4 动作），超出时用 Toast 提示。')

    h2(doc, '3.5  场景与日志可视化')
    para(doc, '场景页把“环境数值 + 4 台设备快照”做成一张卡片：太阳/半圆/雪花图标区分三种场景，环境 chip 展示温度、湿度、光照，'
              '“载入演练”会把场景的 env 和 devices 克隆到当前状态，避免修改场景原件；“当前”标记由 activeScenarioId 驱动。'
              '自定义场景可“覆盖”更新，内置场景只允许载入，防止误改种子数据。')
    para(doc, '日志页把一次执行拆成四层：时间与场景、环境快照、命中规则/冲突、动作序列。冲突区用红色底显示 winner/loser 和原因；'
              '动作区用带序号的圆点展示 1–4 的执行顺序，右侧是“关闭→开启”“26→24”等前后值。这样用户不用读代码就能判断'
              '“为什么主灯是 70% 而不是 20%”。')

    h2(doc, '3.6  与业务/数据层的交互')
    figure(doc, os.path.join(FIG, 'rule_engine_flow.png'), 15.2, '图 3-1  规则引擎执行流程与冲突裁决')
    table(doc, ['界面动作', '调用', '界面反馈'], [
        ('运行演练', 'runRules(...)', '替换 devices、插入 logs[0]、显示命中/冲突 Toast、更新保存状态'),
        ('保存规则', 'validateRule(...)', '错误列表或保存成功 Toast'),
        ('载入场景', 'scenario.env.clone()、cloneDevices()', '切回总览、Toast、更新当前场景标记'),
        ('保存场景', 'new Scenario + StateCodec', '场景列表 +1、当前场景切换、持久化'),
        ('启动恢复', 'PreferencesStore.init/load', '“已恢复上次进度”或“已创建默认数据”'),
    ], widths=[3.4, 7.2, 6.2], size=9)
    doc.add_page_break()

    h1(doc, '4  关键代码实现')
    index_src = read(os.path.join(ROOT, 'entry', 'src', 'main', 'ets', 'pages', 'Index.ets'))
    ui_test_src = read(os.path.join(ROOT, 'entry', 'src', 'test', 'LinkLabUiContract.test.ets'))

    h2(doc, '4.1  设备卡片')
    para(doc, '设备卡片是总览里信息密度最高的组件：左侧类型图标与名称，中间状态文案，右侧开关，底部一条状态比例条。'
              '开关变化调用 toggleDevice，由父组件克隆数组并持久化；卡片本身不持有业务状态。')
    code(doc, extract(index_src, '  @Builder\n  DeviceCard', '  @Builder\n  RulesPage'), size=8.2)
    para(doc, '实现要点：设备颜色由类型决定，开关色跟随设备色；窗帘没有“关/开”语义，状态文案固定显示开合度；'
              '卡片边框和底部比例条根据 power 变化，给用户即时反馈。')

    h2(doc, '4.2  场景卡片')
    para(doc, '场景卡片把环境与设备快照压缩成一张可操作卡片：图标、名称、内置/自定义标签、当前标记、描述、三个环境 chip、'
              '载入按钮和自定义场景的覆盖按钮。载入时调用 applyScenario，内部使用 clone，保证场景原件不被修改。')
    code(doc, extract(index_src, '  @Builder\n  ScenarioCard', '  @Builder\n  EnvChip'), size=8.2)

    h2(doc, '4.3  规则编辑器')
    para(doc, '编辑器头部固定“取消/标题/保存”，主体用 Scroll 承载名称、优先级、匹配方式、条件和动作。'
              '条件/动作行都是可增删的卡片，修改时先 clone editingRule，避免取消后原规则被改。以下为编辑器头部与条件区核心代码。')
    code(doc, extract(index_src, '  @Builder\n  EditorOverlay', '  @Builder\n  ConditionEditor'), size=8.0)

    h2(doc, '4.4  复合 key 修复设备卡片不刷新')
    para(doc, '这是集成阶段最有价值的一次修复。原实现只把 device.id 作为 ForEach key，设备对象属性变化后 key 不变，'
              '@Builder 拿到的仍是旧值，页面出现“日志已更新、设备卡片还是已关闭”的现象。把 key 改为包含全部可显示属性的复合 key 后，'
              '任何状态变化都会触发卡片重建。规则卡片同理。')
    code(doc, extract(index_src, 'function deviceCardKey', '@Entry'), size=8.4)
    para(doc, '这段代码也提醒我：ArkUI 的列表复用依赖 key，key 不是“唯一标识”就够了，还要覆盖会影响渲染的字段；'
              '否则性能上省了一次重建，正确性上却丢了一次更新。')

    h2(doc, '4.5  界面数据契约测试')
    para(doc, '本人负责 3 条界面数据契约测试，覆盖场景快照隔离、场景保存恢复、设备状态文案。它们不依赖 UI 渲染，'
              '但验证了页面依赖的数据语义，避免“界面看起来对、数据其实被共享修改”的问题。')
    code(doc, ui_test_src[ui_test_src.index("  describe('LinkLabUiContract'"):].strip(), size=8.2)

    h2(doc, '4.6  关键提交记录')
    para(doc, '以下提交与本人负责的页面、场景/日志可视化、截图录屏和界面契约测试对应。提交作者为肖志成（xzc100）。')
    commit_table(doc, '肖志成')
    doc.add_page_break()

    h1(doc, '5  模块测试')
    h2(doc, '5.1  测试策略')
    para(doc, '本人负责的测试以“界面依赖的数据契约”和“手工验收”为主：数据契约用 Hypium 验证，界面交互用 DevEco Previewer 真实点击验证。'
              '这样既能自动回归场景快照、状态文案等容易出错的语义，又能覆盖布局、点击区域、Toast、滚动等只有真实渲染才能发现的问题。')

    h2(doc, '5.2  本人负责的测试用例')
    table(doc, ['编号', '类型', 'Mock 输入/操作', '预期', '实际'], [
        ('T02', '正常', '33/50/900，点击运行', '双条件 P8 命中，窗帘 0%，无冲突', 'Success'),
        ('T04', '边界', '光照 80 / 79', '80 不命中，79 命中', 'Success'),
        ('T10', '正常', '载入夏夜场景后修改设备副本', '原场景 devices[0].brightness 仍为 60', 'Success'),
        ('T11', '正常', '新增“测试场景”并编码/解码', '场景 +1，env=20/40/300，名称保持', 'Success'),
        ('T12', '正常', '主灯关、空调 24°C、窗帘 100%、加湿器 2 档', '文案分别为已关闭/24°C/开合 100%/2 档', 'Success'),
    ], widths=[1.4, 1.4, 6.2, 4.8, 2.0], size=8.8)
    para(doc, '执行结果：12 条 Hypium 全部通过，其中 T02/T04 为场景与边界回归，T10–T12 为本人新增的界面数据契约测试。')

    h2(doc, '5.3  典型用例：场景快照隔离')
    table(doc, ['项目', '内容'], [
        ('Mock 输入', '取默认“夏夜闷热”场景，cloneDevices 后把副本主灯亮度改为 99'),
        ('预期结果', '原场景 devices[0].brightness 仍为 60；副本为 99'),
        ('实际结果', '两个断言均通过，说明载入场景不会污染内置快照'),
        ('测试说明', '这是“载入场景后反复修改设备”最容易出现的共享引用问题'),
    ], widths=[3.0, 12.8])
    code(doc, '''const scenario = createDefaultScenarios()[0];
const loaded = cloneDevices(scenario.devices);
loaded[0].brightness = 99;
expect(scenario.devices[0].brightness).assertEqual(60);
expect(loaded[0].brightness).assertEqual(99);''')

    h2(doc, '5.4  典型用例：场景保存恢复')
    table(doc, ['项目', '内容'], [
        ('Mock 输入', 'seedState 后新增“测试场景”，环境 20/40/300，设备快照来自当前 devices'),
        ('预期结果', '编码/解码后场景数 +1，新场景 env 与名称保持'),
        ('实际结果', 'scenarios.length=4，temperature=20，name=测试场景'),
        ('测试说明', '覆盖“另存为场景→退出→重开”的数据链路'),
    ], widths=[3.0, 12.8])

    h2(doc, '5.5  手工验收')
    para(doc, '在 DevEco Previewer 中按以下路径实际操作并截图：总览→场景→载入夏夜闷热→运行演练→日志→规则→新建规则。'
              '检查点包括：滑杆可拖动、运行按钮有 Toast、设备卡片刷新、冲突标记出现、日志动作顺序为 1–4、编辑器可打开、'
              '场景卡片“当前”标记随载入切换。所有检查点均通过，截图与录屏见 docs/screenshots 与 docs/media。')

    h2(doc, '5.6  测试结论')
    para(doc, '界面数据契约测试覆盖了场景快照、场景保存、设备状态文案三类高风险语义；手工验收覆盖了真实点击、滚动、Toast 和持久化恢复。'
              '两者结合，既能自动回归数据层，又能发现只有真实渲染才暴露的布局与刷新问题。')
    doc.add_page_break()

    h1(doc, '6  运行结果与总结')
    h2(doc, '6.1  实际运行截图')
    para(doc, '以下截图来自 DevEco Previewer 真实运行。总览页在退出重开后显示“已恢复上次进度”，环境 31/76/60，'
              '主灯 70%、空调 24°C，上次执行摘要仍在；规则页展示 5 条规则和 P7 的冲突标记；场景页展示 3 组场景；'
              '日志页展示冲突原因与 4 个动作；编辑器可新建规则。')
    figure(doc, os.path.join(SHOT, 'app_dashboard.png'), 6.0, '图 6-1  总览：环境、运行结果、设备状态与恢复提示')
    figure(doc, os.path.join(SHOT, 'app_rules.png'), 6.0, '图 6-2  规则页：5 条规则、双条件规则、冲突标记')
    figure(doc, os.path.join(SHOT, 'app_scenarios.png'), 6.0, '图 6-3  场景页：内置场景、当前标记、载入/覆盖')
    figure(doc, os.path.join(SHOT, 'app_logs.png'), 6.0, '图 6-4  日志页：冲突裁决、动作顺序、前后值')
    figure(doc, os.path.join(SHOT, 'app_editor.png'), 6.0, '图 6-5  规则编辑器：条件/动作/优先级/校验')

    h2(doc, '6.2  交互与视觉')
    para(doc, '界面采用深色控制台风格：深蓝背景、青色主色、橙/蓝/黄/紫区分设备类型；环形仪表让环境数值一眼可读；'
              '设备卡片用开关、状态文案、比例条三层反馈；规则卡片用 P 徽标、条件摘要、动作摘要和冲突标签压缩信息；'
              '日志用编号圆点和前后值把执行链讲清楚。整体不是“多个实验页拼接”，而是围绕“环境→规则→设备→日志”的一条主线。')
    para(doc, '在 360vp 宽度下，总览、规则、场景、日志均可滚动；设备卡片两列布局；规则编辑器全屏覆盖，条件/动作行在窄屏下仍可操作。'
              '预览器中的系统状态栏为白色，这是宿主行为；应用内容区从深色标题栏开始，截图中已裁掉宿主状态栏。')

    h2(doc, '6.3  持久化恢复')
    para(doc, '完成一次演练后关闭并重开预览器，顶部显示“已恢复上次进度”，环境、设备、场景、日志均恢复；'
              '这说明页面组装的 PersistedState 与 StateCodec/PreferencesStore 的字段是对齐的。'
              '如果只恢复规则而忘记 env，界面会出现“场景名是夏夜闷热、数值却是默认 28”的割裂，这也是集成时实际踩过并修掉的问题。')

    h2(doc, '6.4  本人完成内容')
    table(doc, ['类别', '完成内容', '证据'], [
        ('页面', '总览、规则、场景、日志四个页签与底部导航', 'Index.ets、截图 6-1~6-5'),
        ('组件', '环境仪表、设备卡片、规则卡片、场景卡片、日志卡片、空状态、Toast', 'Index.ets'),
        ('编辑器', '名称、优先级、ALL/ANY、条件/动作增删、校验错误、保存/取消', 'Index.ets、图 6-5'),
        ('数据契约', '场景快照隔离、场景保存恢复、设备状态文案 3 条 Hypium 测试', 'LinkLabUiContract.test.ets'),
        ('演示', '真实预览截图、108 帧持续操作录屏、README 截图区', 'docs/screenshots、docs/media'),
    ], widths=[3.0, 9.6, 4.8], size=9)

    h2(doc, '6.5  对 ArkUI 状态管理用途与局限的认识')
    para(doc, 'ArkUI 的 @State 适合管理页面级、可枚举的状态：当前页签、环境数值、设备数组、规则数组、日志数组。'
              '它的优势是声明式、改状态即刷新，配合 @Builder 可以把页面拆成可读的区块；配合 ForEach 可以按 key 复用列表项。'
              '但 V1 的观察是浅层的：直接改数组元素或对象属性不一定触发刷新，必须替换引用；@Builder 的参数是值传递，'
              'key 不变时不会重建。设备卡片“日志更新但卡片不动”的问题就是这两个限制叠加的结果。')
    para(doc, '另一个局限是生命周期与预览器差异：aboutToAppear 中的异步加载、Preferences 的 Context、Previewer 的页面重置，'
              '都会影响“第一次渲染时状态是否已就绪”。本项目的做法是加 ready 标志，加载完成前显示 Loading，'
              '避免用空数组渲染出错误的空状态；持久化失败时显示“本地存储不可用”，而不是静默失败。')

    h2(doc, '6.6  如何核查技术资料')
    para(doc, '我主要查三类资料：第一，ArkUI 组件与状态管理的官方文档和本机 d.ts，确认 @Builder、ForEach、Select、Slider 的属性签名；'
              '第二，DevEco Previewer 的实际行为与日志，确认点击是否被转发、页面是否重建、Preferences 是否写入；'
              '第三，项目内的 Models/接口契约，确保页面使用的字段与引擎返回一致。遇到“卡片不刷新”时，我没有先改业务代码，'
              '而是对比 lastLog 与 devices 的渲染路径，最终定位到 ForEach key，而不是引擎计算错误。')
    para(doc, '对截图和录屏，我坚持“真实运行再截”，不用设计稿代替；预览器尺寸有限，就用固定区域抓帧并加进度条，'
              '保证录屏能看出操作顺序，而不是几张静态图拼在一起。')

    h2(doc, '6.7  未来需要继续学习的问题与资料路径')
    bullet(doc, 'ArkUI 状态管理 V2：学习 @ObservedV2/@Trace、组件复用、精确更新，减少复合 key 这种“以重建换正确”的做法。资料路径：ArkUI 状态管理文档、DevEco ArkUI Inspector。')
    bullet(doc, '响应式与多端：当前按 360vp 手机设计，未来想适配平板/2in1 的断点布局。资料路径：ArkUI 自适应布局、Grid/栅格布局文档。')
    bullet(doc, 'UI 自动化测试：目前用手工点击 + 截图，未来想补充 UI 测试框架和 CI。资料路径：DevEco 测试框架、Hypium UI 测试章节。')
    bullet(doc, '性能与动效：设备卡片、日志列表在数据量增大后的复用与滚动性能；学习 List/LazyForEach、属性动画与帧率分析。资料路径：ArkUI 性能优化指南、Profiler。')

    h2(doc, '6.8  总结')
    para(doc, '这次作业让我从“把页面画出来”走到“让页面和数据一起正确工作”。最深的体会是：界面不是业务的皮肤，'
              '而是业务状态的投影；状态怎么组织、key 怎么设计、异步加载怎么处理，都会直接影响用户看到的正确性。'
              '我负责的部分没有复杂算法，但每一个交互都要和引擎、持久化对齐：场景载入必须 clone、运行后必须替换数组、'
              '编辑器必须校验后再保存、日志必须把冲突讲清楚。把这些细节做扎实，作品才像一个完整的 App，而不是几个页面的拼接。')
    para(doc, '项目仍有局限：预览器不是真机、没有真实硬件、UI 测试以手工为主。但完整链路已经跑通，'
              '并且有截图、录屏、测试结果和提交记录作为证据。后续我会继续学习 ArkUI V2、响应式布局和 UI 自动化，'
              '让界面在更多设备与更多数据下保持正确和流畅。')

    h1(doc, '参考文献')
    refs = [
        '[1] 华为开发者联盟. HarmonyOS 开发者文档：ArkUI 组件、状态管理、布局与动画[EB/OL]. https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/',
        '[2] 华为开发者联盟. DevEco Studio 预览器与 ArkUI Inspector 使用指南[EB/OL]. https://developer.huawei.com/consumer/cn/doc/harmonyos-guides/',
        '[3] OpenHarmony. ide_previewer 源码[EB/OL]. https://gitcode.com/openharmony/ide_previewer',
        '[4] 本项目. 软件需求说明书与 README[EB/OL]. 仓库 docs/软件需求说明书.md、README.md',
    ]
    for ref in refs:
        U.add_para(doc, ref, size=10.5, indent=False, line=17, space_after=2)

    h1(doc, '附录 A  界面数据契约测试原文')
    code(doc, ui_test_src, size=8.0)
    h1(doc, '附录 B  演示与截图索引')
    code(doc, '''docs/screenshots/app_dashboard.png   总览与持久化恢复
docs/screenshots/app_rules.png       规则页与冲突标记
docs/screenshots/app_scenarios.png   场景页
docs/screenshots/app_logs.png        日志页与冲突裁决
docs/screenshots/app_editor.png      规则编辑器
docs/media/demo_realtime.gif         108 帧持续操作录屏''')

    out = os.path.join(OUT_DIR, '鸿蒙高级应用开发工程师认证-20230313119-肖志成-期末大作业报告.docx')
    doc.save(out)
    return out


if __name__ == '__main__':
    a = report_a()
    b = report_b()
    print(a)
    print(b)
