import {
  AutomationRule,
  CompareOp,
  Condition,
  DeviceProperty,
  DeviceState,
  DeviceType,
  EnvState,
  MatchMode,
  Metric,
  RuleAction,
  Scenario
} from './Models';

export const DEVICE_LIGHT = 'dev_light';
export const DEVICE_AC = 'dev_ac';
export const DEVICE_CURTAIN = 'dev_curtain';
export const DEVICE_HUMIDIFIER = 'dev_humidifier';

export function createDefaultDevices(): DeviceState[] {
  return [
    new DeviceState(DEVICE_LIGHT, '主灯', DeviceType.LIGHT, false, 60, 24, 100, 1),
    new DeviceState(DEVICE_AC, '空调', DeviceType.AC, false, 60, 26, 100, 1),
    new DeviceState(DEVICE_CURTAIN, '窗帘', DeviceType.CURTAIN, true, 60, 24, 100, 1),
    new DeviceState(DEVICE_HUMIDIFIER, '加湿器', DeviceType.HUMIDIFIER, false, 60, 24, 100, 1)
  ];
}

export function cloneDevices(devices: DeviceState[]): DeviceState[] {
  const result: DeviceState[] = [];
  for (let i = 0; i < devices.length; i++) {
    result.push(devices[i].clone());
  }
  return result;
}

export function createDefaultRules(): AutomationRule[] {
  return [
    new AutomationRule('rule_high_temp', '高温制冷', true, 9, MatchMode.ALL,
      [new Condition(Metric.TEMPERATURE, CompareOp.GT, 28)],
      [
        new RuleAction(DEVICE_AC, DeviceProperty.POWER, 1),
        new RuleAction(DEVICE_AC, DeviceProperty.TARGET_TEMP, 24)
      ]),
    new AutomationRule('rule_sun_shade', '强光遮阳', true, 8, MatchMode.ALL,
      [
        new Condition(Metric.TEMPERATURE, CompareOp.GTE, 30),
        new Condition(Metric.LIGHT, CompareOp.GTE, 600)
      ],
      [new RuleAction(DEVICE_CURTAIN, DeviceProperty.OPEN_PERCENT, 0)]),
    new AutomationRule('rule_dark_light', '暗光开灯', true, 7, MatchMode.ALL,
      [new Condition(Metric.LIGHT, CompareOp.LT, 300)],
      [
        new RuleAction(DEVICE_LIGHT, DeviceProperty.POWER, 1),
        new RuleAction(DEVICE_LIGHT, DeviceProperty.BRIGHTNESS, 70)
      ]),
    new AutomationRule('rule_dry_humidify', '干燥加湿', true, 5, MatchMode.ALL,
      [new Condition(Metric.HUMIDITY, CompareOp.LT, 40)],
      [
        new RuleAction(DEVICE_HUMIDIFIER, DeviceProperty.POWER, 1),
        new RuleAction(DEVICE_HUMIDIFIER, DeviceProperty.LEVEL, 2)
      ]),
    // 与"暗光开灯"同时命中时会争抢主灯亮度，用于演示优先级冲突处理。
    new AutomationRule('rule_night_soft', '深夜柔光', true, 3, MatchMode.ALL,
      [new Condition(Metric.LIGHT, CompareOp.LT, 80)],
      [new RuleAction(DEVICE_LIGHT, DeviceProperty.BRIGHTNESS, 20)])
  ];
}

export function createDefaultScenarios(): Scenario[] {
  const summerNightDevices = createDefaultDevices();
  summerNightDevices[1].targetTemp = 26;
  const summerNoonDevices = createDefaultDevices();
  summerNoonDevices[1].targetTemp = 26;
  const winterMorningDevices = createDefaultDevices();
  winterMorningDevices[1].targetTemp = 22;

  return [
    new Scenario('scene_summer_night', '夏夜闷热', '31°C / 76% / 60 lux，低照度与高温同时出现，适合观察亮度冲突。',
      true, new EnvState(31, 76, 60), summerNightDevices),
    new Scenario('scene_summer_noon', '盛夏午后', '33°C / 50% / 900 lux，高温强光触发双条件遮阳规则。',
      true, new EnvState(33, 50, 900), summerNoonDevices),
    new Scenario('scene_winter_morning', '冬日清晨', '12°C / 32% / 850 lux，低温干燥触发加湿联动。',
      true, new EnvState(12, 32, 850), winterMorningDevices)
  ];
}

export function defaultEnv(): EnvState {
  return new EnvState(28, 60, 500);
}
