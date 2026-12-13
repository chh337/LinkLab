import {
  ActionRecord,
  AutomationRule,
  CompareOp,
  Condition,
  ConflictLoser,
  ConflictRecord,
  DeviceProperty,
  DeviceState,
  EnvState,
  findDevice,
  MatchMode,
  MatchedRule,
  Metric,
  metricMeta,
  propertyLabel,
  propertyMeta,
  RuleAction,
  RunLog,
  RunResult
} from '../model/Models';

class Proposal {
  rule: AutomationRule;
  action: RuleAction;
  sequence: number;

  constructor(rule: AutomationRule, action: RuleAction, sequence: number) {
    this.rule = rule;
    this.action = action;
    this.sequence = sequence;
  }

  key(): string {
    return `${this.action.deviceId}::${this.action.property}`;
  }
}

export function metricValue(env: EnvState, metric: Metric): number {
  if (metric === Metric.TEMPERATURE) {
    return env.temperature;
  }
  if (metric === Metric.HUMIDITY) {
    return env.humidity;
  }
  return env.light;
}

export function conditionMatches(condition: Condition, env: EnvState): boolean {
  const actual = metricValue(env, condition.metric);
  if (condition.op === CompareOp.GT) {
    return actual > condition.value;
  }
  if (condition.op === CompareOp.GTE) {
    return actual >= condition.value;
  }
  if (condition.op === CompareOp.LT) {
    return actual < condition.value;
  }
  return actual <= condition.value;
}

export function ruleMatches(rule: AutomationRule, env: EnvState): boolean {
  if (rule.conditions.length === 0) {
    return false;
  }
  let matched = 0;
  for (let i = 0; i < rule.conditions.length; i++) {
    if (conditionMatches(rule.conditions[i], env)) {
      matched++;
    }
  }
  if (rule.matchMode === MatchMode.ALL) {
    return matched === rule.conditions.length;
  }
  return matched > 0;
}

export function sortRules(rules: AutomationRule[]): AutomationRule[] {
  const sorted: AutomationRule[] = [];
  for (let i = 0; i < rules.length; i++) {
    sorted.push(rules[i]);
  }
  sorted.sort((a: AutomationRule, b: AutomationRule): number => {
    if (a.priority !== b.priority) {
      return b.priority - a.priority;
    }
    if (a.id < b.id) {
      return -1;
    }
    if (a.id > b.id) {
      return 1;
    }
    return 0;
  });
  return sorted;
}

function sameValue(left: number, right: number): boolean {
  return Math.abs(left - right) < 0.0001;
}

function resolveConflicts(proposals: Proposal[], devices: DeviceState[]): ConflictRecord[] {
  const groups: Map<string, Proposal[]> = new Map<string, Proposal[]>();
  for (let i = 0; i < proposals.length; i++) {
    const key = proposals[i].key();
    const group = groups.get(key);
    if (group === undefined) {
      groups.set(key, [proposals[i]]);
    } else {
      group.push(proposals[i]);
    }
  }

  const conflicts: ConflictRecord[] = [];
  groups.forEach((group: Proposal[]) => {
    if (group.length < 2) {
      return;
    }
    const winner = group[0];
    const losers: ConflictLoser[] = [];
    let hasDifferentValue = false;
    for (let i = 1; i < group.length; i++) {
      if (!sameValue(group[i].action.value, winner.action.value)) {
        hasDifferentValue = true;
        losers.push(new ConflictLoser(group[i].rule.id, group[i].rule.name, group[i].rule.priority,
          group[i].action.value));
      }
    }
    if (!hasDifferentValue) {
      return;
    }
    const device = findDevice(devices, winner.action.deviceId);
    const deviceText = device === null ? winner.action.deviceId : device.name;
    const loserText: string[] = [];
    for (let i = 0; i < losers.length; i++) {
      loserText.push(`${losers[i].ruleName}(${formatPropertyValue(winner.action.property, losers[i].value)})`);
    }
    const reason = `「${winner.rule.name}」优先级 ${winner.rule.priority}，高于「${losers[0].ruleName}」的 ` +
      `${losers[0].priority}；${winner.rule.name} 胜出，压制 ${loserText.join('、')}`;
    conflicts.push(new ConflictRecord(winner.action.deviceId, deviceText, winner.action.property,
      winner.rule.id, winner.rule.name, winner.action.value, losers, reason));
  });
  return conflicts;
}

function chooseWinners(proposals: Proposal[]): Map<string, Proposal> {
  const winners: Map<string, Proposal> = new Map<string, Proposal>();
  for (let i = 0; i < proposals.length; i++) {
    const key = proposals[i].key();
    if (!winners.has(key)) {
      winners.set(key, proposals[i]);
    }
  }
  return winners;
}

export function formatPropertyValue(property: DeviceProperty, value: number): string {
  if (property === DeviceProperty.POWER) {
    return value === 1 ? '开启' : '关闭';
  }
  const meta = propertyMeta(property);
  return `${Math.round(value)}${meta.unit}`;
}

export function actionSummary(action: RuleAction, devices: DeviceState[]): string {
  const device = findDevice(devices, action.deviceId);
  const name = device === null ? '未知设备' : device.name;
  return `${name} ${propertyLabel(action.property)} → ${formatPropertyValue(action.property, action.value)}`;
}

export function runRules(rules: AutomationRule[], devices: DeviceState[], env: EnvState, scenarioName: string,
  now: number): RunResult {
  const working: DeviceState[] = [];
  for (let i = 0; i < devices.length; i++) {
    working.push(devices[i].clone());
  }

  const activeRules = sortRules(rules.filter((rule: AutomationRule) => rule.enabled));
  const matchedRules: MatchedRule[] = [];
  const proposals: Proposal[] = [];
  let sequence = 0;
  for (let i = 0; i < activeRules.length; i++) {
    const rule = activeRules[i];
    if (!ruleMatches(rule, env)) {
      continue;
    }
    matchedRules.push(new MatchedRule(rule.id, rule.name, rule.priority));
    for (let j = 0; j < rule.actions.length; j++) {
      proposals.push(new Proposal(rule, rule.actions[j], sequence));
      sequence++;
    }
  }

  const conflicts = resolveConflicts(proposals, working);
  const winners = chooseWinners(proposals);
  const actions: ActionRecord[] = [];
  let changed = 0;
  let order = 1;
  for (let i = 0; i < proposals.length; i++) {
    const proposal = proposals[i];
    const winner = winners.get(proposal.key());
    if (winner === undefined || winner !== proposal) {
      continue;
    }
    const device = findDevice(working, proposal.action.deviceId);
    if (device === null) {
      continue;
    }
    const before = device.getProperty(proposal.action.property);
    device.setProperty(proposal.action.property, proposal.action.value);
    const after = device.getProperty(proposal.action.property);
    if (!sameValue(before, after)) {
      changed++;
    }
    actions.push(new ActionRecord(order, proposal.rule.id, proposal.rule.name, device.id, device.name,
      proposal.action.property, before, after));
    order++;
  }

  let note = '执行完成';
  if (matchedRules.length === 0) {
    note = '没有规则满足当前环境条件';
  } else if (conflicts.length > 0) {
    note = `命中 ${matchedRules.length} 条规则，按优先级处理 ${conflicts.length} 处冲突`;
  } else {
    note = `命中 ${matchedRules.length} 条规则，无控制冲突`;
  }

  const log = new RunLog(`log_${now}`, now, scenarioName, env.clone(), matchedRules, conflicts, actions, note);
  return new RunResult(working, log, changed);
}

export function validateRule(rule: AutomationRule, devices: DeviceState[]): string[] {
  const errors: string[] = [];
  const name = rule.name.trim();
  if (name.length === 0) {
    errors.push('规则名称不能为空');
  } else if (name.length > 24) {
    errors.push('规则名称不能超过 24 个字符');
  }
  if (!Number.isInteger(rule.priority) || rule.priority < 1 || rule.priority > 10) {
    errors.push('优先级必须是 1 至 10 的整数');
  }
  if (rule.conditions.length === 0) {
    errors.push('至少需要 1 个条件');
  } else if (rule.conditions.length > 3) {
    errors.push('最多支持 3 个条件');
  }
  if (rule.actions.length === 0) {
    errors.push('至少需要 1 个设备动作');
  } else if (rule.actions.length > 4) {
    errors.push('最多支持 4 个设备动作');
  }

  const conditionKeys: string[] = [];
  for (let i = 0; i < rule.conditions.length; i++) {
    const condition = rule.conditions[i];
    const meta = metricMeta(condition.metric);
    if (condition.value < meta.min || condition.value > meta.max) {
      errors.push(`${meta.label}阈值应在 ${meta.min} 至 ${meta.max}${meta.unit} 之间`);
    }
    if (conditionKeys.indexOf(condition.metric) >= 0) {
      errors.push(`${meta.label}条件重复`);
    }
    conditionKeys.push(condition.metric);
  }

  const actionKeys: string[] = [];
  for (let i = 0; i < rule.actions.length; i++) {
    const action = rule.actions[i];
    const device = findDevice(devices, action.deviceId);
    if (device === null) {
      errors.push('动作引用了不存在的设备');
      continue;
    }
    const meta = propertyMeta(action.property);
    if (action.value < meta.min || action.value > meta.max) {
      errors.push(`${device.name}的${meta.label}应在 ${meta.min} 至 ${meta.max}${meta.unit} 之间`);
    }
    const key = `${action.deviceId}::${action.property}`;
    if (actionKeys.indexOf(key) >= 0) {
      errors.push(`${device.name}的${meta.label}被重复控制`);
    }
    actionKeys.push(key);
  }
  return errors;
}
