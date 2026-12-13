'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');

const {
  AutomationRule, CompareOp, Condition, DeviceProperty, DeviceState, DeviceType, EnvState, MatchMode,
  Metric, RuleAction, Scenario
} = require('./build/model/Models.js');
const {
  createDefaultDevices, createDefaultRules, createDefaultScenarios, DEVICE_AC, DEVICE_CURTAIN,
  DEVICE_HUMIDIFIER, DEVICE_LIGHT
} = require('./build/model/Defaults.js');
const { runRules, sortRules, validateRule, ruleMatches } = require('./build/logic/RuleEngine.js');
const { StateCodec, seedState } = require('./build/logic/StateCodec.js');

function deviceOf(devices, id) {
  return devices.find((device) => device.id === id);
}

test('01 正常：夏夜场景命中高温与暗光规则', () => {
  const devices = createDefaultDevices();
  const env = new EnvState(31, 76, 60);
  const result = runRules(createDefaultRules(), devices, env, '夏夜闷热', 1700000000000);

  assert.equal(result.log.matchedRules.length, 3);
  assert.equal(result.changed, 4);
  assert.equal(deviceOf(result.devices, DEVICE_AC).power, true);
  assert.equal(deviceOf(result.devices, DEVICE_AC).targetTemp, 24);
  assert.equal(deviceOf(result.devices, DEVICE_LIGHT).power, true);
  assert.equal(deviceOf(result.devices, DEVICE_LIGHT).brightness, 70);
});

test('02 正常：双条件规则同时满足时关闭窗帘', () => {
  const devices = createDefaultDevices();
  const result = runRules(createDefaultRules(), devices, new EnvState(33, 50, 900), '盛夏午后', 1700000000001);

  assert.equal(deviceOf(result.devices, DEVICE_CURTAIN).openPercent, 0);
  assert.equal(deviceOf(result.devices, DEVICE_AC).power, true);
  assert.equal(result.log.conflicts.length, 0);
  const shade = result.log.matchedRules.find((rule) => rule.id === 'rule_sun_shade');
  assert.ok(shade, '双条件规则应命中');
});

test('03 边界：温度恰好 28°C 不触发“大于 28”规则', () => {
  const devices = createDefaultDevices();
  const rules = createDefaultRules().filter((rule) => rule.id === 'rule_high_temp');
  const atBoundary = runRules(rules, devices, new EnvState(28, 60, 500), '边界', 1700000000002);
  assert.equal(atBoundary.log.matchedRules.length, 0);

  const above = runRules(rules, devices, new EnvState(28.5, 60, 500), '边界+', 1700000000003);
  assert.equal(above.log.matchedRules.length, 1);
});

test('04 边界：光照 80 lux 不触发“小于 80”规则，79 lux 触发', () => {
  const rule = createDefaultRules().find((item) => item.id === 'rule_night_soft');
  assert.equal(ruleMatches(rule, new EnvState(25, 50, 80)), false);
  assert.equal(ruleMatches(rule, new EnvState(25, 50, 79)), true);
});

test('05 正常：任一满足模式下单个条件即可命中', () => {
  const rule = new AutomationRule('rule_any', '任一条件', true, 5, MatchMode.ANY,
    [new Condition(Metric.TEMPERATURE, CompareOp.GT, 30), new Condition(Metric.HUMIDITY, CompareOp.GT, 80)],
    [new RuleAction(DEVICE_HUMIDIFIER, DeviceProperty.POWER, 1)]);
  assert.equal(ruleMatches(rule, new EnvState(31, 50, 500)), true);
  assert.equal(ruleMatches(rule, new EnvState(20, 85, 500)), true);
  assert.equal(ruleMatches(rule, new EnvState(20, 50, 500)), false);
});

test('06 异常/边界：停用规则不参与执行', () => {
  const rule = createDefaultRules().find((item) => item.id === 'rule_high_temp');
  rule.enabled = false;
  const result = runRules([rule], createDefaultDevices(), new EnvState(35, 50, 500), '停用', 1700000000004);
  assert.equal(result.log.matchedRules.length, 0);
  assert.equal(result.log.actions.length, 0);
  assert.match(result.log.note, /没有规则满足/);
});

test('07 冲突：同一设备属性被两条规则控制时高优先级胜出', () => {
  const devices = createDefaultDevices();
  const env = new EnvState(31, 76, 60);
  const result = runRules(createDefaultRules(), devices, env, '冲突', 1700000000005);

  assert.equal(result.log.conflicts.length, 1);
  const conflict = result.log.conflicts[0];
  assert.equal(conflict.property, DeviceProperty.BRIGHTNESS);
  assert.equal(conflict.winnerRuleId, 'rule_dark_light');
  assert.equal(conflict.winnerValue, 70);
  assert.equal(conflict.losers[0].ruleId, 'rule_night_soft');
  assert.equal(conflict.losers[0].value, 20);
  assert.equal(deviceOf(result.devices, DEVICE_LIGHT).brightness, 70);
});

test('08 冲突：同优先级按规则 ID 稳定裁决', () => {
  const devices = createDefaultDevices();
  const first = new AutomationRule('rule_a', 'A', true, 6, MatchMode.ALL,
    [new Condition(Metric.LIGHT, CompareOp.LT, 100)],
    [new RuleAction(DEVICE_LIGHT, DeviceProperty.BRIGHTNESS, 30)]);
  const second = new AutomationRule('rule_b', 'B', true, 6, MatchMode.ALL,
    [new Condition(Metric.LIGHT, CompareOp.LT, 100)],
    [new RuleAction(DEVICE_LIGHT, DeviceProperty.BRIGHTNESS, 90)]);
  const result = runRules([second, first], devices, new EnvState(25, 50, 50), '同级', 1700000000006);

  assert.equal(result.log.conflicts[0].winnerRuleId, 'rule_a');
  assert.equal(deviceOf(result.devices, DEVICE_LIGHT).brightness, 30);
});

test('09 异常：规则校验拦截空名称、越界优先级、重复动作和非法阈值', () => {
  const devices = createDefaultDevices();
  const rule = new AutomationRule('bad', '  ', true, 0, MatchMode.ALL,
    [new Condition(Metric.TEMPERATURE, CompareOp.GT, 99)],
    [
      new RuleAction(DEVICE_LIGHT, DeviceProperty.POWER, 1),
      new RuleAction(DEVICE_LIGHT, DeviceProperty.POWER, 0)
    ]);
  const errors = validateRule(rule, devices);
  assert.ok(errors.some((item) => item.includes('名称')));
  assert.ok(errors.some((item) => item.includes('优先级')));
  assert.ok(errors.some((item) => item.includes('阈值')));
  assert.ok(errors.some((item) => item.includes('重复控制')));
});

test('10 正常：持久化快照可完整往返', () => {
  const state = seedState();
  const env = new EnvState(33, 50, 900);
  const result = runRules(state.rules, state.devices, env, '盛夏午后', 1700000000007);
  state.devices = result.devices;
  state.env = env;
  state.logs = [result.log];
  const raw = StateCodec.encode(state);
  const restored = StateCodec.decode(raw);

  assert.ok(restored);
  assert.equal(restored.rules.length, 5);
  assert.equal(restored.devices.length, 4);
  assert.equal(restored.scenarios.length, 3);
  assert.equal(restored.logs.length, 1);
  assert.equal(restored.logs[0].actions.length, 3);
  assert.equal(restored.env.temperature, 33);
  assert.equal(restored.env.light, 900);
  assert.equal(deviceOf(restored.devices, DEVICE_CURTAIN).openPercent, 0);
});

test('11 异常：损坏 JSON 和缺少规则字段时安全降级', () => {
  assert.equal(StateCodec.decode('{broken'), null);
  assert.equal(StateCodec.decode('{}'), null);
  assert.equal(StateCodec.decode(''), null);

  const noScenes = JSON.stringify({ version: 1, rules: [], devices: [], scenarios: [], logs: [] });
  const restored = StateCodec.decode(noScenes);
  assert.ok(restored);
  assert.equal(restored.scenarios.length, 3);
  assert.equal(restored.devices.length, 4);
});

test('12 边界：设备动作值会被限制在属性范围内', () => {
  const devices = createDefaultDevices();
  const rule = new AutomationRule('rule_clamp', '越界亮度', true, 9, MatchMode.ALL,
    [new Condition(Metric.LIGHT, CompareOp.LT, 300)],
    [new RuleAction(DEVICE_LIGHT, DeviceProperty.BRIGHTNESS, 200)]);
  const result = runRules([rule], devices, new EnvState(25, 50, 100), '限幅', 1700000000008);
  assert.equal(deviceOf(result.devices, DEVICE_LIGHT).brightness, 100);
  assert.equal(result.log.actions[0].after, 100);
});
