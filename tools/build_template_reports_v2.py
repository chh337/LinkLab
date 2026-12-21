# -*- coding: utf-8 -*-
"""Second-generation template reports: two clearly different narratives and detailed experiments."""
import os
import sys

sys.path.insert(0, r'D:\Users\haohao\Documents\deepseek-harness\default-workspace')
import build_template_reports as base

from docx.oxml import OxmlElement
from docx.shared import Pt
from docx.text.paragraph import Paragraph


# ---------- role-specific tables ----------
def fill_data(doc, member):
    table = doc.tables[6]
    if member['role'] == 'engine':
        rows = [
            ('PersistedState', 'version / rules / devices / scenarios / logs / env / activeScenarioId / autoRun',
             '一次启动恢复所需的完整快照根对象', 'JSON 写入 Preferences 的 linklab_state_v1；decode 后重建类实例'),
            ('AutomationRule', 'id / name / enabled / priority / matchMode / conditions / actions',
             '可排序、可校验的规则定义', '保存在 PersistedState.rules；条件与动作嵌套在规则内'),
            ('Proposal（运行时）', 'rule / action / sequence / key()',
             '命中规则展开后的动作候选，供分组与裁决', '不持久化，只在 runRules 内部存在'),
            ('RunLog / ConflictRecord', 'matchedRules / conflicts / actions / note；winner / losers / reason',
             '一次执行的证据链和冲突解释', '写入 logs[0]；decode 时最多保留 50 条'),
            ('EnvState', 'temperature / humidity / light',
             '规则条件的输入，也是旧快照迁移的兜底来源', 'state.env；缺失时按 activeScenarioId 的场景环境补齐'),
        ]
    else:
        rows = [
            ('EnvState', 'temperature / humidity / light',
             '总览三环仪表和三路滑杆的数据源', 'state.env；滑杆结束触发 persist'),
            ('DeviceState', 'id / name / type / power / brightness / targetTemp / openPercent / level',
             '设备卡片、状态文案和复合 key 的来源', 'state.devices；开关/滑杆后整体替换数组'),
            ('Scenario', 'id / name / description / builtin / env / devices',
             '场景卡内容、当前场景标记和载入基线', 'state.scenarios；载入时 cloneDevices'),
            ('RunLog', 'matchedRules / conflicts / actions / note',
             '日志卡、动作序号和规则冲突徽标', 'state.logs[0]；重启后可查看'),
            ('Page State', '@State activeTab / activeScenarioId / lastLog / showEditor / editingRule',
             '页面显隐、当前页签与编辑器草稿', '仅内存；持久化时转成 PersistedState 字段'),
        ]
    base.fill_table(table, rows, size=8.2)
    if member['role'] == 'engine':
        base.add_para_after_table(table, '表 3.1 把“运行中间态”和“持久化对象”分开：Proposal 只在 runRules 内部存在，'
                                      '不写入快照；这样以后调整裁决算法时，不需要修改存储协议。')
    else:
        base.add_para_after_table(table, '表 3.1 中 Page State 不落盘，它只决定页面当前显示哪一页、哪个弹层；'
                                      'DeviceState 与 RunLog 才是重启后需要恢复的对象。')


def fill_interfaces(doc, member):
    table = doc.tables[7]
    if member['role'] == 'engine':
        rows = [
            ('runRules', 'rules: AutomationRule[]；devices: DeviceState[]；env: EnvState；scenarioName: string；now: number',
             'RunResult（devices / log / changed）', '空规则、无命中、未知设备、同属性同值均安全返回；动作限幅'),
            ('ruleMatches', 'rule: AutomationRule；env: EnvState', 'boolean', '空条件返回 false；ALL 要求全部成立，ANY 任一成立'),
            ('validateRule', 'rule: AutomationRule；devices: DeviceState[]', 'string[] 错误列表', '名称/优先级/条件数/动作数/阈值/重复控制逐项检查'),
            ('StateCodec.encode / decode', 'PersistedState / string', 'string / PersistedState | null', '坏 JSON 返回 null；缺 env 的旧快照按场景迁移'),
            ('PreferencesStore.save / load', 'PersistedState / 无', 'boolean / PersistedState | null', 'Context 初始化失败返回 false；读取失败返回 null'),
        ]
    else:
        rows = [
            ('loadState', '无', 'Promise<void>', '读取失败回退 seedState；页面显示“已创建默认数据”'),
            ('applyScenario', 'scenario: Scenario', 'void', 'cloneDevices 后替换 env/devices/activeScenarioId；不修改原场景'),
            ('runSimulation', '当前 rules/devices/env', 'void（应用 RunResult 到页面状态）', '无规则/无命中仍生成日志；结果 devices 整体替换'),
            ('saveRule', '当前 editingRule', 'void', 'validateRule 有错时不关闭编辑器，errors 显示在底部'),
            ('persist', '当前页面状态', 'void', 'Preferences 不可用时顶部保存状态显示“保存失败”，内存状态继续有效'),
            ('deviceCardKey / ruleCardKey', 'DeviceState / AutomationRule', 'string', '影响显示的字段变化时 key 必变化，保证 ForEach 重建'),
        ]
    base.fill_table(table, rows, size=8.2)


def fill_tests(doc, member):
    table = doc.tables[9]
    if member['role'] == 'engine':
        rows = [
            ('正常', '夏夜 31/76/60，默认 5 条规则，runRules', '命中 P9/P7/P3；P7 以 70% 压过 P3 的 20%；空调 24°C；4 个动作', 'normal_summer_night Success；matchedRules=3、conflicts=1、winner=rule_dark_light'),
            ('正常', '盛夏 33/50/900，runRules', 'P9 与 P8 命中；窗帘开合度 0%；无冲突', 'normal_two_conditions Success；curtain.openPercent=0、conflicts=0'),
            ('边界', '只保留 P9，温度 28 与 28.5', '28 不满足“>28”，28.5 满足', 'boundary_temperature Success；false / true 两个断言'),
            ('边界', '只保留 P3，光照 80 与 79', '80 不满足“<80”，79 满足', 'boundary_light Success；false / true 两个断言'),
            ('异常', 'validateRule 输入空名称、优先级 0、阈值 99', '返回多条可读错误，不抛异常', 'validate_bad_rule Success；errors.length > 0'),
            ('异常', 'decode("{broken")、decode("{}")', '返回 null，由页面回退种子数据', 'persistence_bad_json Success；两项均 null'),
            ('边界', '亮度动作值 200，设备范围 0–100', '写入时被 clamp 到 100', 'clamp_action_value Success；brightness=100'),
        ]
    else:
        rows = [
            ('正常', '夏夜场景 cloneDevices，loaded[0].brightness 改为 99', '原场景仍 60，副本为 99', 'scenario_snapshot_isolated Success'),
            ('正常', '新增“测试场景”20/40/300，encode→decode', '场景数 3→4，名称与环境不变', 'scenario_save_round_trip Success'),
            ('边界', '主灯关、空调 24°C、窗帘 100%、加湿器 2 档', '状态文案分别为已关闭/24°C/开合 100%/2 档', 'device_status_text Success；4 个断言'),
            ('联调', '盛夏 33/50/900 双条件 P8，在规则卡与日志页观察', '窗帘 0%；规则卡显示 2 个条件全部满足', 'Previewer 手工验收通过；normal_two_conditions 回归通过'),
            ('联调', '光照 80 与 79，比较 P3 冲突徽标', '80 无 P3/无冲突；79 出现 P7 与 P3 冲突标记', 'Previewer 手工验收通过；boundary_light 回归通过'),
            ('异常', '编辑器空名称/优先级 0，点击保存', '弹层不关闭，底部列出错误；规则数不变', 'Previewer 手工验收通过；validateRule 返回错误'),
        ]
    base.fill_table(table, rows, size=8.0)


base.fill_data = fill_data
base.fill_interfaces = fill_interfaces
base.fill_tests = fill_tests


# ---------- paragraph helpers ----------
def para_after(anchor, text, bold=False, indent=True):
    p = OxmlElement('w:p')
    anchor._p.addnext(p)
    para = Paragraph(p, anchor._parent)
    base.body(para, text)
    if not indent:
        para.paragraph_format.first_line_indent = Pt(0)
    if bold:
        for run in para.runs:
            run.bold = True
        para.paragraph_format.space_before = Pt(4)
        para.paragraph_format.space_after = Pt(2)
    return para


def code_after(anchor, text):
    base.add_code_after(anchor, text)


def find_heading(doc, text):
    for p in doc.paragraphs:
        if p.style.name == 'Heading 2' and p.text.strip() == text:
            return p
    raise ValueError('heading not found: ' + text)


def caption_para_before(anchor, text):
    cap = anchor.insert_paragraph_before()
    cap.style = '图表标题五号'
    cap.alignment = 1
    run = cap.add_run(text)
    base.set_run(run, size=10.5)
    return cap


def figure_block_before(anchor, path, width, caption):
    cap = caption_para_before(anchor, caption)
    base.add_figure_before(cap, path, width)


def caption_para_end(doc, text):
    cap = doc.add_paragraph(style='图表标题五号')
    cap.alignment = 1
    run = cap.add_run(text)
    base.set_run(run, size=10.5)
    return cap


def figure_block_end(doc, path, width, caption):
    cap = caption_para_end(doc, caption)
    base.add_figure_before(cap, path, width)


def body_before(anchor, text):
    p = anchor.insert_paragraph_before()
    base.body(p, text)
    return p


def body_end(doc, text):
    p = doc.add_paragraph()
    base.body(p, text)
    return p


def report(member, texts):
    doc = base.base_report(member)
    prompts = [p for p in doc.paragraphs if p.style.name == '填写提示蓝色']
    assert len(prompts) == 15, len(prompts)
    for p, text in zip(prompts, texts):
        base.body(p, text)
    return doc, prompts


# ---------- 陈浩浩：引擎 / 持久化 / 白盒实验 ----------
def report_a():
    member = {'name': '陈浩浩', 'sid': '20230313101', 'github': 'chh337',
              'partner': '肖志成（xzc100，20230313119）', 'role': 'engine'}
    texts = [
        'LinkLab 的使用对象是住校学生和宿舍协管员。真实宿舍里，空调、照明和窗帘通常由不同的人在不同时间手动开关；'
        '把“温度超过 28℃就开空调”写在纸上，遇到灯光和窗帘同时变化时，规则之间还会互相覆盖。LinkLab 把这些经验做成可编辑的规则对象：'
        '每条规则由条件、动作和优先级组成，运行时对同一设备的同一属性只允许保留一个最终值。用户的操作路径是载入一个环境场景、'
        '确认温湿度/光照、点击运行，再在日志里核对每条规则为什么命中、哪条规则胜出、执行顺序是什么。',

        '从提交的代码和运行结果看，主题三要求的 4 类设备、3 项环境指标、5 条内置规则（含 1 条双条件规则）都已实现。'
        '规则支持新增、编辑、启停和删除；运行后产生命中的规则列表、冲突列表和按执行顺序排列的动作记录；场景可载入、另存和覆盖；'
        '所有状态写入 Preferences。我的验证重点不在页面是否好看，而在 31/76/60 的夏夜输入能否稳定得到 3 条命中、1 处冲突和 4 个动作，'
        '以及损坏 JSON 时能否安全回退。尚未实现的是设备通信协议、真实传感器和云同步；当前环境与设备是本地 Mock，执行结果是确定性的单步计算。',

        '从计算角度看，系统可以拆成“输入对象—规则计算—快照—证据”四段。页面只把 Environment、设备数组和规则数组交给业务层；'
        'RuleEngine 在内部完成排序、求值、动作提案和冲突裁决，返回 RunResult；StateCodec 负责把 PersistedState 转成 JSON，'
        'PreferencesStore 只做字符串读写。这样做的目的，是让同一组输入不依赖 UI 也能重复得到同一组输出。一次运行演练的调用链是：'
        '滑杆取值 → RuleEngine.runRules → 生成 working 设备副本 → 写入 RunLog → 页面替换状态 → StateCodec.encode → Preferences.put。'
        '图中绿色是本人负责的规则引擎、冲突裁决、持久化和测试，蓝色是肖志成负责的界面与演示。',

        '模块表中，领域模型和 RuleEngine 是本人维护的“计算内核”，Defaults/Scenario 提供可复现的初始数据，'
        'StateCodec/PreferencesStore 是存储边界；页面通过 runRules、validateRule、sortRules 与 PreferencesStore 调用业务/数据层，StateCodec 的编解码由 PreferencesStore 内部调用，页面只用 seedState 做默认数据兜底。以夏夜场景为例，'
        '页面传入默认 5 条规则和 4 台设备，引擎内部把 P9/P7/P3 展开为 5 个动作提案；P7 与 P3 对主灯亮度的目标值分别是 70 和 20，'
        '按 deviceId::property 分组后形成 1 条 ConflictRecord；最终 4 个动作写进日志，页面只负责把 devices 和 logs[0] 替换为新值。'
        '这个衔接的重点是：冲突不会通过抛异常中断执行，而是以数据形式返回，页面可以选择显示、记录或忽略。',

        '我承担的是偏后端的部分：Models.ets 的 Rule/Condition/RuleAction/RunLog 定义，Defaults.ets 的 4 设备/5 规则/3 场景，'
        'RuleEngine.ets 的条件与冲突算法，RuleValidator 的输入约束，StateCodec.ets 的编码/解码/迁移，PreferencesStore.ets 的读写，'
        '以及两份测试。关键决定有三个：第一，引擎输入不被修改，所有执行都在 clone 上完成；第二，冲突按 priority 降序后取组内第一条，'
        '同优先级按 id 升序，使排序与裁决可以分开测试；第三，PersistedState 增加 env 字段并在 decode 中兼容旧快照，避免场景名与数值不一致。'
        '对应源码位置为 entry/src/main/ets/model、logic、data 三个目录，界面代码由肖志成负责。',

        '规则执行分为七步：1）过滤 enabled 为 false 的规则；2）复制数组后按 priority 降序、id 升序排序；3）逐条计算条件，'
        'ALL 统计满足数是否等于条件数，ANY 判断是否至少一个满足；4）命中规则的动作展开为 Proposal，并记录 rule/action/sequence；'
        '5）用 deviceId::property 作 Map key 分组；6）同组长度大于 1 且目标值不同时才生成冲突，组内第一条胜出；7）按提案原始顺序遍历，'
        '只执行 winner，调用 setProperty 写入并 clamp，记录 before/after 和顺序号。边界输入包括空条件、空动作、未知设备、同值重复控制、'
        '越界亮度和无命中；空条件直接 false，未知设备跳过，越界值由 DeviceState 限幅，无命中返回空 matchedRules。',

        '这些接口的分工可以用一次保存来解释：编辑器先调 validateRule 得到 errors，只有 errors 为空才写入 rules；运行按钮调 runRules，'
        '拿到 devices/log；每次持久化前调 StateCodec.encode，启动时先 PreferencesStore.load，再 decode。ruleMatches 和 sortRules 是引擎内部函数，'
        '测试直接调用，不经过页面。输入异常时，validateRule 返回多条可读错误而不是抛异常；decode 对空串、坏 JSON、缺少 rules/devices 的对象都返回 null；'
        'PreferencesStore 的 Context 不可用时 save 返回 false，页面改用内存状态并给出提示。',

        '选 ruleMatches 和 resolveConflicts，而不是只贴整段 runRules。前者是“规则是否命中”的最小判定单元，后者是“冲突为什么产生”的核心。'
        '关键点有三：空条件必须返回 false，否则会被误判为 ALL 命中；resolveConflicts 只有在目标值不同时才记录冲突，同值重复控制不制造噪声；'
        '胜出者不必重新比较，因为 proposals 已按排序后的规则展开，组内第一条就是最高优先级，若优先级相同则按 id 升序。'
        '对应 Git 记录：`6a43531 feat(engine): implement rule evaluation and priority conflict resolution`；持久化实现对应 `7460316 feat(persistence): add state codec, migration and Preferences storage`。',

        'ArkTS 的类型系统在这里不是装饰：Condition.metric、CompareOp、DeviceProperty 都是枚举，动作值写错属性会在编译期暴露；'
        'Map<string, Proposal[]> 把分组逻辑从嵌套循环中拿出来。另一个取舍是使用纯函数 + 克隆而不是在页面里直接改设备，代价是一次运行要复制 4 个设备对象，'
        '收益是测试可以断言原数组未被修改。Preferences 的限制也很明显：没有事务、没有条件查询、没有跨设备同步，整块 JSON 读写，日志因此限制 50 条。'
        '选择它是因为本项目启动即用、数据量小，且 Stage 模型下 Context 获取简单；如果以后要做多用户或历史统计，应换 RDB。',

        '实验分为两层。第一层是 DevEco 本地 Hypium：运行 hvigorw 的 entry 测试任务，测试类 LinkLabRuleEngine 的 9 条用例全部走公开函数；'
        '输入用 new EnvState 和 createDefaultRules，时间戳固定，不依赖系统时钟。第二层是 Node：把 Models/Defaults/RuleEngine/StateCodec '
        '用 tsc 编成 CommonJS，再运行 node --test tests/linklab.test.js，同一批输入得到第二套断言。',

        'Hypium 的 9 条引擎用例全部 Success，加上肖志成的 3 条界面契约用例，控制台汇总为 Tests run: 12, Failure: 0, Error: 0, Pass: 12, Ignore: 0；'
        'Node 的 12 条测试输出为 tests 12 / pass 12 / fail 0，耗时 85.9 ms。覆盖率来自 Hypium 的 coverageReport.json：'
        '行 515/637 = 80.8%，函数 59/78 = 75.6%，分支 122/194 = 62.9%。覆盖率没有把 Index.ets 的渲染逻辑算进去，'
        '因此不能把 80.8% 当作整个应用的行覆盖；它只能说明引擎、校验和编解码这些业务函数的测试密度。',

        '问题出现在“改完环境再重启”这条路径上。早期 PersistedState 只有 rules/devices/scenarios/logs，没有 env；用户在总览把环境从场景默认值'
        '改成 33/50/900 并运行，设备与日志都保存了，重启后环境却回到场景里的 31/76/60。Node 的 persistence_round_trip 用例先暴露了这个差异：'
        '测试期望 decode 后的 env.temperature 为 33，实际拿到 31。排查时先确认引擎的 RunLog.env 是正确的，再检查 StateCodec 的字段列表，'
        '发现根对象没有 env，decode 只能用 activeScenarioId 找场景环境兜底。',

        '运行效果以“冲突详情”为观察点。载入夏夜闷热后依次得到：P9 高温制冷命中、P7 暗光开灯命中、P3 深夜柔光命中；P7 优先级 7 高于 P3 的 3，'
        '主灯亮度最终为 70%，P3 的 20% 被压掉；空调开并设 24°C，主灯开并设 70%，共 4 个动作。日志页把 winner/loser、reason、动作序号和前后值分开显示，'
        '能够看出“谁被谁压掉”。',

        '持久化路径是：每次规则保存/启停/删除、设备开关、滑杆结束、场景载入、运行演练、清空日志、实时开关后调用 persist；'
        'persist 组装 PersistedState 后先 StateCodec.encode，再 PreferencesStore.save；应用启动时 loadState 先 load，再 decode。'
        '快照字段包括 version/rules/devices/scenarios/logs/env/activeScenarioId/autoRun；decode 会补默认场景、截断日志到 50 条、给缺失 env 的旧数据找场景兜底。',

        '这次我主要和“状态边界”打交道。规则引擎不是把 if 写在页面里，而是把命中、冲突、动作都变成数据结构；一旦变成结构，排序、同优先级 tie-break、'
        '同值去重、限幅和日志顺序都能被单独测试。另一个体会是：持久化的字段设计要和业务模型一起做。env 这种看似可以从场景推导的字段，'
        '在用户手动调节后就不再等价于场景，必须独立保存；否则界面看起来正常，重启才暴露问题。查资料时我以本机 SDK 的 d.ts 和官方文档为准，'
        '先确认 API 的真实签名，再用 Hypium 写最小断言；未来想学 RDB 的迁移与索引、规则 DSL、以及跨属性冲突的因果分析。',
    ]
    doc, prompts = report(member, texts)

    base.add_figure_before(base.find_caption(doc, '图2.1'), os.path.join(base.ASSETS, 'architecture_chen.png'), 13.0)
    base.add_figure_before(base.find_caption(doc, '图3.1'), os.path.join(base.ASSETS, 'flow_simple.png'), 13.0)
    base.add_figure_before(base.find_caption(doc, '图6.1'), os.path.join(base.ASSETS, 'app_conflict_focus.png'), 8.6)
    base.add_figure_before(base.find_caption(doc, '图6.2'), os.path.join(base.ASSETS, 'app_recovery_focus.png'), 6.0)

    rule_src = base.read(os.path.join(base.ROOT, 'entry', 'src', 'main', 'ets', 'logic', 'RuleEngine.ets'))
    code_after(prompts[7], base.extract(rule_src, 'export function ruleMatches', 'export function sortRules') + '\n\n' +
               base.extract(rule_src, 'function resolveConflicts', 'function chooseWinners'))

    # 5.1 实验环境、数据与步骤
    cur = para_after(prompts[9], '实验环境与数据', bold=True, indent=False)
    cur = para_after(cur, 'DevEco Studio 5.0.13.230、HarmonyOS SDK 5.0.5（API 17）、Hypium 1.0.21、Node 18；测试工程不连接真实设备与网络，'
                           '除 Preferences 外没有外部依赖。正常输入选 31/76/60 和 33/50/900；边界输入选温度 28/28.5、光照 80/79；'
                           '异常输入选空名称、优先级 0、阈值 99、重复动作、坏 JSON。')
    cur = para_after(cur, '实验步骤与判定', bold=True, indent=False)
    cur = para_after(cur, '先在 DevEco 的 entry 模块执行 Hypium 测试，再执行 Node 交叉验证；每条用例只断言一个契约，'
                           '包括 matchedRules 数量、conflicts 的 winnerRuleId、devices 的具体属性、actions 顺序、decode 的 null 和 validateRule 的错误条数。'
                           '测试不只看“是否抛异常”，还要核对返回结构与边界值，避免一个断言掩盖多个问题。')
    code_after(cur, 'hvigorw --mode module -p module=entry@default -p product=default test\nnode --test tests/linklab.test.js')

    # 5.2 测试输出与覆盖说明
    cur = para_after(prompts[10], '自动化输出摘录', bold=True, indent=False)
    code_after(cur, 'Tests run: 12, Failure: 0, Error: 0, Pass: 12, Ignore: 0\n# tests 12\n# pass 12\n# fail 0\n# duration_ms 85.9223')
    cur = para_after(prompts[10], '证据文件为 docs/test-evidence/hypium_test_result.txt、node_test_result.txt 与 coverage-summary.txt；'
                                    '其中 hypium_test_result.txt 记录了 9 条引擎用例和 3 条界面契约用例的逐条 Success，Node 输出记录了 12 条 TAP 结果。')
    # 把测试输出代码移到证据说明之后更自然（代码块重新插到最后）
    # 5.3 问题修复
    cur = para_after(prompts[11], '根因与修复', bold=True, indent=False)
    cur = para_after(cur, '修复分三处：PersistedState 增加 env；StateCodec.encode 自然序列化该字段；decode 优先读 parsed.env，只有旧快照缺少 env 时才用当前场景兜底。'
                           '这样既能让新数据完整往返，也能让旧版本保存的 JSON 平滑迁移。修复后同一用例断言 env.temperature=33 通过，'
                           '预览器重启顶部显示“已恢复上次进度”，环境 31/76/60、主灯 70%、空调 24°C 与上次日志都在。')
    code_after(cur, '// 旧快照迁移：有 env 就使用实际环境，没有才按活动场景补齐\n'
                    'const env = parsed.env === undefined ? fallbackEnv : decodeEnv(parsed.env);')

    h62 = find_heading(doc, '数据恢复与集成')
    body_before(h62, '规则页和编辑器是运行结果的另一半：规则页显示 P7 与 P3 的“冲突”标记，编辑器把条件、动作和优先级放在同一张表单里。'
                     '图6.1(b) 用两张实际页面截图对照规则列表与新建规则表单，可以看出冲突标记不是单独画出来的图标，'
                     '而是由 lastLog.conflicts 驱动的状态。')
    figure_block_before(h62, os.path.join(base.ASSETS, 'app_rule_editor_pair.png'), 11.0, '图6.1(b) 规则与编辑器状态')

    h63 = find_heading(doc, '个人总结')
    body_before(h63, '重启后不只看仪表数值，还要看执行证据是否还在。下面的日志页仍保留 4 条动作、冲突双方和 note，'
                     '说明 logs 与 devices/env 一起被快照恢复；如果只恢复设备而不恢复日志，用户就无法解释这次设备变化。')
    figure_block_before(h63, os.path.join(base.ASSETS, 'app_logs_focus.png'), 7.0, '图6.2(b) 重启后日志仍可查看')

    body_end(doc, '把上述方向整理为近期、中期、长期的路线图，作为后续学习的检查表，如下图所示。')
    figure_block_end(doc, os.path.join(base.ASSETS, 'roadmap_engine.png'), 13.0, '图6.3 后续学习路线：引擎与数据')
    body_end(doc, '下一阶段先选一个方向落地：近期用 RDB 把 log 拆成可查询表，保留现有 rules/devices 的 JSON 快照；'
                  '中期把冲突策略从“优先级高者胜”扩展为可配置；再往后才考虑多设备与边缘协同。'
                  '每一步都用 Hypium 的往返测试和 Previewer 的恢复测试验收。')

    out = os.path.join(base.OUT_DIR, '鸿蒙高级应用开发工程师认证-20230313101-陈浩浩-期末大作业报告.docx')
    doc.save(out)
    return out


# ---------- 肖志成：ArkUI / 交互 / 页面契约实验 ----------
def report_b():
    member = {'name': '肖志成', 'sid': '20230313119', 'github': 'xzc100',
              'partner': '陈浩浩（chh337，20230313101）', 'role': 'ui'}
    texts = [
        'LinkLab 的界面承担一件事：把规则引擎里看不见的计算过程，变成用户能读懂的页面。宿舍用户不会关心 Proposal 或 Map，'
        '但会关心“为什么我点了运行，主灯从 60% 变成 70%”“为什么空调开了”“哪条规则压掉了另一条”。因此我把页面组织成四个页签：'
        '总览负责输入和结果，规则负责编排，场景负责把一组环境/设备快照存下来，日志负责解释执行链。我的工作集中在 Index.ets：'
        '深色视觉、三环仪表、滑杆、设备卡、规则编辑器、场景卡、日志卡，以及配套的 3 条界面契约测试和 Previewer 录屏。',

        '页面部分完成了主题三要求的完整操作闭环。用户可以在场景页载入“夏夜闷热”，在总览看到 31/76/60 和四台设备，点击运行后在设备卡上'
        '看到主灯 70%、空调 24°C，顶部出现“命中 3 条规则，按优先级处理 1 处冲突”；日志页按 1–4 显示动作，规则页的暗光开灯带“冲突”标记；'
        '规则编辑器可以新建/编辑规则，校验错误逐条显示；退出重开显示“已恢复上次进度”。证据是六张 Previewer 截图和 108 帧录屏。'
        '尚未完成的是平板/2in1 的断点布局、真机性能和 UI 自动化测试；当前按 360vp 手机宽度设计，Previewer 的系统状态栏没有裁进应用界面。',

        '从页面看，应用像一条状态流水线：手势先改 @State，页面把当前 rules/devices/env 交给接口，接口返回结果后页面替换状态，'
        'ForEach 和 @Builder 再重建卡片。表现层只负责显示和收集输入，不复制条件判断；业务层的 RuleEngine 负责计算，'
        'StateCodec/PreferencesStore 负责把页面快照写到本地。一次“运行”会跨过三条边界：运行按钮调用 runRules，返回的 devices 替换当前数组，'
        'RunLog 插入 logs[0]，随后 persist 把整个 PersistedState 写回。这个分层让我能在页面上只排查“状态有没有换对、key 有没有变”，'
        '而不必在页面里重新实现规则。'
        '图中蓝色是本人负责的页面、状态与验收，绿色是陈浩浩负责的引擎、持久化与接口。',

        '模块表里，总览/规则/场景/日志是四个独立渲染区，但它们共享同一份页面状态；@State 是唯一的页面事实来源，场景卡和日志卡不各自维护副本。'
        '开发中的一次关键衔接是“载入场景”：场景页读取 Scenario.env/devices 后调用 applyScenario，先 cloneDevices，再替换 env/devices/activeScenarioId，'
        '最后 persist。如果直接拿 scenario.devices 赋给 this.devices，用户在总览改动亮度就会污染场景卡里的快照；界面看起来只是“改了一个数值”，'
        '实际上改坏了下一次载入的基线。',

        '我负责 Index.ets 的页面结构、组件拆分、状态替换、复合 key、编辑器交互、场景/日志可视化和预览器验收，另外写了 LinkLabUiContract 下的 '
        '3 条测试：场景快照隔离、场景保存往返、设备状态文案。设计决定主要有三条：第一，所有修改都走“克隆—替换”，不直接改嵌套对象；'
        '第二，ForEach 的 key 包含影响显示的字段，避免引用没变时卡片不刷新；第三，编辑器只暴露设备合法属性，主灯是开关+亮度、空调是开关+温度、'
        '窗帘是开合度、加湿器是开关+档位，减少用户一开始就输入非法动作的机会。',

        '以“夏夜闷热 → 查看日志”为例，页面经历 8 个状态：1）场景页载入，applyScenario 克隆 env/devices 并写 activeScenarioId；'
        '2）总览滑杆显示 31/76/60；3）点击运行，runSimulation 调 runRules；4）返回 devices 替换 @State，不用 push 修改旧数组；'
        '5）RunLog 插入 logs[0]，lastLog 指向它；6）规则页根据 lastLog.conflicts 给规则加“冲突”徽标；7）日志页展开冲突 winner/loser 和 1–4 动作；'
        '8）重启后 loadState 从 Preferences 读回同一份快照。',

        '页面使用的接口比业务接口更“窄”：applyScenario 只接收 Scenario，runSimulation 不接收规则数组，persist 不接受局部字段，'
        'saveRule 只处理编辑器当前草稿。输入不合法时的表现也不同：规则编辑器把 validateRule 的 errors 逐条显示在底部，不关闭弹层；'
        'runSimulation 在规则为空时仍会生成一条无命中日志；persist 失败时顶部保存状态显示“保存失败”，页面继续用内存状态；decode 失败时 loadState 回退 seedState，'
        '并在顶部显示“已创建默认数据”。',

        '这段代码的重点不是样式，而是两个 key 函数和三块卡片的边界。deviceCardKey 把 id、power、brightness、targetTemp、openPercent、level 拼起来，'
        '只要设备状态变化，key 就变化；ruleCardKey 把 enabled、priority、matchMode 和 summary 拼起来，规则启停或改条件后卡片能重建。'
        'DeviceCard 只接收一个 DeviceState，内部用 statusText 与比例条表达状态，不直接读页面其他字段；这样卡片可以单独推理，'
        '也方便在 Previewer 中用截图核对。对应 Git 记录：`53b35c3 feat(ui): build dashboard, rules, scenarios, logs and rule editor` 与 `7a613d1 test(ui): cover scenario snapshot isolation and device status text`。',

        '技术选型集中在 ArkUI V1 能提供什么。页面只有一层 @State，没有引入 ObservedV2；好处是结构简单、Previewer 里行为直观，'
        '代价是浅层观察：直接改数组元素或对象属性不会可靠触发刷新，必须克隆后替换。@Builder 的参数是值传递，ForEach 的 key 不变时即使模型变化'
        '也可能不重建，这直接导致了后面的设备卡问题。深色视觉用线性渐变、Progress Ring、Toggle、Slider、Select 等系统组件组合，减少自绘；'
        'Previewer 可以真实点击、拖滑杆、看 Toast，但它不是真机，系统状态栏是宿主白色，性能也不能代表真机。',

        '我的实验以“页面依赖的数据契约”为单位，而不是以像素为单位。因为 Previewer 里没有稳定的 UI 自动化框架，我把能在逻辑层验证的部分抽成 '
        '3 条 Hypium 用例，再用手工点击和录屏验证渲染与交互。测试数据是默认 4 台设备、3 个场景、1 个空状态；场景快照隔离用夏夜场景的'
        '窗帘 brightness=60，保存往返用新场景 20/40/300，设备文案用主灯关、空调 24°C、窗帘 100%、加湿器 2 档。',

        '3 条界面契约用例全部 Success：scenario_snapshot_isolated 中 loaded[0].brightness=99、原场景仍为 60；scenario_save_round_trip 中'
        '场景数从 3 变 4，名称“测试场景”、env.temperature=20；device_status_text 中主灯“已关闭”、空调“24°C”、窗帘“开合 100%”、'
        '加湿器“2 档”。同一次 Hypium 运行里，LinkLabRuleEngine 的 9 条也全部通过，汇总 12/12；我还把 T02/T04 作为界面回归，'
        '确认双条件规则的窗帘 0% 和光照 80/79 的边界语义在页面标记上没有偏差。',

        '问题是“日志页已经出现 4 个动作，设备卡却还显示已关闭”。我先检查日志里的 actions：主灯 70%、空调 24°C，说明引擎返回的新 devices 是对的；'
        '再看页面渲染，发现 ForEach 的 key 只用了 device.id。设备对象被替换后 id 没变，key 相同，@Builder 继续使用旧参数，'
        '于是卡片停在旧的“已关闭”。这不是数据错，是复用策略错。',

        '运行效果用总览、规则、日志三联图呈现。用户操作顺序是：场景页载入“夏夜闷热”→总览看到三环 31/76/60 和 4 张设备卡→点击运行→'
        '设备卡显示主灯 70%、空调 24°C→日志页看到 4 条动作和 1 条冲突→规则页看到 P7 与 P3 的“冲突”标记→打开编辑器。页面响应包括 Toast、'
        '冲突徽标、日志动作序号、设备在线/待机文案和保存反馈；这些反馈不是装饰，它们把“引擎算完了”翻译成用户能判断的结果。',

        '数据恢复在界面上表现为一次“重启前后对照”。载入夏夜后，场景卡有“当前”标记，总览是 31/76/60，运行后主灯 70%、空调 24°C；'
        '退出 Previewer 再打开，顶部出现“已恢复上次进度”，场景卡仍选中夏夜，设备与日志仍在。页面在 applyScenario、runSimulation、'
        '设备开关、滑杆结束、规则保存/删除后都会 persist；persist 把当前状态整包编码到 Preferences，loadState 在 aboutToAppear 时读回。'
        '若 Preferences 初始化失败，页面提示“本地存储不可用”，但不阻塞本次内存操作。',

        '这次实验让我把“界面”从画布局变成了状态管理问题。最开始我以为只要把数据算对，卡片自然会更新；实际遇到的是 @State 换了数组，'
        '但 ForEach key 没变，@Builder 继续拿旧对象。后来我把 key 当成“渲染输入的一部分”：凡是会影响卡片内容的字段都进入 key，'
        '宁可多重建一次，也不要显示旧状态。另一个收获是测试的层次：3 条契约测试只能证明数据没有串、文案函数正确，不能证明页面真的显示出来；'
        '页面必须靠 Previewer 的真实点击、截图和录屏补证。未来我想学习 @ObservedV2/@Trace、LazyForEach、响应式断点和 UI 自动化测试；'
        '资料仍以本机 ArkUI 组件 d.ts、官方状态管理文档和 DevEco 日志为主。',
    ]
    doc, prompts = report(member, texts)

    base.add_figure_before(base.find_caption(doc, '图2.1'), os.path.join(base.ASSETS, 'architecture_xiao.png'), 13.0)
    base.add_figure_before(base.find_caption(doc, '图3.1'), os.path.join(base.ASSETS, 'flow_ui.png'), 13.0)
    base.add_figure_before(base.find_caption(doc, '图6.1'), os.path.join(base.ASSETS, 'app_triptych.png'), 14.0)
    base.add_figure_before(base.find_caption(doc, '图6.2'), os.path.join(base.ASSETS, 'app_recovery_pair.png'), 11.5)

    index_src = base.read(os.path.join(base.ROOT, 'entry', 'src', 'main', 'ets', 'pages', 'Index.ets'))
    code_after(prompts[7], base.extract(index_src, 'function deviceCardKey', '@Entry') + '\n\n' +
               base.extract(index_src, '  @Builder\n  DeviceCard', '  @Builder\n  RulesPage'))

    # 5.1 实验环境与手工验收
    cur = para_after(prompts[9], '实验环境与数据', bold=True, indent=False)
    cur = para_after(cur, 'DevEco Studio 5.0.13.230、HarmonyOS SDK 5.0.5（API 17）、Previewer 手机分辨率 360×780vp、深色主题；'
                           '自动化入口与陈浩浩使用同一个 entry 测试任务，界面验收按“场景→总览→日志→规则→编辑器→重开”的顺序执行。'
                           '正常输入选夏夜/盛夏，边界输入选光照 80 与 79、设备开关的组合，异常输入选编辑器空名称、优先级 0、损坏 JSON。')
    cur = para_after(cur, '手工验收步骤', bold=True, indent=False)
    cur = para_after(cur, '第一步，在场景页载入“夏夜闷热”，核对总览为 31/76/60；第二步，点击运行，核对主灯 70%、空调 24°C 和顶部“3 条命中/1 处冲突”；'
                           '第三步，切到日志页，核对 4 条动作的序号、前后值和冲突原因；第四步，切到规则页，核对 P7 与 P3 的冲突徽标；'
                           '第五步，把光照改到 80 再运行，确认 P3 不命中、冲突标记消失，改到 79 后标记重新出现；第六步，打开编辑器清空名称并保存，'
                           '确认弹层不关闭且底部出现错误；第七步，退出 Previewer 再打开，确认“已恢复上次进度”。')
    cur = para_after(cur, '每一步都同时记录“操作—页面响应—数据变化”。例如点击运行时，页面响应是 Toast 和设备卡刷新，数据变化是 devices 被新数组替换、'
                           'logs[0] 插入新 RunLog；如果只有 Toast 而卡片不动，就能判断问题在渲染层而不是引擎。')

    # 5.2 测试输出
    cur = para_after(prompts[10], '界面契约输出摘录', bold=True, indent=False)
    code_after(cur, 'LinkLabUiContract\n'
                    '  scenario_snapshot_isolated  Success\n'
                    '  scenario_save_round_trip    Success\n'
                    '  device_status_text          Success')
    cur = para_after(prompts[10], '覆盖率 80.8% 是逻辑层数字，Index.ets 没有计入，所以我不把它当成 UI 覆盖率；UI 的证据来自截图、录屏和上述手工步骤。'
                                    '截图文件为 docs/screenshots/app_triptych.png 与 app_recovery_pair.png，录屏为 docs/media/demo_realtime.gif。')

    # 5.3 问题修复
    cur = para_after(prompts[11], '修复与复验', bold=True, indent=False)
    cur = para_after(cur, '修复把 key 改成 id+power+brightness+targetTemp+openPercent+level 的复合值，规则卡也把 enabled/priority/matchMode/summary 拼进 key。'
                           '修复后的验证很直接：在 Previewer 里重复“载入夏夜→运行”，四张设备卡都刷新；再切换场景和启停规则，卡片也不会残留旧状态。')
    code_after(cur, '// 旧：id 不变 → key 不变\n'
                    'ForEach(this.devices, (device) => {\n'
                    '  DeviceCard(device)\n'
                    '}, (device) => device.id)\n'
                    '// 新：把影响显示的字段拼进 key\n'
                    'ForEach(this.devices, (device) => {\n'
                    '  DeviceCard(device)\n'
                    '}, (device) => deviceCardKey(device))')

    h62 = find_heading(doc, '数据恢复与集成')
    body_before(h62, '场景页与编辑器是界面状态的两个极端：场景页负责把一组快照整体载入，编辑器负责把一条规则拆成条件、动作和优先级。'
                     '图6.1(b) 把两者放在一起，用来说明“读取快照”和“编辑规则”都走克隆—替换，而不是直接修改嵌套对象。')
    figure_block_before(h62, os.path.join(base.ASSETS, 'app_scenario_editor_pair.png'), 11.0, '图6.1(b) 场景与编辑器')

    h63 = find_heading(doc, '个人总结')
    body_before(h63, '自动化用例只覆盖数据契约，页面行为还要靠手工验收和测试记录补证。图6.2(b) 把 3 条 Hypium 用例、'
                     '手工验收项和证据文件路径汇总成一张测试证据卡，便于和正文的测试表对照。')
    figure_block_before(h63, os.path.join(base.ASSETS, 'test_evidence_b.png'), 13.0, '图6.2(b) 界面契约测试与验收证据')

    body_end(doc, '把后续学习方向整理成 ArkUI 与交互的路线图，作为下一阶段的检查表，如下图所示。')
    figure_block_end(doc, os.path.join(base.ASSETS, 'roadmap_ui.png'), 13.0, '图6.3 后续学习路线：ArkUI 与交互')
    body_end(doc, '下一阶段先做 @ObservedV2 的设备卡与日志模型迁移，再补平板断点和 LazyForEach；'
                  '最后用真机做性能与无障碍检查。每次改动继续保留 3 条契约测试，并补一张手工验收截图。')

    out = os.path.join(base.OUT_DIR, '鸿蒙高级应用开发工程师认证-20230313119-肖志成-期末大作业报告.docx')
    doc.save(out)
    return out


if __name__ == '__main__':
    os.makedirs(base.OLD_DIR, exist_ok=True)
    for name in ['鸿蒙高级应用开发工程师认证-20230313101-陈浩浩-期末大作业报告.docx',
                 '鸿蒙高级应用开发工程师认证-20230313119-肖志成-期末大作业报告.docx']:
        old = os.path.join(base.OUT_DIR, name)
        if os.path.exists(old):
            os.replace(old, os.path.join(base.OLD_DIR, name))
    print(report_a())
    print(report_b())
