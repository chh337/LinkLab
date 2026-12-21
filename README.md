# 联动实验室 LinkLab

> 智能宿舍自动化规则编排与模拟演练 App  
> 《鸿蒙高级应用开发工程师认证》期末大作业 · 主题三

LinkLab 是一个面向智能宿舍的“条件 → 设备动作”自动化实验台。用户可以在三类模拟环境数据（温度、湿度、光照）上调节输入，创建带优先级的联动规则，运行规则引擎，观察 4 类设备的状态变化，并在冲突发生时查看按优先级裁决的完整执行链。所有规则、设备、场景、环境数值与执行日志都通过 HarmonyOS Preferences 持久化，退出进程后重新打开即可恢复。

| 项目 | 内容 |
| --- | --- |
| 应用名称 | 联动实验室 LinkLab |
| 选题 | 主题三：联动实验室——智能宿舍自动化规则编排 App |
| Bundle Name | `com.linklab.smartdorm` |
| 开发环境 | DevEco Studio 5.0.13.230 / HarmonyOS SDK 5.0.5（API 17） |
| 技术栈 | ArkTS、ArkUI（Stage 模型）、Preferences、Hypium、Node.js 逻辑测试 |
| 仓库 | `https://github.com/chh337/LinkLab` |
| 成员 | 陈浩浩（chh337，20230313101）、肖志成（xzc100，20230313119） |

## 1. 功能一览

- **环境模拟**：温度 10–38°C、湿度 20–90%、光照 0–2000 lux 三路滑杆与环形仪表。
- **4 类设备**：主灯（开关/亮度）、空调（开关/设定温度）、窗帘（开合度）、加湿器（开关/档位）。
- **规则编排**：新增、编辑、启停、删除规则；每条规则支持 1–3 个条件、1–4 个动作、全部/任一匹配、1–10 优先级。
- **规则引擎**：按优先级排序，实际计算每个条件，生成设备动作提案；同一设备同一属性被多条规则控制时按优先级裁决，并记录冲突双方与原因。
- **执行日志**：记录环境快照、命中规则、冲突裁决、动作执行顺序、设备前后值。
- **场景**：内置夏夜闷热、盛夏午后、冬日清晨 3 组场景；支持把当前环境与设备快照保存为自定义场景并覆盖更新。
- **持久化**：规则、设备、场景、日志、当前环境、当前场景、实时开关统一保存到 Preferences；启动时自动恢复。
- **实时联动**：打开“实时”开关后，拖动环境滑杆结束时会自动运行一次规则引擎。
- **反馈**：冲突标记、保存状态、Toast、空状态、校验错误提示。

## 2. 开发环境与运行

### 2.1 环境

- DevEco Studio 5.0.13.230
- HarmonyOS SDK 5.0.5（API 17）
- Node.js 18.20.1（DevEco 自带）
- 无需服务器、无需真实硬件；环境与设备均为本地 Mock 数据

### 2.2 运行

1. 用 DevEco Studio 打开本仓库根目录。
2. 等待 Sync 完成；如依赖未安装，在项目根目录执行 `ohpm install`。
3. 打开 `entry/src/main/ets/pages/Index.ets`。
4. 点击右侧 **预览器**，或连接 HarmonyOS 设备/模拟器后运行 `entry`。
5. 首次启动会写入默认 5 条规则、4 台设备、3 组场景。

命令行构建 HAP：

```powershell
$env:NODE_HOME = 'C:\Program Files\Huawei\DevEco Studio\tools\node'
$env:DEVECO_SDK_HOME = 'C:\Program Files\Huawei\DevEco Studio\sdk'
$env:JAVA_HOME = 'C:\Program Files\Huawei\DevEco Studio\jbr'
& "$env:NODE_HOME\node.exe" `
  'C:\Program Files\Huawei\DevEco Studio\tools\hvigor\bin\hvigorw.js' `
  --mode module -p product=default assembleHap --no-daemon
```

产物：`entry/build/default/outputs/default/entry-default-unsigned.hap`。预览/真机运行需在 DevEco 中配置签名。

## 3. 项目结构

```text
LinkLab/
├─ AppScope/                         # 应用级配置与图标
├─ entry/
│  ├─ src/main/ets/
│  │  ├─ model/Models.ets            # 领域模型、枚举、元数据、持久化快照
│  │  ├─ model/Defaults.ets          # 4 设备、5 规则、3 场景的种子数据
│  │  ├─ logic/RuleEngine.ets        # 条件求值、冲突裁决、动作执行、校验
│  │  ├─ logic/StateCodec.ets        # JSON 编解码、容错、迁移
│  │  ├─ data/PreferencesStore.ets   # Preferences 读写
│  │  ├─ pages/Index.ets             # 四个页签 + 规则编辑器 + 弹层
│  │  └─ entryability/EntryAbility.ets
│  ├─ src/test/                      # Hypium 本地单元测试（9 条）
│  └─ build-profile.json5
├─ tests/                            # 与 ArkTS 同源的 TS 逻辑测试（12 条）
├─ docs/                             # 需求、架构图、截图、录屏、测试证据
├─ libs/hypium-1.0.21.har            # 本地内置 Hypium，离线可测
├─ oh-package.json5
└─ README.md
```

## 4. 规则引擎设计

### 4.1 规则结构

```ts
AutomationRule {
  id: string; name: string; enabled: boolean; priority: number;
  matchMode: 'all' | 'any';
  conditions: Condition[];   // metric / op / value
  actions: RuleAction[];     // deviceId / property / value
}
```

### 4.2 执行顺序

1. 过滤停用规则，按 `priority` 降序、`id` 升序稳定排序。
2. 对每条规则实际计算条件（`>`、`≥`、`<`、`≤`），`all` 要求全部成立，`any` 任一成立。
3. 命中规则展开为动作提案，按 `deviceId + property` 分组。
4. 同一属性出现不同目标值时判定冲突；高优先级提案胜出，同级按排序后的规则顺序胜出。
5. 在设备副本上按顺序执行动作，所有值 clamp 到属性范围。
6. 生成 `RunLog`：环境快照、命中规则、冲突详情、动作顺序、前后值。

### 4.3 默认规则与冲突演示

| 优先级 | 规则 | 条件 | 动作 |
| --- | --- | --- | --- |
| P9 | 高温制冷 | 温度 > 28°C | 空调开、24°C |
| P8 | 强光遮阳 | 温度 ≥ 30°C **且** 光照 ≥ 600 lux | 窗帘开合度 0% |
| P7 | 暗光开灯 | 光照 < 300 lux | 主灯开、亮度 70% |
| P5 | 干燥加湿 | 湿度 < 40% | 加湿器开、2 档 |
| P3 | 深夜柔光 | 光照 < 80 lux | 主灯亮度 20% |

“夏夜闷热”（31°C / 76% / 60 lux）会同时命中 P9、P7、P3；P7 与 P3 争抢主灯亮度，P7 以优先级 7 胜出，P3 的 20% 被记录为 loser。该场景用于演示冲突发现与裁决。

## 5. 持久化

- 存储：`@kit.ArkData` 的 `preferences`，文件名 `linklab_store`，键 `linklab_state_v1`。
- 快照：`version / rules / devices / scenarios / logs / env / activeScenarioId / autoRun`。
- 写入时机：规则增删改、设备开关、环境滑杆结束、运行演练、场景载入/保存、日志清空、实时开关。
- 容错：JSON 损坏返回 `null` 并回退种子数据；缺少 `env` 时按当前场景环境迁移；场景少于 2 组时补默认场景；日志最多保留 50 条。
- 恢复验证：DevEco 预览器退出重开后，顶部显示“已恢复上次进度”，环境 31/76/60、主灯 70%、空调 24°C 以及上次执行链均恢复。

## 6. 测试

### 6.1 自动化测试统计

| 套件 | 命令 | 结果 |
| --- | --- | --- |
| Hypium 本地单元测试 | `hvigorw --mode module -p module=entry@default -p product=default test` | **12/12 通过**，0 失败 |
| Node 逻辑测试 | `node --test tests/linklab.test.js` | **12/12 通过**，0 失败 |
| 覆盖率（Hypium） | `entry/.test/.../coverageReport.json` | 行 80.8%、函数 75.6%、分支 62.9% |

Hypium 覆盖：正常夏夜联动、双条件规则、温度边界、光照边界、ANY 模式、非法规则校验、持久化往返、损坏 JSON、动作限幅，以及场景快照隔离、场景保存恢复、设备状态文案 3 条界面契约测试。  
Node 覆盖：在引擎用例基础上增加同级冲突裁决、越界阈值、无规则命中、设备属性限幅等，正常/边界/异常三类齐全。

测试证据：

- `docs/test-evidence/hypium_test_result.txt`
- `docs/test-evidence/node_test_result.txt`
- `docs/test-evidence/coverage-summary.txt`

### 6.2 手工验收路径

1. 总览 → 场景 → 载入“夏夜闷热” → 运行演练。
2. 观察主灯 70%、空调 24°C，总览出现“命中 3 条规则，按优先级处理 1 处冲突”。
3. 日志页查看冲突双方、胜出规则、4 个动作的顺序与前后值。
4. 规则页看到 P7 的“冲突”标记；进入编辑修改优先级/条件并保存。
5. 保存自定义场景，退出预览器/应用进程后重开，确认规则、设备、场景、日志、环境恢复。

## 7. 截图与录屏

| 总览（持久化恢复） | 规则 | 场景 |
| --- | --- | --- |
| ![总览](docs/screenshots/app_dashboard.png) | ![规则](docs/screenshots/app_rules.png) | ![场景](docs/screenshots/app_scenarios.png) |

| 执行日志（冲突裁决） | 规则编辑器 |
| --- | --- |
| ![日志](docs/screenshots/app_logs.png) | ![编辑器](docs/screenshots/app_editor.png) |

持续操作录屏：[docs/media/demo_realtime.gif](docs/media/demo_realtime.gif)（480×982，108 帧，约 19 秒，含进度条）。  
真实录屏（3 分 40 秒，模拟器连续录制，无片头包装、无字幕叠层、无背景音乐；含三次场景演练、规则编辑校验、强制停止重开与数据恢复）：[docs/media/LinkLab-demo-3m40s.mp4](docs/media/LinkLab-demo-3m40s.mp4)。  
完整执行链近景：[docs/screenshots/app_conflict_detail.png](docs/screenshots/app_conflict_detail.png)。

## 8. 成员分工

| 成员 | GitHub | 主要模块 | 主要提交 |
| --- | --- | --- | --- |
| 陈浩浩 | chh337 | 领域模型、RuleEngine、冲突裁决、RuleValidator、StateCodec、PreferencesStore、Hypium/Node 测试、集成与构建 | `feat(model)`、`feat(engine)`、`feat(persistence)`、`test(core)` |
| 肖志成 | xzc100 | 总览/规则/场景/日志页面、规则编辑器、设备卡片、场景与日志可视化、截图与演示录屏、交互走查、3 条界面契约测试 | `feat(ui)`、`feat(scenario)`、`feat(demo)`、`fix(ui)` |

双方共同约定 `Models.ets` 数据结构与 `RuleEngine`/`StateCodec` 接口；界面只通过 `runRules`、`validateRule`、`StateCodec`、`PreferencesStore` 访问业务与数据层。

## 9. 已知限制

- 预览器中的系统状态栏为白色，这是 DevEco Previewer 的宿主行为；应用内容区按深色主题渲染。
- 规则引擎为确定性单步执行，不模拟设备通信延迟、离线或真实硬件故障。
- 冲突裁决只覆盖“同一设备同一属性”的直接控制冲突；不处理跨属性因果冲突。
- 日志最多保留 50 条，超出后淘汰最旧记录。
