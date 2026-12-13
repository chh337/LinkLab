import { common } from '@kit.AbilityKit';

import {
  ActionRecord,
  AutomationRule,
  CompareOp,
  Condition,
  ConflictRecord,
  DeviceProperty,
  DeviceState,
  DeviceType,
  EnvState,
  MatchMode,
  MatchedRule,
  Metric,
  METRICS,
  MetricMeta,
  PROPERTIES,
  PropertyMeta,
  PersistedState,
  RuleAction,
  RunLog,
  Scenario,
  clamp,
  deviceName,
  metricMeta,
  opLabel,
  propertyLabel,
  propertyMeta
} from '../model/Models';
import {
  cloneDevices,
  createDefaultDevices,
  defaultEnv
} from '../model/Defaults';
import {
  actionSummary,
  formatPropertyValue,
  runRules,
  sortRules,
  validateRule
} from '../logic/RuleEngine';
import { seedState } from '../logic/StateCodec';
import { PreferencesStore } from '../data/PreferencesStore';

const BG = '#060B14';
const SURFACE = '#0E192A';
const CARD = '#121F33';
const CARD_HI = '#172842';
const BORDER = '#22344F';
const TEXT = '#F2F7FF';
const MUTED = '#8EA4C0';
const DIM = '#5F7694';
const ACCENT = '#39E1C3';
const AMBER = '#FFB86B';
const BLUE = '#62D0FF';
const RED = '#FF6B7A';
const GREEN = '#6BE39A';
const PURPLE = '#B79CFF';

function pad2(value: number): string {
  return value < 10 ? `0${value}` : `${value}`;
}

function formatTime(timestamp: number): string {
  const date = new Date(timestamp);
  return `${pad2(date.getMonth() + 1)}-${pad2(date.getDate())} ${pad2(date.getHours())}:${pad2(date.getMinutes())}:` +
    `${pad2(date.getSeconds())}`;
}

function deviceTypeName(type: DeviceType): string {
  if (type === DeviceType.LIGHT) {
    return '灯光';
  }
  if (type === DeviceType.AC) {
    return '温控';
  }
  if (type === DeviceType.CURTAIN) {
    return '遮阳';
  }
  return '湿度';
}

function deviceIcon(type: DeviceType): string {
  if (type === DeviceType.LIGHT) {
    return 'L';
  }
  if (type === DeviceType.AC) {
    return 'AC';
  }
  if (type === DeviceType.CURTAIN) {
    return 'C';
  }
  return 'H';
}

function deviceAccent(type: DeviceType): string {
  if (type === DeviceType.LIGHT) {
    return AMBER;
  }
  if (type === DeviceType.AC) {
    return BLUE;
  }
  if (type === DeviceType.CURTAIN) {
    return PURPLE;
  }
  return GREEN;
}

function scenarioAccent(index: number): string {
  if (index % 3 === 0) {
    return AMBER;
  }
  if (index % 3 === 1) {
    return BLUE;
  }
  return PURPLE;
}

function emptyLog(): RunLog {
  return new RunLog('', 0, '', new EnvState(0, 0, 0), [], [], [], '');
}

function emptyRule(): AutomationRule {
  return new AutomationRule('', '', true, 5, MatchMode.ALL, [], []);
}

function metricIndex(metric: Metric): number {
  for (let i = 0; i < METRICS.length; i++) {
    if (METRICS[i].key === metric) {
      return i;
    }
  }
  return 0;
}

function propertiesFor(type: DeviceType): PropertyMeta[] {
  const result: PropertyMeta[] = [];
  if (type === DeviceType.LIGHT) {
    result.push(PROPERTIES[0]);
    result.push(PROPERTIES[1]);
  } else if (type === DeviceType.AC) {
    result.push(PROPERTIES[0]);
    result.push(PROPERTIES[2]);
  } else if (type === DeviceType.CURTAIN) {
    result.push(PROPERTIES[3]);
  } else {
    result.push(PROPERTIES[0]);
    result.push(PROPERTIES[4]);
  }
  return result;
}

function propertyIndexOf(type: DeviceType, property: DeviceProperty): number {
  const list = propertiesFor(type);
  for (let i = 0; i < list.length; i++) {
    if (list[i].key === property) {
      return i;
    }
  }
  return 0;
}

function findScenario(scenarios: Scenario[], id: string): Scenario | null {
  for (let i = 0; i < scenarios.length; i++) {
    if (scenarios[i].id === id) {
      return scenarios[i];
    }
  }
  return null;
}

function findDevice(devices: DeviceState[], id: string): DeviceState | null {
  for (let i = 0; i < devices.length; i++) {
    if (devices[i].id === id) {
      return devices[i];
    }
  }
  return null;
}

function deviceCardKey(device: DeviceState): string {
  return `${device.id}_${device.power ? 1 : 0}_${device.brightness}_${device.targetTemp}_` +
    `${device.openPercent}_${device.level}`;
}

function ruleCardKey(rule: AutomationRule): string {
  return `${rule.id}_${rule.enabled ? 1 : 0}_${rule.priority}_${rule.matchMode}_${rule.summary()}`;
}

@Entry
@Component
struct Index {
  @State rules: AutomationRule[] = [];
  @State devices: DeviceState[] = [];
  @State env: EnvState = defaultEnv();
  @State scenarios: Scenario[] = [];
  @State logs: RunLog[] = [];
  @State activeTab: number = 0;
  @State activeScenarioId: string = 'scene_summer_night';
  @State autoRun: boolean = false;
  @State ready: boolean = false;
  @State saveText: string = '正在载入';
  @State lastLog: RunLog = emptyLog();
  @State hasLastLog: boolean = false;
  @State showEditor: boolean = false;
  @State editingRule: AutomationRule = emptyRule();
  @State editorIsNew: boolean = true;
  @State editorErrors: string[] = [];
  @State toastText: string = '';
  @State toastVisible: boolean = false;
  @State confirmKind: string = '';
  @State confirmTargetId: string = '';
  @State showConfirm: boolean = false;
  @State showScenarioInput: boolean = false;
  @State newScenarioName: string = '';

  aboutToAppear(): void {
    this.loadState();
  }

  private async loadState(): Promise<void> {
    const context = getContext(this) as common.UIAbilityContext;
    const initOk = await PreferencesStore.init(context);
    const saved = initOk ? await PreferencesStore.load() : null;
    const state = saved === null ? seedState() : saved;
    this.rules = sortRules(state.rules);
    this.devices = state.devices;
    this.scenarios = state.scenarios;
    this.logs = state.logs;
    this.env = state.env;
    this.activeScenarioId = state.activeScenarioId;
    this.autoRun = state.autoRun;
    if (this.logs.length > 0) {
      this.lastLog = this.logs[0];
      this.hasLastLog = true;
    }
    this.ready = true;
    this.saveText = initOk ? (saved === null ? '已创建默认数据' : '已恢复上次进度') : '本地存储不可用';
  }

  private snapshot(): PersistedState {
    return new PersistedState(1, this.rules, this.devices, this.scenarios, this.logs, this.env,
      this.activeScenarioId, this.autoRun);
  }

  private persist(): void {
    this.saveText = '保存中…';
    PreferencesStore.save(this.snapshot()).then((ok: boolean) => {
      this.saveText = ok ? '自动保存已开启' : '保存失败';
    });
  }

  private showToast(text: string): void {
    this.toastText = text;
    this.toastVisible = true;
    setTimeout(() => {
      this.toastVisible = false;
    }, 2400);
  }

  private setMetric(metric: Metric, value: number): void {
    const next = this.env.clone();
    if (metric === Metric.TEMPERATURE) {
      next.temperature = value;
    } else if (metric === Metric.HUMIDITY) {
      next.humidity = value;
    } else {
      next.light = value;
    }
    this.env = next;
  }

  private metricSliderEnd(metric: Metric, value: number): void {
    this.setMetric(metric, value);
    if (this.autoRun) {
      this.runSimulation();
    } else {
      this.persist();
    }
  }

  private currentScenarioName(): string {
    const scenario = findScenario(this.scenarios, this.activeScenarioId);
    return scenario === null ? '手动演练' : scenario.name;
  }

  private runSimulation(): void {
    const result = runRules(this.rules, this.devices, this.env, this.currentScenarioName(), Date.now());
    this.devices = result.devices;
    this.lastLog = result.log;
    this.hasLastLog = true;
    const nextLogs: RunLog[] = [result.log];
    for (let i = 0; i < this.logs.length && nextLogs.length < 30; i++) {
      nextLogs.push(this.logs[i]);
    }
    this.logs = nextLogs;
    this.persist();
    if (result.log.conflicts.length > 0) {
      this.showToast(`演练完成：${result.log.conflicts.length} 处冲突已按优先级裁决`);
    } else if (result.log.matchedRules.length === 0) {
      this.showToast('演练完成：当前环境没有规则命中');
    } else {
      this.showToast(`演练完成：${result.changed} 项设备状态发生变化`);
    }
  }

  private applyScenario(scenario: Scenario): void {
    this.env = scenario.env.clone();
    this.devices = cloneDevices(scenario.devices);
    this.activeScenarioId = scenario.id;
    this.lastLog = emptyLog();
    this.hasLastLog = false;
    this.activeTab = 0;
    this.persist();
    this.showToast(`已载入场景「${scenario.name}」`);
  }

  private resetDevices(): void {
    const scenario = findScenario(this.scenarios, this.activeScenarioId);
    this.devices = scenario === null ? createDefaultDevices() : cloneDevices(scenario.devices);
    this.persist();
    this.showToast('设备已恢复到场景初始状态');
  }

  private toggleDevice(device: DeviceState, isOn: boolean): void {
    const next: DeviceState[] = [];
    for (let i = 0; i < this.devices.length; i++) {
      const copy = this.devices[i].clone();
      if (copy.id === device.id) {
        copy.power = isOn;
        if (copy.type === DeviceType.LIGHT && isOn && copy.brightness === 0) {
          copy.brightness = 50;
        }
      }
      next.push(copy);
    }
    this.devices = next;
    this.persist();
  }

  private toggleRule(ruleId: string, enabled: boolean): void {
    const next: AutomationRule[] = [];
    for (let i = 0; i < this.rules.length; i++) {
      const copy = this.rules[i].clone();
      if (copy.id === ruleId) {
        copy.enabled = enabled;
      }
      next.push(copy);
    }
    this.rules = sortRules(next);
    this.persist();
  }

  private openNewRule(): void {
    const device = this.devices.length > 0 ? this.devices[0] : createDefaultDevices()[0];
    const rule = new AutomationRule(`rule_${Date.now()}`, '', true, 5, MatchMode.ALL,
      [new Condition(Metric.TEMPERATURE, CompareOp.GT, 28)],
      [new RuleAction(device.id, DeviceProperty.POWER, 1)]);
    this.editingRule = rule;
    this.editorIsNew = true;
    this.editorErrors = [];
    this.showEditor = true;
  }

  private openEditRule(rule: AutomationRule): void {
    this.editingRule = rule.clone();
    this.editorIsNew = false;
    this.editorErrors = [];
    this.showEditor = true;
  }

  private updateCondition(index: number, condition: Condition): void {
    const rule = this.editingRule.clone();
    if (index >= 0 && index < rule.conditions.length) {
      rule.conditions[index] = condition;
    }
    this.editingRule = rule;
  }

  private addCondition(): void {
    const rule = this.editingRule.clone();
    if (rule.conditions.length >= 3) {
      this.showToast('最多支持 3 个条件');
      return;
    }
    rule.conditions.push(new Condition(Metric.HUMIDITY, CompareOp.GT, 60));
    this.editingRule = rule;
  }

  private removeCondition(index: number): void {
    const rule = this.editingRule.clone();
    if (rule.conditions.length <= 1) {
      this.showToast('至少保留 1 个条件');
      return;
    }
    rule.conditions.splice(index, 1);
    this.editingRule = rule;
  }

  private updateAction(index: number, action: RuleAction): void {
    const rule = this.editingRule.clone();
    if (index >= 0 && index < rule.actions.length) {
      rule.actions[index] = action;
    }
    this.editingRule = rule;
  }

  private addAction(): void {
    const rule = this.editingRule.clone();
    if (rule.actions.length >= 4) {
      this.showToast('最多支持 4 个动作');
      return;
    }
    const device = this.devices.length > 0 ? this.devices[0] : createDefaultDevices()[0];
    rule.actions.push(new RuleAction(device.id, DeviceProperty.POWER, 1));
    this.editingRule = rule;
  }

  private removeAction(index: number): void {
    const rule = this.editingRule.clone();
    if (rule.actions.length <= 1) {
      this.showToast('至少保留 1 个动作');
      return;
    }
    rule.actions.splice(index, 1);
    this.editingRule = rule;
  }

  private saveRule(): void {
    const errors = validateRule(this.editingRule, this.devices);
    if (errors.length > 0) {
      this.editorErrors = errors;
      return;
    }
    const next: AutomationRule[] = [];
    let replaced = false;
    for (let i = 0; i < this.rules.length; i++) {
      if (this.rules[i].id === this.editingRule.id) {
        next.push(this.editingRule.clone());
        replaced = true;
      } else {
        next.push(this.rules[i]);
      }
    }
    if (!replaced) {
      next.push(this.editingRule.clone());
    }
    this.rules = sortRules(next);
    this.showEditor = false;
    this.persist();
    this.showToast(this.editorIsNew ? '规则已创建' : '规则已更新');
  }

  private askDeleteRule(ruleId: string): void {
    this.confirmKind = 'rule';
    this.confirmTargetId = ruleId;
    this.showConfirm = true;
  }

  private askClearLogs(): void {
    this.confirmKind = 'logs';
    this.confirmTargetId = '';
    this.showConfirm = true;
  }

  private applyConfirm(): void {
    if (this.confirmKind === 'rule') {
      const next: AutomationRule[] = [];
      for (let i = 0; i < this.rules.length; i++) {
        if (this.rules[i].id !== this.confirmTargetId) {
          next.push(this.rules[i]);
        }
      }
      this.rules = next;
      this.persist();
      this.showToast('规则已删除');
    } else if (this.confirmKind === 'logs') {
      this.logs = [];
      this.lastLog = emptyLog();
      this.hasLastLog = false;
      this.persist();
      this.showToast('执行日志已清空');
    }
    this.showConfirm = false;
  }

  private saveScenario(): void {
    const name = this.newScenarioName.trim();
    if (name.length === 0) {
      this.showToast('请输入场景名称');
      return;
    }
    const scene = new Scenario(`scene_custom_${Date.now()}`, name, '由当前环境与设备快照保存的自定义场景。',
      false, this.env.clone(), cloneDevices(this.devices));
    const next: Scenario[] = [];
    for (let i = 0; i < this.scenarios.length; i++) {
      next.push(this.scenarios[i]);
    }
    next.push(scene);
    this.scenarios = next;
    this.activeScenarioId = scene.id;
    this.showScenarioInput = false;
    this.newScenarioName = '';
    this.persist();
    this.showToast(`场景「${name}」已保存`);
  }

  private overwriteScenario(scenario: Scenario): void {
    const next: Scenario[] = [];
    for (let i = 0; i < this.scenarios.length; i++) {
      if (this.scenarios[i].id === scenario.id) {
        next.push(new Scenario(scenario.id, scenario.name, scenario.description, scenario.builtin,
          this.env.clone(), cloneDevices(this.devices)));
      } else {
        next.push(this.scenarios[i]);
      }
    }
    this.scenarios = next;
    this.persist();
    this.showToast(`场景「${scenario.name}」已更新`);
  }

  private findDeviceById(id: string): DeviceState | null {
    return findDevice(this.devices, id);
  }

  private sceneDeviceSummary(scenario: Scenario): string {
    let onCount = 0;
    for (let i = 0; i < scenario.devices.length; i++) {
      if (scenario.devices[i].power) {
        onCount++;
      }
    }
    return `${onCount} 台设备开启 · ${scenario.devices.length} 台已建模`;
  }

  private ruleHasConflict(ruleId: string): boolean {
    if (!this.hasLastLog) {
      return false;
    }
    for (let i = 0; i < this.lastLog.conflicts.length; i++) {
      const conflict = this.lastLog.conflicts[i];
      if (conflict.winnerRuleId === ruleId) {
        return true;
      }
      for (let j = 0; j < conflict.losers.length; j++) {
        if (conflict.losers[j].ruleId === ruleId) {
          return true;
        }
      }
    }
    return false;
  }

  private gaugePercent(metric: Metric): number {
    const meta = metricMeta(metric);
    let value = this.env.temperature;
    if (metric === Metric.HUMIDITY) {
      value = this.env.humidity;
    } else if (metric === Metric.LIGHT) {
      value = this.env.light;
    }
    return Math.round(clamp((value - meta.min) / (meta.max - meta.min) * 100, 0, 100));
  }

  private metricText(metric: Metric): string {
    if (metric === Metric.TEMPERATURE) {
      return `${this.env.temperature}`;
    }
    if (metric === Metric.HUMIDITY) {
      return `${Math.round(this.env.humidity)}`;
    }
    return `${Math.round(this.env.light)}`;
  }

  private metricRaw(metric: Metric): number {
    if (metric === Metric.TEMPERATURE) {
      return this.env.temperature;
    }
    if (metric === Metric.HUMIDITY) {
      return this.env.humidity;
    }
    return this.env.light;
  }

  @Builder
  Header() {
    Row({ space: 12 }) {
      Stack({ alignContent: Alignment.Center }) {
        Text('L')
          .fontSize(19)
          .fontWeight(FontWeight.Bold)
          .fontColor(BG)
      }
      .width(40)
      .height(40)
      .borderRadius(13)
      .linearGradient({ angle: 135, colors: [[ACCENT, 0.0], [BLUE, 1.0]] })

      Column({ space: 2 }) {
        Text('联动实验室')
          .fontSize(20)
          .fontWeight(FontWeight.Bold)
          .fontColor(TEXT)
        Text('SMART DORM AUTOMATION LAB')
          .fontSize(8)
          .letterSpacing(1.6)
          .fontColor(DIM)
      }
      .alignItems(HorizontalAlign.Start)

      Blank()

      Row({ space: 6 }) {
        Text('●')
          .fontSize(7)
          .fontColor(this.saveText === '保存失败' ? RED : GREEN)
        Text(this.saveText)
          .fontSize(10)
          .fontColor(MUTED)
      }
      .padding({ left: 9, right: 9, top: 5, bottom: 5 })
      .backgroundColor('#132238')
      .borderRadius(20)
      .border({ width: 1, color: BORDER })
    }
    .width('100%')
    .padding({ left: 18, right: 18, top: 10, bottom: 10 })
  }

  @Builder
  BottomNav() {
    Row() {
      this.NavItem(0, '⌂', '总览')
      this.NavItem(1, '⚙', '规则')
      this.NavItem(2, '▦', '场景')
      this.NavItem(3, '≡', '日志')
    }
    .width('100%')
    .height(64)
    .padding({ left: 8, right: 8 })
    .backgroundColor('#0A1321')
    .border({ width: { top: 1 }, color: BORDER })
  }

  @Builder
  NavItem(index: number, icon: string, label: string) {
    Column({ space: 3 }) {
      Text(icon)
        .fontSize(19)
        .fontColor(this.activeTab === index ? ACCENT : DIM)
      Text(label)
        .fontSize(10)
        .fontColor(this.activeTab === index ? ACCENT : DIM)
      Rect()
        .width(16)
        .height(2)
        .radius(1)
        .fill(this.activeTab === index ? ACCENT : Color.Transparent)
    }
    .layoutWeight(1)
    .height('100%')
    .justifyContent(FlexAlign.Center)
    .onClick(() => {
      this.activeTab = index;
    })
  }

  @Builder
  Dashboard() {
    Scroll() {
      Column({ space: 14 }) {
        this.EnvPanel()
        this.QuickActions()
        if (this.hasLastLog) {
          this.LastRunStrip()
        }
        this.DeviceSection()
        Blank().height(8)
      }
      .width('100%')
      .padding({ left: 16, right: 16, top: 4, bottom: 16 })
    }
    .scrollBar(BarState.Off)
    .edgeEffect(EdgeEffect.Spring)
    .width('100%')
    .height('100%')
  }

  @Builder
  EnvPanel() {
    Column({ space: 14 }) {
      Row() {
        Column({ space: 3 }) {
          Text('环境模拟')
            .fontSize(16)
            .fontWeight(FontWeight.Bold)
            .fontColor(TEXT)
          Text('拖动数值，观察规则如何改变设备')
            .fontSize(10)
            .fontColor(DIM)
        }
        .alignItems(HorizontalAlign.Start)
        Blank()
        Row({ space: 5 }) {
          Text('◉')
            .fontSize(8)
            .fontColor(ACCENT)
          Text(this.currentScenarioName())
            .fontSize(10)
            .fontColor(ACCENT)
        }
        .padding({ left: 8, right: 8, top: 4, bottom: 4 })
        .backgroundColor('#10332F')
        .borderRadius(12)
      }

      Row() {
        ForEach(METRICS, (meta: MetricMeta) => {
          Column({ space: 6 }) {
            Stack({ alignContent: Alignment.Center }) {
              Progress({ value: this.gaugePercent(meta.key), total: 100, type: ProgressType.Ring })
                .width(72)
                .height(72)
                .color(meta.color)
                .backgroundColor('#1B2A40')
                .style({ strokeWidth: 5 })
              Column({ space: 0 }) {
                Text(this.metricText(meta.key))
                  .fontSize(18)
                  .fontWeight(FontWeight.Bold)
                  .fontColor(TEXT)
                Text(meta.unit)
                  .fontSize(8)
                  .fontColor(DIM)
              }
            }
            Text(meta.label)
              .fontSize(10)
              .fontColor(MUTED)
          }
          .layoutWeight(1)
        }, (meta: MetricMeta) => meta.key)
      }
      .width('100%')

      Column({ space: 2 }) {
        ForEach(METRICS, (meta: MetricMeta) => {
          Row({ space: 10 }) {
            Text(meta.icon)
              .fontSize(10)
              .fontWeight(FontWeight.Bold)
              .fontColor(meta.color)
              .width(18)
            Slider({
              value: this.metricRaw(meta.key),
              min: meta.min,
              max: meta.max,
              step: meta.step,
              style: SliderStyle.OutSet
            })
              .layoutWeight(1)
              .selectedColor(meta.color)
              .trackColor('#223450')
              .blockColor(meta.color)
              .onChange((value: number, mode: SliderChangeMode) => {
                this.setMetric(meta.key, value);
                if (mode === SliderChangeMode.End || mode === SliderChangeMode.Click) {
                  this.metricSliderEnd(meta.key, value);
                }
              })
            Text(`${this.metricText(meta.key)}${meta.unit}`)
              .fontSize(11)
              .fontColor(TEXT)
              .width(58)
              .textAlign(TextAlign.End)
          }
          .height(34)
        }, (meta: MetricMeta) => `${meta.key}_slider`)
      }
    }
    .width('100%')
    .padding(16)
    .backgroundColor(CARD)
    .borderRadius(22)
    .border({ width: 1, color: BORDER })
    .shadow({ radius: 20, color: '#22000000', offsetY: 6 })
  }

  @Builder
  QuickActions() {
    Row({ space: 9 }) {
      Button({ type: ButtonType.Normal, stateEffect: true }) {
        Row({ space: 6 }) {
          Text('▶')
            .fontSize(12)
            .fontColor(BG)
          Text('运行演练')
            .fontSize(14)
            .fontWeight(FontWeight.Bold)
            .fontColor(BG)
        }
      }
      .layoutWeight(1)
      .height(46)
      .borderRadius(14)
      .linearGradient({ angle: 120, colors: [[ACCENT, 0.0], [BLUE, 1.0]] })
      .onClick(() => {
        this.runSimulation();
      })

      Button({ type: ButtonType.Normal, stateEffect: true }) {
        Text('重置')
          .fontSize(13)
          .fontColor(MUTED)
      }
      .width(72)
      .height(46)
      .borderRadius(14)
      .backgroundColor(CARD_HI)
      .border({ width: 1, color: BORDER })
      .onClick(() => {
        this.resetDevices();
      })

      Row({ space: 6 }) {
        Column({ space: 1 }) {
          Text('实时')
            .fontSize(10)
            .fontColor(TEXT)
          Text(this.autoRun ? 'ON' : 'OFF')
            .fontSize(8)
            .fontColor(this.autoRun ? ACCENT : DIM)
        }
        .alignItems(HorizontalAlign.End)
        Toggle({ type: ToggleType.Switch, isOn: this.autoRun })
          .width(40)
          .height(24)
          .selectedColor(ACCENT)
          .onChange((isOn: boolean) => {
            this.autoRun = isOn;
            this.persist();
          })
      }
      .height(46)
      .padding({ left: 8, right: 8 })
      .backgroundColor(CARD_HI)
      .borderRadius(14)
      .border({ width: 1, color: BORDER })
    }
    .width('100%')
  }

  @Builder
  LastRunStrip() {
    Row({ space: 10 }) {
      Stack({ alignContent: Alignment.Center }) {
        Text(this.lastLog.conflicts.length > 0 ? '!' : '✓')
          .fontSize(15)
          .fontWeight(FontWeight.Bold)
          .fontColor(this.lastLog.conflicts.length > 0 ? RED : GREEN)
      }
      .width(34)
      .height(34)
      .borderRadius(10)
      .backgroundColor(this.lastLog.conflicts.length > 0 ? '#321C24' : '#123126')

      Column({ space: 2 }) {
        Text(this.lastLog.note)
          .fontSize(11)
          .fontWeight(FontWeight.Medium)
          .fontColor(TEXT)
          .maxLines(1)
          .textOverflow({ overflow: TextOverflow.Ellipsis })
        Text(`${formatTime(this.lastLog.timestamp)} · ${this.lastLog.actions.length} 个动作`)
          .fontSize(9)
          .fontColor(DIM)
      }
      .alignItems(HorizontalAlign.Start)
      .layoutWeight(1)

      Text('查看')
        .fontSize(10)
        .fontColor(ACCENT)
        .onClick(() => {
          this.activeTab = 3;
        })
    }
    .width('100%')
    .padding(12)
    .backgroundColor(SURFACE)
    .borderRadius(16)
    .border({ width: 1, color: BORDER })
  }

  @Builder
  DeviceSection() {
    Column({ space: 10 }) {
      Row() {
        Text('设备状态')
          .fontSize(16)
          .fontWeight(FontWeight.Bold)
          .fontColor(TEXT)
        Blank()
        Text('4 类可控设备')
          .fontSize(10)
          .fontColor(DIM)
      }
      Row({ space: 10 }) {
        ForEach(this.devices.slice(0, 2), (device: DeviceState) => {
          this.DeviceCard(device)
        }, (device: DeviceState) => deviceCardKey(device))
      }
      .width('100%')
      Row({ space: 10 }) {
        ForEach(this.devices.slice(2, 4), (device: DeviceState) => {
          this.DeviceCard(device)
        }, (device: DeviceState) => deviceCardKey(device))
      }
      .width('100%')
    }
    .width('100%')
  }

  @Builder
  DeviceCard(device: DeviceState) {
    Column({ space: 10 }) {
      Row({ space: 8 }) {
        Stack({ alignContent: Alignment.Center }) {
          Text(deviceIcon(device.type))
            .fontSize(device.type === DeviceType.AC ? 9 : 12)
            .fontWeight(FontWeight.Bold)
            .fontColor(deviceAccent(device.type))
        }
        .width(32)
        .height(32)
        .borderRadius(10)
        .backgroundColor('#1A2A40')

        Column({ space: 1 }) {
          Text(device.name)
            .fontSize(12)
            .fontWeight(FontWeight.Medium)
            .fontColor(TEXT)
          Text(deviceTypeName(device.type))
            .fontSize(8)
            .fontColor(DIM)
        }
        .alignItems(HorizontalAlign.Start)
        .layoutWeight(1)

        Toggle({ type: ToggleType.Switch, isOn: device.power })
          .width(34)
          .height(20)
          .selectedColor(deviceAccent(device.type))
          .onChange((isOn: boolean) => {
            this.toggleDevice(device, isOn);
          })
      }

      Row() {
        Text(device.statusText())
          .fontSize(15)
          .fontWeight(FontWeight.Bold)
          .fontColor(device.power || device.type === DeviceType.CURTAIN ? TEXT : DIM)
        Blank()
        Text(device.power ? '在线' : '待机')
          .fontSize(8)
          .fontColor(device.power ? GREEN : DIM)
      }
      .width('100%')

      Row({ space: 4 }) {
        Rect()
          .height(3)
          .radius(2)
          .fill(deviceAccent(device.type))
          .layoutWeight(device.power ? 3 : 1)
        Rect()
          .height(3)
          .radius(2)
          .fill('#22344F')
          .layoutWeight(device.power ? 1 : 3)
      }
      .width('100%')
    }
    .layoutWeight(1)
    .padding(12)
    .backgroundColor(CARD)
    .borderRadius(18)
    .border({ width: 1, color: device.power ? '#2C4F64' : BORDER })
    .animation({ duration: 260, curve: Curve.EaseOut })
  }

  @Builder
  RulesPage() {
    Scroll() {
      Column({ space: 12 }) {
        Row() {
          Column({ space: 3 }) {
            Text('自动化规则')
              .fontSize(20)
              .fontWeight(FontWeight.Bold)
              .fontColor(TEXT)
            Text('优先级 1–10，数字越大越先执行；同级按规则 ID 排序')
              .fontSize(9)
              .fontColor(DIM)
          }
          .alignItems(HorizontalAlign.Start)
          .layoutWeight(1)
          Button({ type: ButtonType.Normal }) {
            Text('+ 新建')
              .fontSize(12)
              .fontColor(BG)
              .fontWeight(FontWeight.Bold)
          }
          .height(34)
          .padding({ left: 12, right: 12 })
          .borderRadius(10)
          .backgroundColor(ACCENT)
          .onClick(() => {
            this.openNewRule();
          })
        }
        .width('100%')

        if (this.rules.length === 0) {
          this.EmptyState('⚙', '还没有规则', '点击右上角新建第一条自动化规则')
        } else {
          ForEach(this.rules, (rule: AutomationRule) => {
            this.RuleCard(rule)
          }, (rule: AutomationRule) => ruleCardKey(rule))
        }
        Blank().height(8)
      }
      .width('100%')
      .padding({ left: 16, right: 16, top: 8, bottom: 16 })
    }
    .scrollBar(BarState.Off)
    .edgeEffect(EdgeEffect.Spring)
    .width('100%')
    .height('100%')
  }

  @Builder
  RuleCard(rule: AutomationRule) {
    Column({ space: 10 }) {
      Row({ space: 9 }) {
        Text(`P${rule.priority}`)
          .fontSize(9)
          .fontWeight(FontWeight.Bold)
          .fontColor(rule.enabled ? ACCENT : DIM)
          .padding({ left: 7, right: 7, top: 3, bottom: 3 })
          .backgroundColor(rule.enabled ? '#10332F' : '#1A2637')
          .borderRadius(7)
        Text(rule.name.length === 0 ? '未命名规则' : rule.name)
          .fontSize(14)
          .fontWeight(FontWeight.Bold)
          .fontColor(rule.enabled ? TEXT : MUTED)
          .layoutWeight(1)
          .maxLines(1)
          .textOverflow({ overflow: TextOverflow.Ellipsis })
        if (this.ruleHasConflict(rule.id)) {
          Text('冲突')
            .fontSize(8)
            .fontColor(RED)
            .padding({ left: 6, right: 6, top: 2, bottom: 2 })
            .backgroundColor('#321C24')
            .borderRadius(6)
        }
        Toggle({ type: ToggleType.Switch, isOn: rule.enabled })
          .width(34)
          .height(20)
          .selectedColor(ACCENT)
          .onChange((isOn: boolean) => {
            this.toggleRule(rule.id, isOn);
          })
      }
      .width('100%')

      Text(rule.summary())
        .fontSize(11)
        .fontColor(rule.enabled ? MUTED : DIM)
        .maxLines(2)
        .textOverflow({ overflow: TextOverflow.Ellipsis })

      Column({ space: 4 }) {
        ForEach(rule.actions, (action: RuleAction) => {
          Row({ space: 6 }) {
            Text('→')
              .fontSize(10)
              .fontColor(ACCENT)
            Text(actionSummary(action, this.devices))
              .fontSize(10)
              .fontColor(rule.enabled ? TEXT : DIM)
              .layoutWeight(1)
          }
          .width('100%')
        }, (action: RuleAction, index: number) => `${rule.id}_a${index}`)
      }
      .width('100%')
      .padding({ left: 10, right: 10, top: 8, bottom: 8 })
      .backgroundColor('#0C1625')
      .borderRadius(10)

      Row({ space: 14 }) {
        Text(`${rule.conditions.length} 个条件 · ${rule.matchMode === MatchMode.ALL ? '全部满足' : '任一满足'}`)
          .fontSize(9)
          .fontColor(DIM)
        Blank()
        Text('编辑')
          .fontSize(10)
          .fontColor(BLUE)
          .onClick(() => {
            this.openEditRule(rule);
          })
        Text('删除')
          .fontSize(10)
          .fontColor(RED)
          .onClick(() => {
            this.askDeleteRule(rule.id);
          })
      }
      .width('100%')
    }
    .width('100%')
    .padding(13)
    .backgroundColor(CARD)
    .borderRadius(18)
    .border({ width: 1, color: rule.enabled ? '#28425C' : BORDER })
    .opacity(rule.enabled ? 1 : 0.72)
  }

  @Builder
  ScenariosPage() {
    Scroll() {
      Column({ space: 12 }) {
        Row() {
          Column({ space: 3 }) {
            Text('环境场景')
              .fontSize(20)
              .fontWeight(FontWeight.Bold)
              .fontColor(TEXT)
            Text('保存环境与设备快照，一键复现一次演练')
              .fontSize(9)
              .fontColor(DIM)
          }
          .alignItems(HorizontalAlign.Start)
          .layoutWeight(1)
          Button({ type: ButtonType.Normal }) {
            Text('+ 存为场景')
              .fontSize(11)
              .fontColor(BG)
              .fontWeight(FontWeight.Bold)
          }
          .height(34)
          .padding({ left: 10, right: 10 })
          .borderRadius(10)
          .backgroundColor(ACCENT)
          .onClick(() => {
            this.newScenarioName = `我的场景 ${this.scenarios.length + 1}`;
            this.showScenarioInput = true;
          })
        }
        .width('100%')

        ForEach(this.scenarios, (scenario: Scenario, index: number) => {
          this.ScenarioCard(scenario, index)
        }, (scenario: Scenario) => `${scenario.id}_${this.activeScenarioId === scenario.id}`)

        Column({ space: 8 }) {
          Text('场景会保存当前的环境数值和设备快照；规则与日志独立保存，切换场景不会丢失。')
            .fontSize(9)
            .fontColor(DIM)
            .lineHeight(15)
        }
        .width('100%')
        .padding(12)
        .backgroundColor('#0C1625')
        .borderRadius(12)
        Blank().height(8)
      }
      .width('100%')
      .padding({ left: 16, right: 16, top: 8, bottom: 16 })
    }
    .scrollBar(BarState.Off)
    .edgeEffect(EdgeEffect.Spring)
    .width('100%')
    .height('100%')
  }

  @Builder
  ScenarioCard(scenario: Scenario, index: number) {
    Column({ space: 10 }) {
      Row({ space: 8 }) {
        Stack({ alignContent: Alignment.Center }) {
          Text(index % 3 === 0 ? '☀' : (index % 3 === 1 ? '◐' : '❄'))
            .fontSize(20)
            .fontColor(BG)
        }
        .width(38)
        .height(38)
        .borderRadius(12)
        .backgroundColor(scenarioAccent(index))

        Column({ space: 2 }) {
          Row({ space: 6 }) {
            Text(scenario.name)
              .fontSize(15)
              .fontWeight(FontWeight.Bold)
              .fontColor(TEXT)
            Text(scenario.builtin ? '内置' : '自定义')
              .fontSize(8)
              .fontColor(scenario.builtin ? BLUE : PURPLE)
              .padding({ left: 5, right: 5, top: 1, bottom: 1 })
              .backgroundColor(scenario.builtin ? '#132C3E' : '#251E3B')
              .borderRadius(5)
          }
          Text(this.sceneDeviceSummary(scenario))
            .fontSize(9)
            .fontColor(DIM)
        }
        .alignItems(HorizontalAlign.Start)
        .layoutWeight(1)

        if (this.activeScenarioId === scenario.id) {
          Text('当前')
            .fontSize(8)
            .fontColor(ACCENT)
            .padding({ left: 6, right: 6, top: 2, bottom: 2 })
            .backgroundColor('#10332F')
            .borderRadius(5)
        }
      }
      .width('100%')

      Text(scenario.description)
        .fontSize(10)
        .fontColor(MUTED)
        .lineHeight(15)
        .maxLines(2)
        .textOverflow({ overflow: TextOverflow.Ellipsis })

      Row({ space: 6 }) {
        this.EnvChip(`${scenario.env.temperature}°C`, AMBER)
        this.EnvChip(`${scenario.env.humidity}%`, BLUE)
        this.EnvChip(`${scenario.env.light} lux`, '#F5E06E')
        Blank()
        Text('载入演练')
          .fontSize(10)
          .fontWeight(FontWeight.Bold)
          .fontColor(BG)
          .padding({ left: 10, right: 10, top: 6, bottom: 6 })
          .backgroundColor(ACCENT)
          .borderRadius(8)
          .onClick(() => {
            this.applyScenario(scenario);
          })
        if (!scenario.builtin) {
          Text('覆盖')
            .fontSize(10)
            .fontColor(BLUE)
            .padding({ left: 8, right: 8, top: 6, bottom: 6 })
            .border({ width: 1, color: BORDER })
            .borderRadius(8)
            .onClick(() => {
              this.overwriteScenario(scenario);
            })
        }
      }
      .width('100%')
    }
    .width('100%')
    .padding(13)
    .backgroundColor(CARD)
    .borderRadius(18)
    .border({ width: 1, color: this.activeScenarioId === scenario.id ? '#2E6B63' : BORDER })
  }

  @Builder
  EnvChip(text: string, color: string) {
    Text(text)
      .fontSize(8)
      .fontColor(color)
      .padding({ left: 6, right: 6, top: 3, bottom: 3 })
      .backgroundColor('#0C1625')
      .borderRadius(5)
  }

  @Builder
  LogsPage() {
    Scroll() {
      Column({ space: 12 }) {
        Row() {
          Column({ space: 3 }) {
            Text('执行日志')
              .fontSize(20)
              .fontWeight(FontWeight.Bold)
              .fontColor(TEXT)
            Text('记录触发条件、冲突裁决、设备变化与执行顺序')
              .fontSize(9)
              .fontColor(DIM)
          }
          .alignItems(HorizontalAlign.Start)
          .layoutWeight(1)
          if (this.logs.length > 0) {
            Text('清空')
              .fontSize(10)
              .fontColor(RED)
              .padding({ left: 10, right: 10, top: 6, bottom: 6 })
              .border({ width: 1, color: '#3A2430' })
              .borderRadius(8)
              .onClick(() => {
                this.askClearLogs();
              })
          }
        }
        .width('100%')

        if (this.logs.length === 0) {
          this.EmptyState('≡', '还没有执行记录', '回到总览点击“运行演练”，这里会记录每一次联动')
        } else {
          ForEach(this.logs, (log: RunLog) => {
            this.LogCard(log)
          }, (log: RunLog) => log.id)
        }
        Blank().height(8)
      }
      .width('100%')
      .padding({ left: 16, right: 16, top: 8, bottom: 16 })
    }
    .scrollBar(BarState.Off)
    .edgeEffect(EdgeEffect.Spring)
    .width('100%')
    .height('100%')
  }

  @Builder
  LogCard(log: RunLog) {
    Column({ space: 9 }) {
      Row() {
        Text(formatTime(log.timestamp))
          .fontSize(10)
          .fontColor(DIM)
        Blank()
        Text(log.scenarioName)
          .fontSize(9)
          .fontColor(ACCENT)
          .padding({ left: 6, right: 6, top: 2, bottom: 2 })
          .backgroundColor('#10332F')
          .borderRadius(5)
      }
      .width('100%')

      Row({ space: 5 }) {
        this.EnvChip(`${log.env.temperature}°C`, AMBER)
        this.EnvChip(`${log.env.humidity}%`, BLUE)
        this.EnvChip(`${log.env.light} lux`, '#F5E06E')
      }

      Text(log.note)
        .fontSize(10)
        .fontColor(log.conflicts.length > 0 ? RED : MUTED)
        .fontWeight(FontWeight.Medium)

      if (log.matchedRules.length > 0) {
        Column({ space: 4 }) {
          Text('命中规则')
            .fontSize(8)
            .fontColor(DIM)
          Row({ space: 5 }) {
            ForEach(log.matchedRules, (rule: MatchedRule) => {
              Text(`P${rule.priority} ${rule.name}`)
                .fontSize(8)
                .fontColor(BLUE)
                .padding({ left: 5, right: 5, top: 2, bottom: 2 })
                .backgroundColor('#102638')
                .borderRadius(4)
            }, (rule: MatchedRule) => `${log.id}_${rule.id}`)
          }
        }
        .alignItems(HorizontalAlign.Start)
        .width('100%')
      }

      if (log.conflicts.length > 0) {
        Column({ space: 5 }) {
          ForEach(log.conflicts, (conflict: ConflictRecord) => {
            Column({ space: 2 }) {
              Text(`冲突 · ${conflict.deviceName} ${conflict.propertyLabel}`)
                .fontSize(9)
                .fontWeight(FontWeight.Bold)
                .fontColor(RED)
              Text(conflict.reason)
                .fontSize(8)
                .fontColor('#D7A2AA')
                .lineHeight(12)
            }
            .alignItems(HorizontalAlign.Start)
            .width('100%')
          }, (conflict: ConflictRecord, index: number) => `${log.id}_c${index}`)
        }
        .width('100%')
        .padding(8)
        .backgroundColor('#25151D')
        .borderRadius(8)
        .border({ width: 1, color: '#3A2430' })
      }

      if (log.actions.length === 0) {
        Text('没有设备动作')
          .fontSize(9)
          .fontColor(DIM)
      } else {
        Column({ space: 6 }) {
          ForEach(log.actions, (action: ActionRecord) => {
            Row({ space: 8 }) {
              Stack({ alignContent: Alignment.Center }) {
                Text(`${action.order}`)
                  .fontSize(8)
                  .fontWeight(FontWeight.Bold)
                  .fontColor(BG)
              }
              .width(18)
              .height(18)
              .borderRadius(9)
              .backgroundColor(ACCENT)

              Column({ space: 1 }) {
                Text(`${action.deviceName} · ${action.propertyLabel}`)
                  .fontSize(9)
                  .fontColor(TEXT)
                Text(action.ruleName)
                  .fontSize(8)
                  .fontColor(DIM)
              }
              .alignItems(HorizontalAlign.Start)
              .layoutWeight(1)

              Text(`${formatPropertyValue(action.property, action.before)} → ` +
                `${formatPropertyValue(action.property, action.after)}`)
                .fontSize(9)
                .fontColor(action.before === action.after ? DIM : GREEN)
            }
            .width('100%')
          }, (action: ActionRecord) => `${log.id}_o${action.order}`)
        }
        .width('100%')
        .padding(8)
        .backgroundColor('#0C1625')
        .borderRadius(10)
      }
    }
    .width('100%')
    .padding(12)
    .backgroundColor(CARD)
    .borderRadius(16)
    .border({ width: 1, color: log.conflicts.length > 0 ? '#3A2430' : BORDER })
  }

  @Builder
  EmptyState(icon: string, title: string, hint: string) {
    Column({ space: 8 }) {
      Text(icon)
        .fontSize(30)
        .fontColor(DIM)
      Text(title)
        .fontSize(14)
        .fontWeight(FontWeight.Medium)
        .fontColor(MUTED)
      Text(hint)
        .fontSize(10)
        .fontColor(DIM)
        .textAlign(TextAlign.Center)
    }
    .width('100%')
    .padding({ top: 60, bottom: 60 })
    .justifyContent(FlexAlign.Center)
  }

  @Builder
  SectionLabel(text: string) {
    Text(text)
      .fontSize(10)
      .fontColor(DIM)
      .width('100%')
      .margin({ top: 6 })
  }

  @Builder
  EditorOverlay() {
    Column() {
      Row() {
        Text('取消')
          .fontSize(13)
          .fontColor(MUTED)
          .onClick(() => {
            this.showEditor = false;
          })
        Blank()
        Text(this.editorIsNew ? '新建规则' : '编辑规则')
          .fontSize(16)
          .fontWeight(FontWeight.Bold)
          .fontColor(TEXT)
        Blank()
        Text('保存')
          .fontSize(13)
          .fontWeight(FontWeight.Bold)
          .fontColor(ACCENT)
          .onClick(() => {
            this.saveRule();
          })
      }
      .width('100%')
      .height(52)
      .padding({ left: 18, right: 18 })
      .border({ width: { bottom: 1 }, color: BORDER })

      Scroll() {
        Column({ space: 10 }) {
          this.SectionLabel('规则名称')
          TextInput({ text: this.editingRule.name, placeholder: '例如：闷热除湿' })
            .height(42)
            .fontSize(13)
            .fontColor(TEXT)
            .placeholderColor(DIM)
            .backgroundColor(CARD)
            .borderRadius(10)
            .padding({ left: 12, right: 12 })
            .onChange((value: string) => {
              const rule = this.editingRule.clone();
              rule.name = value;
              this.editingRule = rule;
            })

          Row() {
            this.SectionLabel('优先级')
            Blank()
            Text(`${this.editingRule.priority}`)
              .fontSize(12)
              .fontWeight(FontWeight.Bold)
              .fontColor(ACCENT)
          }
          .width('100%')
          Slider({
            value: this.editingRule.priority,
            min: 1,
            max: 10,
            step: 1,
            style: SliderStyle.OutSet
          })
            .width('100%')
            .selectedColor(ACCENT)
            .trackColor('#223450')
            .onChange((value: number) => {
              const rule = this.editingRule.clone();
              rule.priority = Math.round(value);
              this.editingRule = rule;
            })

          this.SectionLabel('条件组合方式')
          Row({ space: 8 }) {
            Button({ type: ButtonType.Normal, stateEffect: true }) {
              Text('全部满足')
                .fontSize(11)
                .fontColor(this.editingRule.matchMode === MatchMode.ALL ? BG : MUTED)
            }
            .layoutWeight(1)
            .height(34)
            .borderRadius(9)
            .backgroundColor(this.editingRule.matchMode === MatchMode.ALL ? ACCENT : CARD)
            .onClick(() => {
              const rule = this.editingRule.clone();
              rule.matchMode = MatchMode.ALL;
              this.editingRule = rule;
            })
            Button({ type: ButtonType.Normal, stateEffect: true }) {
              Text('任一满足')
                .fontSize(11)
                .fontColor(this.editingRule.matchMode === MatchMode.ANY ? BG : MUTED)
            }
            .layoutWeight(1)
            .height(34)
            .borderRadius(9)
            .backgroundColor(this.editingRule.matchMode === MatchMode.ANY ? ACCENT : CARD)
            .onClick(() => {
              const rule = this.editingRule.clone();
              rule.matchMode = MatchMode.ANY;
              this.editingRule = rule;
            })
          }
          .width('100%')

          Row() {
            Text('条件')
              .fontSize(12)
              .fontWeight(FontWeight.Bold)
              .fontColor(TEXT)
            Blank()
            Text('+ 添加')
              .fontSize(10)
              .fontColor(ACCENT)
              .onClick(() => {
                this.addCondition();
              })
          }
          .width('100%')
          .margin({ top: 4 })

          ForEach(this.editingRule.conditions, (condition: Condition, index: number) => {
            this.ConditionEditor(condition, index)
          }, (condition: Condition, index: number) => `c${index}_${condition.metric}`)

          Row() {
            Text('动作')
              .fontSize(12)
              .fontWeight(FontWeight.Bold)
              .fontColor(TEXT)
            Blank()
            Text('+ 添加')
              .fontSize(10)
              .fontColor(ACCENT)
              .onClick(() => {
                this.addAction();
              })
          }
          .width('100%')
          .margin({ top: 4 })

          ForEach(this.editingRule.actions, (action: RuleAction, index: number) => {
            this.ActionEditor(action, index)
          }, (action: RuleAction, index: number) => `a${index}_${action.deviceId}`)

          if (this.editorErrors.length > 0) {
            Column({ space: 3 }) {
              ForEach(this.editorErrors, (error: string) => {
                Text(`• ${error}`)
                  .fontSize(9)
                  .fontColor(RED)
              }, (error: string, index: number) => `err${index}`)
            }
            .width('100%')
            .alignItems(HorizontalAlign.Start)
            .padding(10)
            .backgroundColor('#25151D')
            .borderRadius(8)
          }
          Blank().height(30)
        }
        .width('100%')
        .padding({ left: 16, right: 16, top: 12, bottom: 20 })
      }
      .scrollBar(BarState.Off)
      .layoutWeight(1)
    }
    .width('100%')
    .height('100%')
    .backgroundColor(BG)
  }

  @Builder
  ConditionEditor(condition: Condition, index: number) {
    Column({ space: 7 }) {
      Row({ space: 6 }) {
        Text(`条件 ${index + 1}`)
          .fontSize(9)
          .fontColor(DIM)
        Blank()
        Text('移除')
          .fontSize(9)
          .fontColor(RED)
          .onClick(() => {
            this.removeCondition(index);
          })
      }
      .width('100%')

      Row({ space: 6 }) {
        Select([{ value: '温度' }, { value: '湿度' }, { value: '光照' }])
          .selected(metricIndex(condition.metric))
          .value(metricMeta(condition.metric).label)
          .font({ size: 11 })
          .fontColor(TEXT)
          .selectedOptionFont({ size: 11 })
          .optionFont({ size: 11 })
          .backgroundColor('#0C1625')
          .borderRadius(8)
          .layoutWeight(1)
          .onSelect((indexValue: number) => {
            const next = condition.clone();
            next.metric = METRICS[indexValue].key;
            next.value = clamp(next.value, METRICS[indexValue].min, METRICS[indexValue].max);
            this.updateCondition(index, next);
          })
        Select([{ value: '>' }, { value: '≥' }, { value: '<' }, { value: '≤' }])
          .selected(condition.op === CompareOp.GT ? 0 : (condition.op === CompareOp.GTE ? 1 :
            (condition.op === CompareOp.LT ? 2 : 3)))
          .value(opLabel(condition.op))
          .font({ size: 11 })
          .fontColor(TEXT)
          .selectedOptionFont({ size: 11 })
          .optionFont({ size: 11 })
          .backgroundColor('#0C1625')
          .borderRadius(8)
          .width(58)
          .onSelect((indexValue: number) => {
            const next = condition.clone();
            const ops: CompareOp[] = [CompareOp.GT, CompareOp.GTE, CompareOp.LT, CompareOp.LTE];
            next.op = ops[indexValue];
            this.updateCondition(index, next);
          })
        Text(`${condition.value}${metricMeta(condition.metric).unit}`)
          .fontSize(10)
          .fontColor(ACCENT)
          .width(64)
          .textAlign(TextAlign.End)
      }
      .width('100%')

      Slider({
        value: condition.value,
        min: metricMeta(condition.metric).min,
        max: metricMeta(condition.metric).max,
        step: metricMeta(condition.metric).step,
        style: SliderStyle.OutSet
      })
        .width('100%')
        .selectedColor(metricMeta(condition.metric).color)
        .trackColor('#223450')
        .onChange((value: number) => {
          const next = condition.clone();
          next.value = value;
          this.updateCondition(index, next);
        })
    }
    .width('100%')
    .padding(10)
    .backgroundColor(CARD)
    .borderRadius(12)
    .border({ width: 1, color: BORDER })
  }

  @Builder
  ActionEditor(action: RuleAction, index: number) {
    Column({ space: 7 }) {
      Row({ space: 6 }) {
        Text(`动作 ${index + 1}`)
          .fontSize(9)
          .fontColor(DIM)
        Blank()
        Text('移除')
          .fontSize(9)
          .fontColor(RED)
          .onClick(() => {
            this.removeAction(index);
          })
      }
      .width('100%')

      Row({ space: 6 }) {
        Select(this.deviceOptions())
          .selected(this.deviceIndex(action.deviceId))
          .value(deviceName(this.devices, action.deviceId))
          .font({ size: 11 })
          .fontColor(TEXT)
          .selectedOptionFont({ size: 11 })
          .optionFont({ size: 11 })
          .backgroundColor('#0C1625')
          .borderRadius(8)
          .layoutWeight(1)
          .onSelect((indexValue: number) => {
            const next = action.clone();
            const device = this.devices[indexValue];
            if (device !== undefined) {
              next.deviceId = device.id;
              const props = propertiesFor(device.type);
              next.property = props[0].key;
              next.value = props[0].isBoolean ? 1 : props[0].min;
            }
            this.updateAction(index, next);
          })
        Select(this.propertyOptions(action.deviceId))
          .selected(this.propertyIndexOfAction(action))
          .value(propertyLabel(action.property))
          .font({ size: 11 })
          .fontColor(TEXT)
          .selectedOptionFont({ size: 11 })
          .optionFont({ size: 11 })
          .backgroundColor('#0C1625')
          .borderRadius(8)
          .layoutWeight(1)
          .onSelect((indexValue: number) => {
            const next = action.clone();
            const device = this.findDeviceById(next.deviceId);
            if (device !== null) {
              const props = propertiesFor(device.type);
              next.property = props[indexValue].key;
              next.value = props[indexValue].isBoolean ? 1 : props[indexValue].min;
            }
            this.updateAction(index, next);
          })
      }
      .width('100%')

      if (propertyMeta(action.property).isBoolean) {
        Row({ space: 8 }) {
          Button({ type: ButtonType.Normal }) {
            Text('开启')
              .fontSize(10)
              .fontColor(action.value === 1 ? BG : MUTED)
          }
          .layoutWeight(1)
          .height(32)
          .borderRadius(8)
          .backgroundColor(action.value === 1 ? ACCENT : '#0C1625')
          .onClick(() => {
            const next = action.clone();
            next.value = 1;
            this.updateAction(index, next);
          })
          Button({ type: ButtonType.Normal }) {
            Text('关闭')
              .fontSize(10)
              .fontColor(action.value === 0 ? BG : MUTED)
          }
          .layoutWeight(1)
          .height(32)
          .borderRadius(8)
          .backgroundColor(action.value === 0 ? RED : '#0C1625')
          .onClick(() => {
            const next = action.clone();
            next.value = 0;
            this.updateAction(index, next);
          })
        }
        .width('100%')
      } else {
        Row({ space: 8 }) {
          Slider({
            value: action.value,
            min: propertyMeta(action.property).min,
            max: propertyMeta(action.property).max,
            step: propertyMeta(action.property).step,
            style: SliderStyle.OutSet
          })
            .layoutWeight(1)
            .selectedColor(BLUE)
            .trackColor('#223450')
            .onChange((value: number) => {
              const next = action.clone();
              next.value = value;
              this.updateAction(index, next);
            })
          Text(formatPropertyValue(action.property, action.value))
            .fontSize(10)
            .fontColor(BLUE)
            .width(58)
            .textAlign(TextAlign.End)
        }
        .width('100%')
      }
    }
    .width('100%')
    .padding(10)
    .backgroundColor(CARD)
    .borderRadius(12)
    .border({ width: 1, color: BORDER })
  }

  private deviceOptions(): SelectOption[] {
    const options: SelectOption[] = [];
    for (let i = 0; i < this.devices.length; i++) {
      options.push({ value: this.devices[i].name });
    }
    return options;
  }

  private propertyOptions(deviceId: string): SelectOption[] {
    const device = this.findDeviceById(deviceId);
    const options: SelectOption[] = [];
    if (device === null) {
      return options;
    }
    const props = propertiesFor(device.type);
    for (let i = 0; i < props.length; i++) {
      options.push({ value: props[i].label });
    }
    return options;
  }

  private deviceIndex(deviceId: string): number {
    for (let i = 0; i < this.devices.length; i++) {
      if (this.devices[i].id === deviceId) {
        return i;
      }
    }
    return 0;
  }

  private propertyIndexOfAction(action: RuleAction): number {
    const device = this.findDeviceById(action.deviceId);
    if (device === null) {
      return 0;
    }
    return propertyIndexOf(device.type, action.property);
  }

  @Builder
  ConfirmOverlay() {
    Column() {
      Column({ space: 10 }) {
        Text(this.confirmKind === 'logs' ? '清空执行日志？' : '删除这条规则？')
          .fontSize(16)
          .fontWeight(FontWeight.Bold)
          .fontColor(TEXT)
        Text(this.confirmKind === 'logs' ? '清空后无法恢复，规则和设备状态不受影响。' :
          '删除后规则不再参与联动，历史日志仍会保留。')
          .fontSize(10)
          .fontColor(MUTED)
          .lineHeight(16)
        Row({ space: 10 }) {
          Button({ type: ButtonType.Normal }) {
            Text('取消')
              .fontSize(12)
              .fontColor(MUTED)
          }
          .layoutWeight(1)
          .height(38)
          .borderRadius(10)
          .backgroundColor(CARD)
          .onClick(() => {
            this.showConfirm = false;
          })
          Button({ type: ButtonType.Normal }) {
            Text('确认')
              .fontSize(12)
              .fontColor(BG)
              .fontWeight(FontWeight.Bold)
          }
          .layoutWeight(1)
          .height(38)
          .borderRadius(10)
          .backgroundColor(RED)
          .onClick(() => {
            this.applyConfirm();
          })
        }
        .width('100%')
      }
      .width('82%')
      .padding(18)
      .backgroundColor(CARD_HI)
      .borderRadius(18)
      .border({ width: 1, color: BORDER })
    }
    .width('100%')
    .height('100%')
    .justifyContent(FlexAlign.Center)
    .backgroundColor('#B3000000')
  }

  @Builder
  ScenarioInputOverlay() {
    Column() {
      Column({ space: 10 }) {
        Text('保存为新场景')
          .fontSize(16)
          .fontWeight(FontWeight.Bold)
          .fontColor(TEXT)
        Text('当前环境数值与 4 台设备状态会一起保存。')
          .fontSize(10)
          .fontColor(MUTED)
        TextInput({ text: this.newScenarioName, placeholder: '场景名称' })
          .height(40)
          .fontSize(12)
          .fontColor(TEXT)
          .backgroundColor('#0C1625')
          .borderRadius(8)
          .onChange((value: string) => {
            this.newScenarioName = value;
          })
        Row({ space: 10 }) {
          Button({ type: ButtonType.Normal }) {
            Text('取消')
              .fontSize(12)
              .fontColor(MUTED)
          }
          .layoutWeight(1)
          .height(38)
          .borderRadius(10)
          .backgroundColor(CARD)
          .onClick(() => {
            this.showScenarioInput = false;
          })
          Button({ type: ButtonType.Normal }) {
            Text('保存')
              .fontSize(12)
              .fontColor(BG)
              .fontWeight(FontWeight.Bold)
          }
          .layoutWeight(1)
          .height(38)
          .borderRadius(10)
          .backgroundColor(ACCENT)
          .onClick(() => {
            this.saveScenario();
          })
        }
        .width('100%')
      }
      .width('84%')
      .padding(18)
      .backgroundColor(CARD_HI)
      .borderRadius(18)
      .border({ width: 1, color: BORDER })
    }
    .width('100%')
    .height('100%')
    .justifyContent(FlexAlign.Center)
    .backgroundColor('#B3000000')
  }

  @Builder
  ToastView() {
    Row({ space: 8 }) {
      Text('●')
        .fontSize(7)
        .fontColor(ACCENT)
      Text(this.toastText)
        .fontSize(11)
        .fontColor(TEXT)
        .maxLines(2)
    }
    .padding({ left: 14, right: 14, top: 10, bottom: 10 })
    .backgroundColor('#E6121F33')
    .borderRadius(20)
    .border({ width: 1, color: '#2E4B63' })
    .shadow({ radius: 16, color: '#66000000', offsetY: 4 })
    .margin({ bottom: 82 })
  }

  build() {
    Stack({ alignContent: Alignment.Bottom }) {
      Column() {
        this.Header()
        Stack({ alignContent: Alignment.Top }) {
          if (!this.ready) {
            Column({ space: 10 }) {
              LoadingProgress()
                .width(36)
                .height(36)
                .color(ACCENT)
              Text('正在恢复上次进度…')
                .fontSize(10)
                .fontColor(DIM)
            }
            .width('100%')
            .height('100%')
            .justifyContent(FlexAlign.Center)
          } else if (this.activeTab === 0) {
            this.Dashboard()
          } else if (this.activeTab === 1) {
            this.RulesPage()
          } else if (this.activeTab === 2) {
            this.ScenariosPage()
          } else {
            this.LogsPage()
          }
        }
        .layoutWeight(1)
        .width('100%')
        this.BottomNav()
      }
      .width('100%')
      .height('100%')
      .backgroundColor(BG)

      if (this.toastVisible) {
        this.ToastView()
      }
      if (this.showEditor) {
        this.EditorOverlay()
      }
      if (this.showConfirm) {
        this.ConfirmOverlay()
      }
      if (this.showScenarioInput) {
        this.ScenarioInputOverlay()
      }
    }
    .width('100%')
    .height('100%')
    .backgroundColor(BG)
  }
}
