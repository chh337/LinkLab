import { describe, it, expect } from '@ohos/hypium';

import {
  AutomationRule,
  CompareOp,
  Condition,
  DeviceProperty,
  EnvState,
  MatchMode,
  Metric,
  RuleAction
} from '../main/ets/model/Models';
import {
  createDefaultDevices,
  createDefaultRules,
  DEVICE_LIGHT
} from '../main/ets/model/Defaults';
import { runRules, ruleMatches, validateRule } from '../main/ets/logic/RuleEngine';
import { StateCodec, seedState } from '../main/ets/logic/StateCodec';

export default function linkLabTest() {
  describe('LinkLabRuleEngine', () => {
    it('normal_summer_night', 0, () => {
      const result = runRules(createDefaultRules(), createDefaultDevices(), new EnvState(31, 76, 60),
        '夏夜闷热', 1700000000000);
      expect(result.log.matchedRules.length).assertEqual(3);
      expect(result.log.conflicts.length).assertEqual(1);
      expect(result.log.conflicts[0].winnerRuleId).assertEqual('rule_dark_light');
      expect(result.devices[1].power).assertTrue();
    });

    it('normal_two_conditions', 0, () => {
      const result = runRules(createDefaultRules(), createDefaultDevices(), new EnvState(33, 50, 900),
        '盛夏午后', 1700000000001);
      const curtain = result.devices[2];
      expect(curtain.openPercent).assertEqual(0);
      expect(result.log.conflicts.length).assertEqual(0);
    });

    it('boundary_temperature', 0, () => {
      const rule = createDefaultRules()[0];
      expect(ruleMatches(rule, new EnvState(28, 60, 500))).assertFalse();
      expect(ruleMatches(rule, new EnvState(28.5, 60, 500))).assertTrue();
    });

    it('boundary_light', 0, () => {
      const rule = createDefaultRules()[4];
      expect(ruleMatches(rule, new EnvState(25, 50, 80))).assertFalse();
      expect(ruleMatches(rule, new EnvState(25, 50, 79))).assertTrue();
    });

    it('any_mode', 0, () => {
      const rule = new AutomationRule('any', '任一条件', true, 5, MatchMode.ANY,
        [new Condition(Metric.TEMPERATURE, CompareOp.GT, 30), new Condition(Metric.HUMIDITY, CompareOp.GT, 80)],
        [new RuleAction(DEVICE_LIGHT, DeviceProperty.POWER, 1)]);
      expect(ruleMatches(rule, new EnvState(31, 50, 500))).assertTrue();
      expect(ruleMatches(rule, new EnvState(20, 50, 500))).assertFalse();
    });

    it('validate_bad_rule', 0, () => {
      const rule = new AutomationRule('bad', '', true, 0, MatchMode.ALL,
        [new Condition(Metric.TEMPERATURE, CompareOp.GT, 99)],
        [new RuleAction(DEVICE_LIGHT, DeviceProperty.POWER, 1)]);
      expect(validateRule(rule, createDefaultDevices()).length > 0).assertTrue();
    });

    it('persistence_round_trip', 0, () => {
      const state = seedState();
      const env = new EnvState(33, 50, 900);
      const result = runRules(state.rules, state.devices, env, '盛夏午后', 1700000000002);
      state.devices = result.devices;
      state.env = env;
      state.logs = [result.log];
      const restored = StateCodec.decode(StateCodec.encode(state));
      expect(restored !== null).assertTrue();
      if (restored !== null) {
        expect(restored.rules.length).assertEqual(5);
        expect(restored.devices.length).assertEqual(4);
        expect(restored.scenarios.length).assertEqual(3);
        expect(restored.logs.length).assertEqual(1);
        expect(restored.env.temperature).assertEqual(33);
      }
    });

    it('persistence_bad_json', 0, () => {
      expect(StateCodec.decode('{broken')).assertNull();
      expect(StateCodec.decode('{}')).assertNull();
    });

    it('clamp_action_value', 0, () => {
      const rule = new AutomationRule('clamp', '越界亮度', true, 9, MatchMode.ALL,
        [new Condition(Metric.LIGHT, CompareOp.LT, 300)],
        [new RuleAction(DEVICE_LIGHT, DeviceProperty.BRIGHTNESS, 200)]);
      const result = runRules([rule], createDefaultDevices(), new EnvState(25, 50, 100), '限幅', 1700000000003);
      expect(result.devices[0].brightness).assertEqual(100);
    });
  });
}
