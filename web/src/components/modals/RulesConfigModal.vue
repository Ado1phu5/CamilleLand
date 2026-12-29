<script setup>
import { onMounted, reactive, ref } from 'vue'
import ModalShell from '../ModalShell.vue'
import { get, put } from '../../api'
import { RULES_META } from '../../constants'
import { store, toast } from '../../store'

const emit = defineEmits([])
const loading = ref(true)
const saving = ref(false)

const RULE_DESCS = {
  R1: '隐私政策同意前触发的非权限类个人信息调用',
  R2: '堆栈命中第三方 SDK 的个人信息采集行为（同意前强制高危）',
  R3: '隐私政策同意前申请敏感权限（permission 模块）',
  R4: '10 秒滑动窗口内同一行为/主体累计次数超过阈值',
  R5: '对应运行时权限未授予/被拒绝，或权限弹窗申请窗口内尚未授予即调用敏感接口',
}

const config = reactive({
  R1: { enabled: true, level: 'high' },
  R2: { enabled: true, level: 'medium' },
  R3: { enabled: true, level: 'medium' },
  R4: { enabled: true, level: 'medium', thresholds: { default: 3, clipboard: 10 } },
  R5: { enabled: true, level: 'medium' },
})

onMounted(async () => {
  try {
    const data = await get('/api/rules-config')
    if (data && typeof data === 'object') {
      for (const m of RULES_META) {
        const src = data[m.rule_id]
        if (src) {
          config[m.rule_id].enabled = src.enabled !== false
          config[m.rule_id].level = src.level || m.default_level
          if (m.rule_id === 'R4') {
            config.R4.thresholds.default = Number(src.thresholds?.default ?? config.R4.thresholds.default)
            config.R4.thresholds.clipboard = Number(src.thresholds?.clipboard ?? config.R4.thresholds.clipboard)
          }
        }
      }
    }
  } catch (e) {
    toast(e.message || '获取规则配置失败', 'error')
  } finally {
    loading.value = false
  }
})

async function save() {
  if (saving.value) return
  saving.value = true
  try {
    const body = {
      R1: { enabled: config.R1.enabled, level: config.R1.level },
      R2: { enabled: config.R2.enabled, level: config.R2.level },
      R3: { enabled: config.R3.enabled, level: config.R3.level },
      R4: {
        enabled: config.R4.enabled,
        level: config.R4.level,
        thresholds: {
          default: Math.max(1, Number(config.R4.thresholds.default) || 3),
          clipboard: Math.max(1, Number(config.R4.thresholds.clipboard) || 10),
        },
      },
      R5: { enabled: config.R5.enabled, level: config.R5.level },
    }
    await put('/api/rules-config', body)
    toast('规则配置已保存：新建会话立即生效，运行中会话按后端引擎配置生效', 'success', 4200)
    store.ui.showRules = false
  } catch (e) {
    toast(e.message || '保存规则配置失败', 'error')
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <ModalShell title="合规规则配置（R1 ~ R5）" width="660px" @close="store.ui.showRules = false">
    <div v-if="loading" class="loading-tip">正在加载规则配置…</div>
    <template v-else>
      <div class="rule-rows">
        <div v-for="m in RULES_META" :key="m.rule_id" class="rule-block">
          <div class="rule-row">
            <span class="chip mono rule-id">{{ m.rule_id }}</span>
            <div class="rule-info">
              <div class="rule-name">{{ m.name }}</div>
              <div class="rule-desc">{{ RULE_DESCS[m.rule_id] }}</div>
            </div>
            <select v-model="config[m.rule_id].level" class="select level-select">
              <option value="high">高危 high</option>
              <option value="medium">中危 medium</option>
              <option value="low">低危 low</option>
            </select>
            <label class="switch" title="启用该规则">
              <input type="checkbox" v-model="config[m.rule_id].enabled" />
              <span class="slider"></span>
            </label>
          </div>
          <div v-if="m.rule_id === 'R4'" class="r4-thresholds">
            <label>
              <span>默认阈值（10s 窗口次数）</span>
              <input type="number" min="1" v-model.number="config.R4.thresholds.default" class="input mono num-input" />
            </label>
            <label>
              <span>剪贴板阈值</span>
              <input type="number" min="1" v-model.number="config.R4.thresholds.clipboard" class="input mono num-input" />
            </label>
          </div>
        </div>
      </div>
      <div class="note-tip">保存后规则配置持久化到服务端；新创建的检测会话将使用最新配置。</div>
    </template>
    <template #footer>
      <button class="btn" @click="store.ui.showRules = false">取消</button>
      <button class="btn btn-accent" :disabled="saving || loading" @click="save">{{ saving ? '保存中…' : '保存配置' }}</button>
    </template>
  </ModalShell>
</template>

<style scoped>
.loading-tip {
  text-align: center;
  padding: 30px;
  color: var(--muted);
}

.rule-rows {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.rule-block {
  background: var(--panel-2);
  border: 1px solid var(--border);
  border-radius: 9px;
  padding: 11px 13px;
}

.rule-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.rule-id {
  font-weight: 700;
  color: var(--accent);
  background: rgba(56, 189, 248, 0.1);
  border-color: rgba(56, 189, 248, 0.25);
  font-size: 12px;
  padding: 3px 8px;
}

.rule-info {
  flex: 1;
  min-width: 0;
}

.rule-name {
  font-weight: 600;
  font-size: 13px;
}

.rule-desc {
  color: var(--muted);
  font-size: 11px;
  margin-top: 3px;
}

.level-select {
  width: 132px;
  font-size: 12px;
}

.r4-thresholds {
  display: flex;
  gap: 22px;
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px dashed rgba(34, 48, 71, 0.9);
}

.r4-thresholds label {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: var(--muted);
}

.num-input {
  width: 76px;
  padding: 4px 8px;
}

.note-tip {
  margin-top: 12px;
  font-size: 11.5px;
  color: #64748b;
}
</style>
