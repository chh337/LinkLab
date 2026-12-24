# -*- coding: utf-8 -*-
"""Rewrite the two reports in a more personal, concrete voice while keeping all evidence."""
import os
import sys
sys.path.insert(0, r'D:\Users\haohao\Documents\deepseek-harness\default-workspace')
import build_template_reports_v2 as v2
from docx.shared import Pt
base = v2.base
def report_a():
    member = {'name': '陈浩浩', 'sid': '20230313101', 'github': 'chh337',
              'partner': '肖志成（xzc100，20230313119）', 'role': 'engine'}
    texts = [
        '做这个题目之前，我一直在想宿舍里的规则为什么总是各管各的。空调温度到了，灯还亮着；窗帘关上了，加湿器又不知道开。后来和肖志成商量，干脆把“温度、湿度、光照变了以后设备该怎么动”做成一张张可编辑的规则，让它们在同一份环境快照里排队执行。LinkLab 就是按这个想法做出来的。用户先从场景页挑一个环境，再回总览看仪表，点运行，看哪些规则命中、哪些设备被改、哪条规则压了哪条规则；结果留在日志里，下次打开还能接着看。',
        '题目要求的四类设备、三项环境数据、五条规则和三组场景都做了。规则可以新建、修改、启停、删除，场景可以载入、另存、覆盖。交互上最直观的是夏夜场景：31/76/60 一载入，点运行，页面给出 3 条命中、1 处冲突、4 个动作。为了确认这不是页面上凑出来的数字，我后来用 Hypium 把这组输入固定成断言，又用 Node 版本对了一遍。没做的是真实硬件、云端同步和传感器接入；现在的环境和设备都在本地模拟，规则执行也只算一步，不会等设备网络延迟。',
        '我画架构图时没有按“前端/后端”来分，而是按数据怎么走来分了四段。页面把环境、设备和规则交出来；RuleEngine 在数组副本上算结果；结果一边变成新的设备数组，一边写进 RunLog；StateCodec 和 PreferencesStore 再把整个快照编码后存起来。这样分有个好处：即使不开页面，我也能直接用 Node 调 runRules 看它算什么。调用顺序大概是：滑杆值进 EnvState，runRules 返回 devices/log，页面替换 devices、往 logs 头部塞新日志，最后 persist 走 StateCodec.encode。图中绿色是我负责的引擎、持久化和测试，蓝色是肖志成的页面与演示。',
        '模块表里我把“计算内核”和“存储边界”分开了。Models.ets 只放类型和字段，Defaults.ets 提供能复现的初始数据；RuleEngine.ets 不碰 Context，也不读写 JSON；StateCodec 只做对象和字符串之间的转换；PreferencesStore 才真正接触 Preferences。页面那边会调 runRules、validateRule、sortRules 和 PreferencesStore，StateCodec 的编解码是在 PreferencesStore 里面用的。拿夏夜场景对数：默认 5 条规则里，P9 命中后给出两个空调动作，P7 给出两个主灯动作，P3 只有一个亮度动作，一共享到 5 个提案（我一开始按 6 个记，后来对着日志数才发现 P3 只有一个动作）；P7 和 P3 都想要主灯亮度，分组后只有一条冲突记录；最后执行了 4 个动作。冲突没有被当成异常抛出来，而是留在 RunLog 里让页面显示。',
        '后端这块主要是我在做：模型、默认数据、规则求值、冲突裁决、校验、状态编解码和 PreferencesStore，还有 Hypium/Node 测试。界面是肖志成写的，我们事先把接口对过，他不需要知道冲突怎么分组，我也不用去改 UI。有几件事我后来觉得做得比较值。runRules 不改入参，设备都在 clone 上动；排序和裁决分开，排序之后组里第一条就是 winner，同优先级再看 id；PersistedState 里补了 env 字段，不然用户调过的环境重启后会变回场景默认值。对应代码在 model、logic、data 三个目录。',
        '规则执行这块，我最后写成了很直白的流水线，中间其实返工过。先把停用的规则过滤掉，再按 priority 从高到低排，同优先级按 id 升序；然后一条条算条件，ALL 看命中数是否等于条件数，ANY 看有没有至少一个成立；命中的规则把动作展开成 Proposal，并记下原始顺序；接着用 deviceId::property 当 Map 的 key 分组；同组只有目标值不一样时才生成冲突，组里第一条胜出；最后遍历提案，只执行 winner，setProperty 负责把值 clamp 到属性范围，顺带记 before/after 和动作序号。空条件会直接返回 false，未知设备跳过，越界值被截断，无命中时 matchedRules 为空。这些边界在测试里都单独写过。',
        '几个主要函数加一个存储入口，分工其实很清楚。保存规则时，编辑器先调 validateRule，拿到 errors 数组；有错就留在弹层里，不让写。点运行时调 runRules，拿到新的 devices、RunLog 和 changed。每次状态要落盘前，页面把数据组装成 PersistedState，交给 PreferencesStore.save；启动时反过来，先 load，再 decode。ruleMatches 和 sortRules 是引擎内部函数，测试直接调，不经过页面。输入不对时，validateRule 不会抛异常，它把错误逐条返回；decode 遇到空串、坏 JSON、缺少 rules/devices 的 JSON 都返回 null；PreferencesStore 初始化失败时 save 返回 false，页面会把它显示成“保存失败”，但内存里的状态还在。',
        '4.1 这一段我只贴了 ruleMatches 和 resolveConflicts 的代码。前者回答“这条规则到底中没中”，后者回答“同一个设备属性被几条规则同时改时谁算数”。两个地方容易写错：空条件如果没有单独判断，ALL 模式很可能被算成命中；冲突如果只要同组长度大于 1 就记，两个规则碰巧给出同一个值时也会多出一条无意义的日志。我在这两处都加了判断，前面是 conditions.length === 0 直接 false，后面是只有目标值不同才 push ConflictLoser。胜出者不用再比一次，因为 proposals 已经按排序后的规则生成了，组内第一个就是优先级最高、id 最小的那条。对应提交是 6a43531 和 7460316。',
        'ArkTS 的静态类型在这个项目里确实帮了忙。Metric、CompareOp、DeviceProperty 都是枚举，动作里属性名写错时编译阶段就会报；Map<string, Proposal[]> 至少让我不用写三层嵌套循环去分组。另一个选择是纯函数加 clone，代价是每次运行都复制 4 个设备对象，收益是原数组不会被悄悄改掉，测试可以直接对返回值断言。Preferences 的短板也很明显：没有事务、没有条件查询、没有跨设备同步，整块 JSON 读写，日志我只留了 50 条。当时选它，是因为这个应用启动就要读，数据量也不大，Stage 模型下拿 Context 不麻烦；真要做多用户或者历史统计，还是得换 RDB。',
        '测试我分了两层来做。第一层是 DevEco 里的 Hypium，入口是 entry 模块的测试任务，LinkLabRuleEngine 里的 9 条用例都调公开函数；环境用 new EnvState 构造，规则用 createDefaultRules，时间戳固定成常量。第二层是 Node，把 Models/Defaults/RuleEngine/StateCodec 用 tsc 编成 CommonJS，再用 node --test tests/linklab.test.js 跑同一批输入。这么做主要是因为我一开始只在 Hypium 里看，后来担心 ArkTS 编译后的行为和 TS 那份有差异，就补了 Node 版本。',
        '最后 Hypium 汇总为 Tests run: 12, Failure: 0, Error: 0, Pass: 12, Ignore: 0；其中 9 条是我写的引擎用例，另外 3 条是肖志成的界面契约用例。Node 那边 tests 12、pass 12、fail 0，耗时 85.9 ms。coverageReport.json 里行覆盖 515/637=80.8%，函数 59/78=75.6%，分支 122/194=62.9%。这个覆盖率没有把 Index.ets 的渲染算进去，所以我没把它当成整个应用的行覆盖，只把它当作引擎、校验和编解码这一块的密度。',
        'env 丢字段这个问题，是在改完环境再重启时发现的。最早的 PersistedState 只有 rules/devices/scenarios/logs，没有 env。用户在总览把环境从 31/76/60 改成 33/50/900 并运行，设备、日志都存了，重启后环境却回到场景里的 31/76/60。Node 的 persistence_round_trip 用例先把这个差异暴露出来：我断言 decode 后的 env.temperature 是 33，实际拿到 31。查的时候我先看了 RunLog.env，确认引擎记录的是 33，又回头看 StateCodec 的字段列表，才发现根对象根本没有 env，decode 只能用 activeScenarioId 去找场景默认环境。',
        '模拟器里跑夏夜场景时，最先看到的是主灯亮度从 60% 变成 70%，空调从关闭变成 24°C。再点开日志，P9、P7、P3 三条命中都在，冲突卡片写着“暗光开灯 优先级 7 高于 深夜柔光 的 3；暗光开灯胜出，压制 深夜柔光(20%)”。这一块我后来专门截了冲突详情，因为只看设备卡片看不出 P3 被压掉的过程。',
        '持久化触发点我数了一下，规则保存/启停/删除、设备开关、滑杆结束、场景载入、运行演练、清空日志、实时开关都会走 persist。persist 里先 snapshot 出 PersistedState，再由 StateCodec.encode 转字符串，交给 PreferencesStore.save。启动时 loadState 先 PreferencesStore.load，拿到对象后直接赋给页面状态；日志只留 50 条，场景不足两组会补默认，旧数据没有 env 时按当前场景补。',
        '这次做下来，我印象最深的不是规则怎么算，而是“中间状态”到底该不该存。像 Proposal 这种东西，只在 runRules 里活一下，没必要进快照；但 env 看起来很像是可以从当前场景推出来的，用户手动调过以后就不再等于场景了，必须单独存。还有个收获是排序和裁决分开：排序只负责顺序，裁决只看组内第一条，两个逻辑分开以后，测试好写很多。',
    ]
    doc, prompts = v2.report(member, texts)
    base.add_figure_before(base.find_caption(doc, '图2.1'), os.path.join(base.ASSETS, 'architecture_chen.png'), 13.0)
    base.add_figure_before(base.find_caption(doc, '图3.1'), os.path.join(base.ASSETS, 'flow_simple.png'), 13.0)
    base.add_figure_before(base.find_caption(doc, '图6.1'), os.path.join(base.ASSETS, 'app_conflict_focus.png'), 8.6)
    base.add_figure_before(base.find_caption(doc, '图6.2'), os.path.join(base.ASSETS, 'app_recovery_focus.png'), 6.0)
    rule_src = base.read(os.path.join(base.ROOT, 'entry', 'src', 'main', 'ets', 'logic', 'RuleEngine.ets'))
    v2.code_after(prompts[7], base.extract(rule_src, 'export function ruleMatches', 'export function sortRules') + '\n\n' +
                  base.extract(rule_src, 'function resolveConflicts', 'function chooseWinners'))
    cur = v2.para_after(prompts[9], '环境与数据', bold=True, indent=False)
    cur = v2.para_after(cur, 'DevEco Studio 5.0.13.230，HarmonyOS SDK 5.0.5（API 17），Hypium 1.0.21，Node 18。测试不连设备，也不走网络。正常输入用 31/76/60 和 33/50/900；边界看温度 28、28.5 和光照 80、79；异常有空名称、优先级 0、阈值 99、重复动作和坏 JSON。')
    cur = v2.para_after(cur, '步骤与断言', bold=True, indent=False)
    cur = v2.para_after(cur, '先跑 Hypium，再跑 Node；每条只盯一个契约，比如 matchedRules 的长度、conflicts[0].winnerRuleId、devices 的某个字段、actions 的顺序、decode 的 null、validateRule 的错误条数。不看“有没有抛异常”，而看返回的结构和具体数值。')
    v2.code_after(cur, 'hvigorw --mode module -p module=entry@default -p product=default test\nnode --test tests/linklab.test.js')
    cur = v2.para_after(prompts[10], '自动化输出摘录', bold=True, indent=False)
    v2.code_after(cur, 'Tests run: 12, Failure: 0, Error: 0, Pass: 12, Ignore: 0\n# tests 12\n# pass 12\n# fail 0\n# duration_ms 85.9223')
    v2.para_after(prompts[10], '证据文件为 docs/test-evidence/hypium_test_result.txt、node_test_result.txt 和 coverage-summary.txt；hypium_test_result.txt 里能逐条看到 9 条引擎用例和 3 条界面契约用例的 Success，Node 输出是 12 条 TAP 结果。')
    cur = v2.para_after(prompts[11], '根因与修复', bold=True, indent=False)
    cur = v2.para_after(cur, '修复分三处：PersistedState 补 env；StateCodec.encode 时自然带上；decode 先看 parsed.env，有就用，没有才拿当前场景兜底。这样一来新数据能完整往返，旧版本 JSON 也不会直接失败。改完后同一用例的 env.temperature 能过，模拟器上强制停止再启动，顶部是“已恢复上次进度”，31/76/60、主灯 70%、空调 24°C 和日志都在。')
    v2.code_after(cur, '// 旧快照迁移：有 env 就使用实际环境，没有才按活动场景补齐\n'
                    'const env = parsed.env === undefined ? fallbackEnv : decodeEnv(parsed.env);')
    h62 = v2.find_heading(doc, '数据恢复与集成')
    v2.body_before(h62, '规则页和编辑器是运行结果的另一半。规则页里 P7 和 P3 都带“冲突”标记，编辑器把条件、动作和优先级放在同一张表单里。图6.1(b) 是两张实际页面截图，一边看规则列表，一边看新建规则表单；冲突标记不是单独画上去的图标，是 lastLog.conflicts 推出来的状态。')
    v2.figure_block_before(h62, os.path.join(base.ASSETS, 'app_rule_editor_pair.png'), 11.0, '图6.1(b) 规则与编辑器状态')
    h63 = v2.find_heading(doc, '个人总结')
    v2.body_before(h63, '重启之后不光是仪表数字要回来，执行证据也得在。日志页保留着 4 条动作、冲突双方和 note，说明 logs 跟 devices/env 一起进了快照；如果只恢复设备、不恢复日志，用户就不知道这次变化怎么来的。')
    v2.figure_block_before(h63, os.path.join(base.ASSETS, 'app_logs_focus.png'), 7.0, '图6.2(b) 重启后日志仍可查看')
    v2.para_after(prompts[14], 'Preferences 我用下来的感觉是：小、启动即读的数据放这里很省事，API 也直接；但它没有事务、没有复杂查询，整块 JSON 读写，数据多的时候会慢，也不能跨设备同步。查资料时我主要看本机 SDK 的 @ohos.data.preferences.d.ts、ArkUI 组件 d.ts 和 DevEco 的日志，先确认方法签名和边界，再拿 Hypium 写最小断言，不太敢只看博客。后面想学 RDB 的迁移和索引，规则 DSL，以及同属性之外的冲突（比如空调关掉但温度设置还在）；资料会继续以官方文档、relationalStore 的 d.ts 和 Hypium 的测试说明为主。')
    v2.body_end(doc, '把后面想学的东西排成近期、中期、长期三个阶段，当作接下来的检查表。')
    v2.figure_block_end(doc, os.path.join(base.ASSETS, 'roadmap_engine.png'), 13.0, '图6.3 后续学习路线：引擎与数据')
    v2.body_end(doc, '近期先拿 RDB 把 log 拆成可查询表，rules/devices 的 JSON 快照先不动；中期把冲突策略从“优先级高者胜”改成可配置；再往后才考虑多设备和边缘协同。每做一步，我还是用 Hypium 的往返测试和模拟器的恢复测试验收。')
    # replace the closing summary (the prompt[14] paragraph) with a second, more reflective paragraph
    out = os.path.join(base.OUT_DIR, '鸿蒙高级应用开发工程师认证-20230313101-陈浩浩-期末大作业报告.docx')
    doc.save(out)
    return out
def report_b():
    member = {'name': '肖志成', 'sid': '20230313119', 'github': 'xzc100',
              'partner': '陈浩浩（chh337，20230313101）', 'role': 'ui'}
    texts = [
        '我做的主要是页面这一块。规则引擎算得对不对，用户其实看不见；他们看到的是环境仪表、设备卡、规则列表和日志。所以我在 Index.ets 里把页面拆成总览、规则、场景、日志四块，尽量让“点了以后发生了什么”在界面上能找到对应。深色配色、三环仪表、设备卡、规则编辑器都是按这个思路做的；另外补了 3 条界面契约测试，用 Previewer 和模拟器截图、录屏验收。',
        '题目要求的四类设备和三项环境数据都显示在总览里，规则可以新建、编辑、启停、删除，场景可以载入、保存、覆盖。我实际点过的主路径是：场景页载入夏夜闷热，总览显示 31/76/60；点运行，主灯 70%、空调 24°C，顶部出现“命中 3 条规则，按优先级处理 1 处冲突”；日志页四条动作；规则页 P7 和 P3 都带冲突标记；编辑器里能改条件、动作和优先级，空名称保存会被拦住。退出再进，顶部显示“已恢复上次进度”。平板/2in1 的断点和 UI 自动化还没做，当前按 360vp 手机宽度做。',
        '页面这边的数据流比较直：手势改 @State，按钮把当前 rules/devices/env 交给 runRules，返回值再替换 devices、把 RunLog 塞进 logs[0]，最后由 persist 存起来。表现层不判断条件，也不自己算冲突，这些都在规则引擎里。我要盯的其实只有两件事：状态有没有换新、列表 key 有没有跟着变。之前设备卡不刷新，就是 key 没覆盖状态字段。图中蓝色是我负责的页面、状态和验收，绿色是陈浩浩的引擎、持久化和接口。',
        '四个页签各自渲染，但共用一份页面状态。场景卡和日志卡不会自己去复制一份数组，而是都读 this.scenarios/this.logs。载入场景时我调用 applyScenario，先把 env 和 devices clone 出来，再替换 activeScenarioId，最后 persist；如果直接拿 scenario.devices 赋给 this.devices，用户在总览改一次亮度，场景里的快照就跟着变了。这个坑我在测试里用 scenario_snapshot_isolated 固定住：原场景 60，副本改成 99，原场景还是 60。',
        '我负责 Index.ets 的页面结构、组件拆分、状态替换、规则编辑器、场景和日志可视化，以及 Previewer 验收。几个决定：改状态一律 clone 后替换，不直接改嵌套对象；ForEach 的 key 带上会影响显示的字段；编辑器只给设备合法属性，主灯是开关和亮度，空调是开关和温度，窗帘是开合度，加湿器是开关和档位。',
        '拿夏夜闷热走一遍：场景页载入后 applyScenario 把 env/devices 克隆出来，activeScenarioId 改成 scene_summer_night；总览的滑杆显示 31/76/60；点运行调用 runSimulation，runRules 返回 devices/log；页面用 result.devices 整体替换 @State，把 log 插到 logs[0]；规则页看 lastLog.conflicts 给 P7/P3 标记；日志页展开 1–4 动作；最后重启，loadState 从 Preferences 读回同一份快照。中间任何一步如果直接改数组元素，ForEach 的 key 不变，卡片就可能停在旧值。',
        '页面用的接口比分给业务的接口更窄。applyScenario 只收 Scenario，runSimulation 不收规则数组，persist 不让传局部字段，saveRule 只处理编辑器里的草稿。错误处理也分开：编辑器有错就显示在底部、弹层不关；没有规则命中时 runSimulation 仍会生成一条无命中日志；Preferences 不可用时顶部保存状态显示“保存失败”，内存状态继续用；decode 失败时 loadState 回退 seedState，并显示“已创建默认数据”。',
        '4.1 我贴了 deviceCardKey、ruleCardKey 和 DeviceCard 的代码。原来设备卡只按 device.id 做 key，运行后 devices 换了、但 id 没变，@Builder 就继续拿旧参数，日志已经四条动作，卡片还写着“已关闭”。把 key 改成 id、power、brightness、targetTemp、openPercent、level 拼起来以后，卡片才会刷新；规则卡也一样，把 enabled、priority、matchMode、summary 拼进去。对应提交是 53b35c3 和 7a613d1。',
        '页面全用 ArkUI V1，@State 管页面状态，@Builder 拆区块，ForEach 渲染列表。好处是 Previewer 里点击、拖动、Toast 都能直接看到；坏处是观察是浅层的，数组元素或对象属性直接改不一定触发刷新，必须克隆后替换。@Builder 的参数是值传递，key 不变时模型变了也可能不重建，这就是之前设备卡的毛病。深色主题用了 linearGradient、Progress Ring、Toggle、Slider、Select 这些现成组件，没自己画太多东西。Previewer 不是真机，系统状态栏是宿主白色，性能也不能代替真机。',
        '我这边的测试主要盯“页面依赖的数据契约”，不做像素级 UI 自动化。3 条 Hypium 用例是：scene_snapshot_isolated 验证克隆后改副本不污染原场景；scenario_save_round_trip 验证新增场景开/关后数量、名称、环境都在；device_status_text 验证主灯关、空调 24°C、窗帘 100%、加湿器 2 档时的文案。剩下的靠 Previewer 手工点：载入、运行、看日志、改规则、重启。',
        '3 条契约用例都 Success：scene_snapshot_isolated 里 loaded[0].brightness=99、原 scenario 还是 60；scenario_save_round_trip 里场景数从 3 变 4，名称“测试场景”、env 温度 20；device_status_text 里主灯“已关闭”、空调“24°C”、窗帘“开合 100%”、加湿器“2 档”。同一次 Hypium 运行里 LinkLabRuleEngine 的 9 条也过了，总共 12/12。光照 80/79 和双条件 P8 我拿 T02/T04 做了回归，和手工看到的页面标记对得上。第一次跑 12 条时，device_status_text 其实挂过一次：我本来直接把空调、加湿器关着就断言会显示 24°C 和 2 档，结果 statusText 返回的是“已关闭”。后来把 power 先置 true 再设属性，断言才过。这个错不在 statusText，是我把状态前置条件写漏了。',
        '日志已经更新、设备卡还显示已关闭，这个问题我查了挺久。先看日志 actions，主灯 70%、空调 24°C 都对，说明 runRules 返回的 devices 没问题；再看页面，ForEach 的 key 只用了 device.id。数组换了、id 没变，key 相同，@Builder 拿到旧对象，所以卡片不动。',
        '运行效果我用总览/规则/日志三联图展示。场景页载入夏夜，总览三环 31/76/60、四张设备卡；点运行，主灯 70%、空调 24°C；日志页 4 条动作和 1 条冲突；规则页 P7 和 P3 的冲突标记；编辑器可以打开。Toast、冲突徽标、动作序号、保存状态这些都是页面反馈，不是装饰，用户能据此判断引擎算完没有。',
        '重启前后的对比最能说明问题。载入夏夜后总览 31/76/60，运行后主灯 70%、空调 24°C；退出 Previewer 再打开，顶部出现“已恢复上次进度”，场景卡还选中夏夜，日志还在。applyScenario、runSimulation、设备开关、滑杆结束、规则保存/删除后都会 persist；persist 把当前状态整包编码进 Preferences，loadState 在 aboutToAppear 时读回。Preferences 初始化失败时提示“本地存储不可用”，但这次内存操作还能继续。',
        '这次页面部分给我的教训是：界面不是把数据画上去就完了，状态怎么换、key 怎么设计都会影响用户看到的东西。原来我以为 runRules 返回新数组，卡片自然会更新；实际卡在 ForEach 的 key 没变。后来我把 key 当成渲染输入的一部分，凡是会影响卡片内容的字段都放进去，宁可多重建几次，也不要显示旧状态。3 条契约测试只能说明数据没串、文案函数正确，不能证明页面真的显示出来；页面还得靠 Previewer 点击、截图和录屏。',
    ]
    doc, prompts = v2.report(member, texts)
    base.add_figure_before(base.find_caption(doc, '图2.1'), os.path.join(base.ASSETS, 'architecture_xiao.png'), 13.0)
    base.add_figure_before(base.find_caption(doc, '图3.1'), os.path.join(base.ASSETS, 'flow_ui.png'), 13.0)
    base.add_figure_before(base.find_caption(doc, '图6.1'), os.path.join(base.ASSETS, 'app_triptych.png'), 14.0)
    base.add_figure_before(base.find_caption(doc, '图6.2'), os.path.join(base.ASSETS, 'app_recovery_pair.png'), 11.5)
    index_src = base.read(os.path.join(base.ROOT, 'entry', 'src', 'main', 'ets', 'pages', 'Index.ets'))
    v2.code_after(prompts[7], base.extract(index_src, 'function deviceCardKey', '@Entry') + '\n\n' +
                  base.extract(index_src, '  @Builder\n  DeviceCard', '  @Builder\n  RulesPage'))
    cur = v2.para_after(prompts[9], '环境与数据', bold=True, indent=False)
    cur = v2.para_after(cur, 'DevEco Studio 5.0.13.230、SDK 5.0.5（API 17）、Previewer 360×780vp、深色主题；自动化入口和引擎测试共用 entry 的测试任务。数据用默认四台设备、三组场景；场景隔离看夏夜场景窗帘原值，保存往来看新场景 20/40/300，设备文案看主灯/空调/窗帘/加湿器四种情况。')
    cur = v2.para_after(cur, '手工验收步骤', bold=True, indent=False)
    cur = v2.para_after(cur, '先载入夏夜看 31/76/60；点运行看主灯 70%、空调 24°C 和顶部 3 条命中/1 处冲突；日志页看 4 条动作和冲突原因；规则页看 P7、P3 冲突标记；把光照改到 80 再运行，确认 P3 不命中、冲突标记消失，改回 79 后标记又出现；编辑器空名称保存，看弹层是否不关、底部是否出错误；最后退出重开看“已恢复上次进度”。')
    cur = v2.para_after(prompts[10], '界面契约输出摘录', bold=True, indent=False)
    v2.code_after(cur, 'LinkLabUiContract\n'
                       '  scenario_snapshot_isolated  Success\n'
                       '  scenario_save_round_trip    Success\n'
                       '  device_status_text          Success')
    v2.para_after(prompts[10], '覆盖率 80.8% 是逻辑层的，Index.ets 不计入，所以没把它当成 UI 覆盖率；UI 的证据是截图、录屏和手工步骤。截图在 docs/screenshots，录屏在 docs/media。')
    cur = v2.para_after(prompts[11], '修复与复验', bold=True, indent=False)
    cur = v2.para_after(cur, 'deviceCardKey 拼上 id、power、brightness、targetTemp、openPercent、level；ruleCardKey 也加上 enabled、priority、matchMode、summary。改完在 Previewer 里重复“载入夏夜→运行”，四张设备卡都会刷新；切场景、启停规则也不再残留旧状态。')
    v2.code_after(cur, '// 旧：id 不变 → key 不变\n'
                    'ForEach(this.devices, (device) => {\n'
                    '  DeviceCard(device)\n'
                    '}, (device) => device.id)\n'
                    '// 新：把影响显示的字段拼进 key\n'
                    'ForEach(this.devices, (device) => {\n'
                    '  DeviceCard(device)\n'
                    '}, (device) => deviceCardKey(device))')
    h62 = v2.find_heading(doc, '数据恢复与集成')
    v2.body_before(h62, '场景页和编辑器是界面状态的两个极端。场景页一次把一组快照整体读进来，编辑器把一条规则拆成条件、动作和优先级。图6.1(b) 把两者放在一起，用来说明“读取快照”和“编辑规则”都走克隆后替换，不是直接改嵌套对象。')
    v2.figure_block_before(h62, os.path.join(base.ASSETS, 'app_scenario_editor_pair.png'), 11.0, '图6.1(b) 场景与编辑器')
    h63 = v2.find_heading(doc, '个人总结')
    v2.body_before(h63, '自动化用例只能证明数据没串、文案函数正确，页面行为还得靠手工验收和测试记录补。图6.2(b) 把 3 条 Hypium 用例、手工验收项和证据文件路径放在一张图里，方便和正文的测试表对照。')
    v2.figure_block_before(h63, os.path.join(base.ASSETS, 'test_evidence_b.png'), 13.0, '图6.2(b) 界面契约测试与验收证据')
    v2.para_after(prompts[14], 'ArkUI V1 我用下来的感觉是：@State 和 @Builder 写页面很快，Previewer 也方便；但浅层观察、@Builder 值传递、ForEach key 这些地方要注意，不能按 React 那种思维直接改对象。查资料时我看本机 ArkUI 组件 d.ts、官方状态管理文档和 DevEco 日志，再用 Previewer 实际点。后面想学 @ObservedV2/@Trace、LazyForEach、响应式断点和 UI 自动化测试，资料以 ArkUI 状态管理文档、DevEco ArkUI Inspector 和 Hypium 为主。')
    v2.body_end(doc, '把后面想学的 ArkUI 内容排成近期、中期、长期三个阶段，当作下一阶段的检查表。')
    v2.figure_block_end(doc, os.path.join(base.ASSETS, 'roadmap_ui.png'), 13.0, '图6.3 后续学习路线：ArkUI 与交互')
    v2.body_end(doc, '近期先做 @ObservedV2 的设备卡与日志模型迁移，再补平板断点和 LazyForEach；最后用真机做性能与无障碍检查。每次改动继续保留 3 条契约测试，并补一张手工验收截图。')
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
