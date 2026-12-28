<script setup>
import { computed, reactive, ref } from 'vue'
import ModalShell from '../ModalShell.vue'
import { store, saveCustomHook } from '../../store'

const prefill = store.ui.customHookPrefill || null
const form = reactive({
  id: prefill?.id || null,
  class_name: prefill?.class_name || '',
  method_name: prefill?.method_name || '',
  argsText: Array.isArray(prefill?.args) ? prefill.args.join(', ') : '',
  action: prefill?.action || (prefill?.method_name ? `自定义-${prefill.method_name}` : ''),
  messages: prefill?.messages || '',
  enabled: prefill?.enabled !== false,
})

const saving = ref(false)
const actionTouched = ref(!!prefill?.action)

const title = computed(() => (form.id ? '编辑自定义 Hook 规则' : '新建自定义 Hook 规则'))

function onMethodInput() {
  if (!actionTouched.value) {
    form.action = form.method_name ? `自定义-${form.method_name}` : ''
  }
}

async function onSave() {
  saving.value = true
  const ok = await saveCustomHook({
    ...form,
    args: form.argsText,
  })
  saving.value = false
  if (!ok) return
}
</script>

<template>
  <ModalShell :title="title" width="580px" @close="store.ui.customHookModal = false">
    <div class="form-grid">
      <label class="field full">
        <span class="field-label">目标类全名 <b class="req">*</b></span>
        <input v-model="form.class_name" class="input mono" placeholder="例如：com.example.device.DeviceManager" />
      </label>

      <label class="field full">
        <span class="field-label">
          方法名 <b class="req">*</b>
          <span class="hint">构造函数请填 $init</span>
        </span>
        <input v-model="form.method_name" class="input mono" placeholder="例如：getDeviceId 或 $init" @input="onMethodInput" />
      </label>

      <label class="field full">
        <span class="field-label">
          参数类型列表（args）
          <span class="hint">逗号分隔，留空表示匹配任意重载/无参</span>
        </span>
        <input v-model="form.argsText" class="input mono" placeholder="例如：java.lang.String, int（可留空）" />
      </label>

      <label class="field">
        <span class="field-label">行为名称 action <b class="req">*</b></span>
        <input v-model="form.action" class="input" placeholder="自定义行为" @input="actionTouched = true" />
      </label>

      <label class="field">
        <span class="field-label">行为描述 messages</span>
        <input v-model="form.messages" class="input" placeholder="自定义 Hook 触发说明" />
      </label>

      <label class="field enabled-field">
        <span class="switch">
          <input type="checkbox" v-model="form.enabled" />
          <span class="slider"></span>
        </span>
        <span>保存后立即启用该规则（新会话自动加载）</span>
      </label>
    </div>

    <template #footer>
      <button class="btn" @click="store.ui.customHookModal = false">取消</button>
      <button class="btn btn-accent" :disabled="saving" @click="onSave">{{ saving ? '保存中…' : '保存规则' }}</button>
    </template>
  </ModalShell>
</template>

<style scoped>
.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 13px 14px;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.field.full {
  grid-column: 1 / -1;
}

.field-label {
  font-size: 12px;
  color: #cbd5e1;
  display: flex;
  align-items: baseline;
  gap: 8px;
}

.req {
  color: var(--high);
}

.hint {
  font-size: 11px;
  color: #64748b;
}

.enabled-field {
  grid-column: 1 / -1;
  flex-direction: row;
  align-items: center;
  gap: 9px;
  font-size: 12px;
  color: var(--muted);
}
</style>
