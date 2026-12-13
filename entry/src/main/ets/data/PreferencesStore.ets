import { preferences } from '@kit.ArkData';
import { common } from '@kit.AbilityKit';

import { PersistedState } from '../model/Models';
import { STATE_KEY, StateCodec } from '../logic/StateCodec';

/**
 * 只负责与 HarmonyOS Preferences 打交道；序列化规则集中在 StateCodec，
 * 便于在 PC 单元测试中独立验证数据恢复逻辑。
 */
export class PreferencesStore {
  private static store: preferences.Preferences | null = null;
  private static ready: boolean = false;

  static async init(context: common.Context): Promise<boolean> {
    try {
      PreferencesStore.store = await preferences.getPreferences(context, { name: 'linklab_store' });
      PreferencesStore.ready = true;
      return true;
    } catch (error) {
      PreferencesStore.store = null;
      PreferencesStore.ready = false;
      return false;
    }
  }

  static isReady(): boolean {
    return PreferencesStore.ready;
  }

  static async save(state: PersistedState): Promise<boolean> {
    const store = PreferencesStore.store;
    if (store === null) {
      return false;
    }
    try {
      await store.put(STATE_KEY, StateCodec.encode(state));
      await store.flush();
      return true;
    } catch (error) {
      return false;
    }
  }

  static async load(): Promise<PersistedState | null> {
    const store = PreferencesStore.store;
    if (store === null) {
      return null;
    }
    try {
      const raw = await store.get(STATE_KEY, '');
      if (typeof raw !== 'string' || raw.length === 0) {
        return null;
      }
      return StateCodec.decode(raw);
    } catch (error) {
      return null;
    }
  }

  static async clear(): Promise<boolean> {
    const store = PreferencesStore.store;
    if (store === null) {
      return false;
    }
    try {
      await store.delete(STATE_KEY);
      await store.flush();
      return true;
    } catch (error) {
      return false;
    }
  }
}
