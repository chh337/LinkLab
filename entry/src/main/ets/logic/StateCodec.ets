import {
  ActionRecord,
  AutomationRule,
  Condition,
  ConflictLoser,
  ConflictRecord,
  DeviceState,
  EnvState,
  MatchedRule,
  PersistedState,
  RunLog,
  RuleAction,
  Scenario,
  compareFromString,
  deviceTypeFromString,
  matchModeFromString,
  metricFromString,
  propertyFromString
} from '../model/Models';
import { createDefaultDevices, createDefaultRules, createDefaultScenarios } from '../model/Defaults';

export const STATE_KEY = 'linklab_state_v1';
export const STATE_VERSION = 1;

interface EnvJson {
  temperature?: number;
  humidity?: number;
  light?: number;
}

interface ConditionJson {
  metric?: string;
  op?: string;
  value?: number;
}

interface ActionJson {
  deviceId?: string;
  property?: string;
  value?: number;
}

interface RuleJson {
  id?: string;
  name?: string;
  enabled?: boolean;
  priority?: number;
  matchMode?: string;
  conditions?: ConditionJson[];
  actions?: ActionJson[];
}

interface DeviceJson {
  id?: string;
  name?: string;
  type?: string;
  power?: boolean;
  brightness?: number;
  targetTemp?: number;
  openPercent?: number;
  level?: number;
}

interface ScenarioJson {
  id?: string;
  name?: string;
  description?: string;
  builtin?: boolean;
  env?: EnvJson;
  devices?: DeviceJson[];
}

interface MatchedRuleJson {
  id?: string;
  name?: string;
  priority?: number;
}

interface LoserJson {
  ruleId?: string;
  ruleName?: string;
  priority?: number;
  value?: number;
}

interface ConflictJson {
  deviceId?: string;
  deviceName?: string;
  property?: string;
  winnerRuleId?: string;
  winnerRuleName?: string;
  winnerValue?: number;
  losers?: LoserJson[];
  reason?: string;
}

interface ActionRecordJson {
  order?: number;
  ruleId?: string;
  ruleName?: string;
  deviceId?: string;
  deviceName?: string;
  property?: string;
  before?: number;
  after?: number;
}

interface LogJson {
  id?: string;
  timestamp?: number;
  scenarioName?: string;
  env?: EnvJson;
  matchedRules?: MatchedRuleJson[];
  conflicts?: ConflictJson[];
  actions?: ActionRecordJson[];
  note?: string;
}

interface StateJson {
  version?: number;
  rules?: RuleJson[];
  devices?: DeviceJson[];
  scenarios?: ScenarioJson[];
  logs?: LogJson[];
  env?: EnvJson;
  activeScenarioId?: string;
  autoRun?: boolean;
}

function numberOr(value: number | undefined, fallback: number): number {
  if (value === undefined || Number.isNaN(value)) {
    return fallback;
  }
  return value;
}

function stringOr(value: string | undefined, fallback: string): string {
  if (value === undefined || value.length === 0) {
    return fallback;
  }
  return value;
}

function decodeEnv(raw: EnvJson | undefined): EnvState {
  if (raw === undefined) {
    return new EnvState(28, 60, 500);
  }
  return new EnvState(numberOr(raw.temperature, 28), numberOr(raw.humidity, 60), numberOr(raw.light, 500));
}

function decodeDevice(raw: DeviceJson): DeviceState {
  return new DeviceState(stringOr(raw.id, 'dev_unknown'), stringOr(raw.name, '未知设备'),
    deviceTypeFromString(stringOr(raw.type, 'light')), raw.power === true, numberOr(raw.brightness, 50),
    numberOr(raw.targetTemp, 26), numberOr(raw.openPercent, 100), numberOr(raw.level, 1));
}

function decodeRule(raw: RuleJson): AutomationRule {
  const conditions: Condition[] = [];
  const rawConditions = raw.conditions;
  if (rawConditions !== undefined) {
    for (let i = 0; i < rawConditions.length; i++) {
      const item = rawConditions[i];
      conditions.push(new Condition(metricFromString(stringOr(item.metric, 'temperature')),
        compareFromString(stringOr(item.op, 'gt')), numberOr(item.value, 0)));
    }
  }
  const actions: RuleAction[] = [];
  const rawActions = raw.actions;
  if (rawActions !== undefined) {
    for (let i = 0; i < rawActions.length; i++) {
      const item = rawActions[i];
      actions.push(new RuleAction(stringOr(item.deviceId, 'dev_unknown'),
        propertyFromString(stringOr(item.property, 'power')), numberOr(item.value, 0)));
    }
  }
  return new AutomationRule(stringOr(raw.id, `rule_${Date.now()}`), stringOr(raw.name, '未命名规则'),
    raw.enabled !== false, numberOr(raw.priority, 5), matchModeFromString(stringOr(raw.matchMode, 'all')),
    conditions, actions);
}

function decodeScenario(raw: ScenarioJson): Scenario {
  const devices: DeviceState[] = [];
  const rawDevices = raw.devices;
  if (rawDevices !== undefined) {
    for (let i = 0; i < rawDevices.length; i++) {
      devices.push(decodeDevice(rawDevices[i]));
    }
  }
  return new Scenario(stringOr(raw.id, `scene_${Date.now()}`), stringOr(raw.name, '未命名场景'),
    stringOr(raw.description, ''), raw.builtin === true, decodeEnv(raw.env),
    devices.length > 0 ? devices : createDefaultDevices());
}

function decodeLog(raw: LogJson): RunLog {
  const matched: MatchedRule[] = [];
  const rawMatched = raw.matchedRules;
  if (rawMatched !== undefined) {
    for (let i = 0; i < rawMatched.length; i++) {
      const item = rawMatched[i];
      matched.push(new MatchedRule(stringOr(item.id, ''), stringOr(item.name, '规则'), numberOr(item.priority, 0)));
    }
  }
  const conflicts: ConflictRecord[] = [];
  const rawConflicts = raw.conflicts;
  if (rawConflicts !== undefined) {
    for (let i = 0; i < rawConflicts.length; i++) {
      const item = rawConflicts[i];
      const losers: ConflictLoser[] = [];
      const rawLosers = item.losers;
      if (rawLosers !== undefined) {
        for (let j = 0; j < rawLosers.length; j++) {
          const loser = rawLosers[j];
          losers.push(new ConflictLoser(stringOr(loser.ruleId, ''), stringOr(loser.ruleName, '规则'),
            numberOr(loser.priority, 0), numberOr(loser.value, 0)));
        }
      }
      conflicts.push(new ConflictRecord(stringOr(item.deviceId, ''), stringOr(item.deviceName, '设备'),
        propertyFromString(stringOr(item.property, 'power')), stringOr(item.winnerRuleId, ''),
        stringOr(item.winnerRuleName, '规则'), numberOr(item.winnerValue, 0), losers,
        stringOr(item.reason, '')));
    }
  }
  const actions: ActionRecord[] = [];
  const rawActions = raw.actions;
  if (rawActions !== undefined) {
    for (let i = 0; i < rawActions.length; i++) {
      const item = rawActions[i];
      actions.push(new ActionRecord(numberOr(item.order, i + 1), stringOr(item.ruleId, ''),
        stringOr(item.ruleName, '规则'), stringOr(item.deviceId, ''), stringOr(item.deviceName, '设备'),
        propertyFromString(stringOr(item.property, 'power')), numberOr(item.before, 0), numberOr(item.after, 0)));
    }
  }
  return new RunLog(stringOr(raw.id, `log_${Date.now()}`), numberOr(raw.timestamp, Date.now()),
    stringOr(raw.scenarioName, '手动演练'), decodeEnv(raw.env), matched, conflicts, actions,
    stringOr(raw.note, '历史记录'));
}

export class StateCodec {
  static encode(state: PersistedState): string {
    return JSON.stringify(state);
  }

  static decode(raw: string): PersistedState | null {
    if (raw.length === 0) {
      return null;
    }
    let parsed: StateJson;
    try {
      parsed = JSON.parse(raw) as StateJson;
    } catch (error) {
      return null;
    }
    if (parsed === null || parsed === undefined) {
      return null;
    }
    const rawRules = parsed.rules;
    const rawDevices = parsed.devices;
    if (rawRules === undefined || rawDevices === undefined) {
      return null;
    }

    const rules: AutomationRule[] = [];
    for (let i = 0; i < rawRules.length; i++) {
      rules.push(decodeRule(rawRules[i]));
    }
    const devices: DeviceState[] = [];
    for (let i = 0; i < rawDevices.length; i++) {
      devices.push(decodeDevice(rawDevices[i]));
    }
    const scenarios: Scenario[] = [];
    const rawScenarios = parsed.scenarios;
    if (rawScenarios !== undefined) {
      for (let i = 0; i < rawScenarios.length; i++) {
        scenarios.push(decodeScenario(rawScenarios[i]));
      }
    }
    if (scenarios.length < 2) {
      scenarios.length = 0;
      const fallback = createDefaultScenarios();
      for (let i = 0; i < fallback.length; i++) {
        scenarios.push(fallback[i]);
      }
    }
    const logs: RunLog[] = [];
    const rawLogs = parsed.logs;
    if (rawLogs !== undefined) {
      for (let i = 0; i < rawLogs.length && logs.length < 50; i++) {
        logs.push(decodeLog(rawLogs[i]));
      }
    }
    const scenarioId = stringOr(parsed.activeScenarioId, 'scene_summer_night');
    let fallbackEnv = new EnvState(28, 60, 500);
    for (let i = 0; i < scenarios.length; i++) {
      if (scenarios[i].id === scenarioId) {
        fallbackEnv = scenarios[i].env.clone();
      }
    }
    const env = parsed.env === undefined ? fallbackEnv : decodeEnv(parsed.env);
    return new PersistedState(numberOr(parsed.version, STATE_VERSION), rules,
      devices.length > 0 ? devices : createDefaultDevices(), scenarios, logs, env, scenarioId,
      parsed.autoRun === true);
  }
}

export function seedState(): PersistedState {
  const scenarios = createDefaultScenarios();
  return new PersistedState(STATE_VERSION, createDefaultRules(), createDefaultDevices(), scenarios,
    [], scenarios[0].env.clone(), scenarios[0].id, false);
}
