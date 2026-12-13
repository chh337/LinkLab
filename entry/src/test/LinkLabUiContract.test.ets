import { describe, it, expect } from '@ohos/hypium';

import { DeviceProperty, EnvState, Scenario } from '../main/ets/model/Models';
import { cloneDevices, createDefaultDevices, createDefaultScenarios } from '../main/ets/model/Defaults';
import { StateCodec, seedState } from '../main/ets/logic/StateCodec';

export default function linkLabUiContractTest() {
  describe('LinkLabUiContract', () => {
    it('scenario_snapshot_isolated', 0, () => {
      const scenario = createDefaultScenarios()[0];
      const loaded = cloneDevices(scenario.devices);
      loaded[0].brightness = 99;
      expect(scenario.devices[0].brightness).assertEqual(60);
      expect(loaded[0].brightness).assertEqual(99);
    });

    it('scenario_save_round_trip', 0, () => {
      const state = seedState();
      const before = state.scenarios.length;
      const custom = new Scenario('scene_custom_test', '测试场景', '界面保存契约', false,
        new EnvState(20, 40, 300), cloneDevices(state.devices));
      state.scenarios.push(custom);
      const restored = StateCodec.decode(StateCodec.encode(state));
      expect(restored !== null).assertTrue();
      if (restored !== null) {
        expect(restored.scenarios.length).assertEqual(before + 1);
        expect(restored.scenarios[before].env.temperature).assertEqual(20);
        expect(restored.scenarios[before].name).assertEqual('测试场景');
      }
    });

    it('device_status_text', 0, () => {
      const devices = createDefaultDevices();
      expect(devices[0].statusText()).assertEqual('已关闭');
      devices[1].power = true;
      devices[1].setProperty(DeviceProperty.TARGET_TEMP, 24);
      expect(devices[1].statusText()).assertEqual('24°C');
      expect(devices[2].statusText()).assertEqual('开合 100%');
      devices[3].power = true;
      devices[3].setProperty(DeviceProperty.LEVEL, 2);
      expect(devices[3].statusText()).assertEqual('2 档');
    });
  });
}
