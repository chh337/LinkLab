/**
 * LinkLab 领域模型。
 *
 * 所有可持久化对象都提供 clone()/fromJson()，保证 UI 状态、规则引擎和
 * Preferences 序列化使用同一套结构，避免"界面正常但重启丢数据"。
 */

export enum Metric {
  TEMPERATURE = 'temperature',
  HUMIDITY = 'humidity',
  LIGHT = 'light'
}

export enum CompareOp {
  GT = 'gt',
  GTE = 'gte',
  LT = 'lt',
  LTE = 'lte'
}

export enum MatchMode {
  ALL = 'all',
  ANY = 'any'
}

export enum DeviceType {
  LIGHT = 'light',
  AC = 'ac',
  CURTAIN = 'curtain',
  HUMIDIFIER = 'humidifier'
}

export enum DeviceProperty {
  POWER = 'power',
  BRIGHTNESS = 'brightness',
  TARGET_TEMP = 'targetTemp',
  OPEN_PERCENT = 'openPercent',
  LEVEL = 'level'
}

export function metricFromString(value: string): Metric {
  if (value === Metric.HUMIDITY) {
    return Metric.HUMIDITY;
  }
  if (value === Metric.LIGHT) {
    return Metric.LIGHT;
  }
  return Metric.TEMPERATURE;
}

export function compareFromString(value: string): CompareOp {
  if (value === CompareOp.GTE) {
    return CompareOp.GTE;
  }
  if (value === CompareOp.LT) {
    return CompareOp.LT;
  }
  if (value === CompareOp.LTE) {
    return CompareOp.LTE;
  }
  return CompareOp.GT;
}

export function matchModeFromString(value: string): MatchMode {
  return value === MatchMode.ANY ? MatchMode.ANY : MatchMode.ALL;
}

export function deviceTypeFromString(value: string): DeviceType {
  if (value === DeviceType.AC) {
    return DeviceType.AC;
  }
  if (value === DeviceType.CURTAIN) {
    return DeviceType.CURTAIN;
  }
  if (value === DeviceType.HUMIDIFIER) {
    return DeviceType.HUMIDIFIER;
  }
  return DeviceType.LIGHT;
}

export function propertyFromString(value: string): DeviceProperty {
  if (value === DeviceProperty.BRIGHTNESS) {
    return DeviceProperty.BRIGHTNESS;
  }
  if (value === DeviceProperty.TARGET_TEMP) {
    return DeviceProperty.TARGET_TEMP;
  }
  if (value === DeviceProperty.OPEN_PERCENT) {
    return DeviceProperty.OPEN_PERCENT;
  }
  if (value === DeviceProperty.LEVEL) {
    return DeviceProperty.LEVEL;
  }
  return DeviceProperty.POWER;
}

export function clamp(value: number, min: number, max: number): number {
  if (value < min) {
    return min;
  }
  if (value > max) {
    return max;
  }
  return value;
}

export class MetricMeta {
  key: Metric;
  label: string;
  unit: string;
  min: number;
  max: number;
  step: number;
  icon: string;
  color: string;

  constructor(key: Metric, label: string, unit: string, min: number, max: number, step: number, icon: string,
    color: string) {
    this.key = key;
    this.label = label;
    this.unit = unit;
    this.min = min;
    this.max = max;
    this.step = step;
    this.icon = icon;
    this.color = color;
  }
}

export const METRICS: MetricMeta[] = [
  new MetricMeta(Metric.TEMPERATURE, '温度', '°C', 10, 38, 0.5, 'T', '#FFB86B'),
  new MetricMeta(Metric.HUMIDITY, '湿度', '%', 20, 90, 1, 'H', '#62D0FF'),
  new MetricMeta(Metric.LIGHT, '光照', 'lux', 0, 2000, 10, 'L', '#F5E06E')
];

export function metricMeta(metric: Metric): MetricMeta {
  for (let i = 0; i < METRICS.length; i++) {
    if (METRICS[i].key === metric) {
      return METRICS[i];
    }
  }
  return METRICS[0];
}

export function metricLabel(metric: Metric): string {
  return metricMeta(metric).label;
}

export function opLabel(op: CompareOp): string {
  if (op === CompareOp.GT) {
    return '>';
  }
  if (op === CompareOp.GTE) {
    return '≥';
  }
  if (op === CompareOp.LT) {
    return '<';
  }
  return '≤';
}

export function matchModeLabel(mode: MatchMode): string {
  return mode === MatchMode.ALL ? '全部满足' : '任一满足';
}

export class PropertyMeta {
  key: DeviceProperty;
  label: string;
  unit: string;
  min: number;
  max: number;
  step: number;
  isBoolean: boolean;

  constructor(key: DeviceProperty, label: string, unit: string, min: number, max: number, step: number,
    isBoolean: boolean) {
    this.key = key;
    this.label = label;
    this.unit = unit;
    this.min = min;
    this.max = max;
    this.step = step;
    this.isBoolean = isBoolean;
  }
}

export const PROPERTIES: PropertyMeta[] = [
  new PropertyMeta(DeviceProperty.POWER, '开关', '', 0, 1, 1, true),
  new PropertyMeta(DeviceProperty.BRIGHTNESS, '亮度', '%', 0, 100, 5, false),
  new PropertyMeta(DeviceProperty.TARGET_TEMP, '设定温度', '°C', 16, 30, 1, false),
  new PropertyMeta(DeviceProperty.OPEN_PERCENT, '开合度', '%', 0, 100, 5, false),
  new PropertyMeta(DeviceProperty.LEVEL, '档位', '档', 1, 3, 1, false)
];

export function propertyMeta(property: DeviceProperty): PropertyMeta {
  for (let i = 0; i < PROPERTIES.length; i++) {
    if (PROPERTIES[i].key === property) {
      return PROPERTIES[i];
    }
  }
  return PROPERTIES[0];
}

export function propertyLabel(property: DeviceProperty): string {
  return propertyMeta(property).label;
}

export class EnvState {
  temperature: number;
  humidity: number;
  light: number;

  constructor(temperature: number, humidity: number, light: number) {
    this.temperature = temperature;
    this.humidity = humidity;
    this.light = light;
  }

  clone(): EnvState {
    return new EnvState(this.temperature, this.humidity, this.light);
  }
}

export class Condition {
  metric: Metric;
  op: CompareOp;
  value: number;

  constructor(metric: Metric, op: CompareOp, value: number) {
    this.metric = metric;
    this.op = op;
    this.value = value;
  }

  clone(): Condition {
    return new Condition(this.metric, this.op, this.value);
  }

  describe(): string {
    return `${metricLabel(this.metric)} ${opLabel(this.op)} ${this.value}${metricMeta(this.metric).unit}`;
  }
}

export class RuleAction {
  deviceId: string;
  property: DeviceProperty;
  value: number;

  constructor(deviceId: string, property: DeviceProperty, value: number) {
    this.deviceId = deviceId;
    this.property = property;
    this.value = value;
  }

  clone(): RuleAction {
    return new RuleAction(this.deviceId, this.property, this.value);
  }
}

export class AutomationRule {
  id: string;
  name: string;
  enabled: boolean;
  priority: number;
  matchMode: MatchMode;
  conditions: Condition[];
  actions: RuleAction[];

  constructor(id: string, name: string, enabled: boolean, priority: number, matchMode: MatchMode,
    conditions: Condition[], actions: RuleAction[]) {
    this.id = id;
    this.name = name;
    this.enabled = enabled;
    this.priority = priority;
    this.matchMode = matchMode;
    this.conditions = conditions;
    this.actions = actions;
  }

  clone(): AutomationRule {
    const conditions: Condition[] = [];
    for (let i = 0; i < this.conditions.length; i++) {
      conditions.push(this.conditions[i].clone());
    }
    const actions: RuleAction[] = [];
    for (let i = 0; i < this.actions.length; i++) {
      actions.push(this.actions[i].clone());
    }
    return new AutomationRule(this.id, this.name, this.enabled, this.priority, this.matchMode, conditions, actions);
  }

  summary(): string {
    if (this.conditions.length === 0) {
      return '未设置条件';
    }
    const parts: string[] = [];
    for (let i = 0; i < this.conditions.length; i++) {
      parts.push(this.conditions[i].describe());
    }
    return `如果 ${parts.join(this.matchMode === MatchMode.ALL ? ' 且 ' : ' 或 ')}`;
  }
}

export class DeviceState {
  id: string;
  name: string;
  type: DeviceType;
  power: boolean;
  brightness: number;
  targetTemp: number;
  openPercent: number;
  level: number;

  constructor(id: string, name: string, type: DeviceType, power: boolean, brightness: number, targetTemp: number,
    openPercent: number, level: number) {
    this.id = id;
    this.name = name;
    this.type = type;
    this.power = power;
    this.brightness = brightness;
    this.targetTemp = targetTemp;
    this.openPercent = openPercent;
    this.level = level;
  }

  clone(): DeviceState {
    return new DeviceState(this.id, this.name, this.type, this.power, this.brightness, this.targetTemp,
      this.openPercent, this.level);
  }

  getProperty(property: DeviceProperty): number {
    if (property === DeviceProperty.POWER) {
      return this.power ? 1 : 0;
    }
    if (property === DeviceProperty.BRIGHTNESS) {
      return this.brightness;
    }
    if (property === DeviceProperty.TARGET_TEMP) {
      return this.targetTemp;
    }
    if (property === DeviceProperty.OPEN_PERCENT) {
      return this.openPercent;
    }
    return this.level;
  }

  setProperty(property: DeviceProperty, value: number): void {
    const meta = propertyMeta(property);
    const safe = Math.round(clamp(value, meta.min, meta.max));
    if (property === DeviceProperty.POWER) {
      this.power = safe === 1;
    } else if (property === DeviceProperty.BRIGHTNESS) {
      this.brightness = safe;
    } else if (property === DeviceProperty.TARGET_TEMP) {
      this.targetTemp = safe;
    } else if (property === DeviceProperty.OPEN_PERCENT) {
      this.openPercent = safe;
    } else {
      this.level = safe;
    }
  }

  statusText(): string {
    if (!this.power && this.type !== DeviceType.CURTAIN) {
      return '已关闭';
    }
    if (this.type === DeviceType.LIGHT) {
      return `亮度 ${this.brightness}%`;
    }
    if (this.type === DeviceType.AC) {
      return `${this.targetTemp}°C`;
    }
    if (this.type === DeviceType.CURTAIN) {
      return `开合 ${this.openPercent}%`;
    }
    return `${this.level} 档`;
  }
}

export function findDevice(devices: DeviceState[], id: string): DeviceState | null {
  for (let i = 0; i < devices.length; i++) {
    if (devices[i].id === id) {
      return devices[i];
    }
  }
  return null;
}

export function deviceName(devices: DeviceState[], id: string): string {
  const device = findDevice(devices, id);
  return device === null ? '未知设备' : device.name;
}

export class Scenario {
  id: string;
  name: string;
  description: string;
  builtin: boolean;
  env: EnvState;
  devices: DeviceState[];

  constructor(id: string, name: string, description: string, builtin: boolean, env: EnvState,
    devices: DeviceState[]) {
    this.id = id;
    this.name = name;
    this.description = description;
    this.builtin = builtin;
    this.env = env;
    this.devices = devices;
  }

  clone(): Scenario {
    const copies: DeviceState[] = [];
    for (let i = 0; i < this.devices.length; i++) {
      copies.push(this.devices[i].clone());
    }
    return new Scenario(this.id, this.name, this.description, this.builtin, this.env.clone(), copies);
  }
}

export class MatchedRule {
  id: string;
  name: string;
  priority: number;

  constructor(id: string, name: string, priority: number) {
    this.id = id;
    this.name = name;
    this.priority = priority;
  }
}

export class ConflictLoser {
  ruleId: string;
  ruleName: string;
  priority: number;
  value: number;

  constructor(ruleId: string, ruleName: string, priority: number, value: number) {
    this.ruleId = ruleId;
    this.ruleName = ruleName;
    this.priority = priority;
    this.value = value;
  }
}

export class ConflictRecord {
  deviceId: string;
  deviceName: string;
  property: DeviceProperty;
  propertyLabel: string;
  winnerRuleId: string;
  winnerRuleName: string;
  winnerValue: number;
  losers: ConflictLoser[];
  reason: string;

  constructor(deviceId: string, deviceName: string, property: DeviceProperty, winnerRuleId: string,
    winnerRuleName: string, winnerValue: number, losers: ConflictLoser[], reason: string) {
    this.deviceId = deviceId;
    this.deviceName = deviceName;
    this.property = property;
    this.propertyLabel = propertyLabel(property);
    this.winnerRuleId = winnerRuleId;
    this.winnerRuleName = winnerRuleName;
    this.winnerValue = winnerValue;
    this.losers = losers;
    this.reason = reason;
  }
}

export class ActionRecord {
  order: number;
  ruleId: string;
  ruleName: string;
  deviceId: string;
  deviceName: string;
  property: DeviceProperty;
  propertyLabel: string;
  before: number;
  after: number;
  unit: string;

  constructor(order: number, ruleId: string, ruleName: string, deviceId: string, deviceName: string,
    property: DeviceProperty, before: number, after: number) {
    this.order = order;
    this.ruleId = ruleId;
    this.ruleName = ruleName;
    this.deviceId = deviceId;
    this.deviceName = deviceName;
    this.property = property;
    this.propertyLabel = propertyLabel(property);
    this.before = before;
    this.after = after;
    this.unit = propertyMeta(property).unit;
  }
}

export class RunLog {
  id: string;
  timestamp: number;
  scenarioName: string;
  env: EnvState;
  matchedRules: MatchedRule[];
  conflicts: ConflictRecord[];
  actions: ActionRecord[];
  note: string;

  constructor(id: string, timestamp: number, scenarioName: string, env: EnvState, matchedRules: MatchedRule[],
    conflicts: ConflictRecord[], actions: ActionRecord[], note: string) {
    this.id = id;
    this.timestamp = timestamp;
    this.scenarioName = scenarioName;
    this.env = env;
    this.matchedRules = matchedRules;
    this.conflicts = conflicts;
    this.actions = actions;
    this.note = note;
  }
}

export class RunResult {
  devices: DeviceState[];
  log: RunLog;
  changed: number;

  constructor(devices: DeviceState[], log: RunLog, changed: number) {
    this.devices = devices;
    this.log = log;
    this.changed = changed;
  }
}

export class PersistedState {
  version: number;
  rules: AutomationRule[];
  devices: DeviceState[];
  scenarios: Scenario[];
  logs: RunLog[];
  env: EnvState;
  activeScenarioId: string;
  autoRun: boolean;

  constructor(version: number, rules: AutomationRule[], devices: DeviceState[], scenarios: Scenario[],
    logs: RunLog[], env: EnvState, activeScenarioId: string, autoRun: boolean) {
    this.version = version;
    this.rules = rules;
    this.devices = devices;
    this.scenarios = scenarios;
    this.logs = logs;
    this.env = env;
    this.activeScenarioId = activeScenarioId;
    this.autoRun = autoRun;
  }
}
