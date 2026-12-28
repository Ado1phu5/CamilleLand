<script setup>
import { computed, onMounted, ref } from 'vue'
import ModalShell from '../ModalShell.vue'
import { get, put } from '../../api'
import { store, toast } from '../../store'

const rules = ref([])
const keyword = ref('')
const loading = ref(true)
const saving = ref(false)
const newPkg = ref('')
const newSdk = ref('')

onMounted(async () => {
  try {
    const data = await get('/api/sdk-rules')
    const list = Array.isArray(data?.rules) ? data.rules : Array.isArray(data) ? data : []
    rules.value = list.map((r) => ({ package_name: r.package_name || '', sdk_name: r.sdk_name || '' }))
  } catch (e) {
    toast(e.message || '加载 SDK 规则失败', 'error')
  } finally {
    loading.value = false
  }
})

const filtered = computed(() => {
  const kw = keyword.value.trim().toLowerCase()
  const out = []
  rules.value.forEach((r, idx) => {
    if (!kw || r.package_name.toLowerCase().includes(kw) || r.sdk_name.toLowerCase().includes(kw)) {
      out.push({ r, idx })
    }
  })
  return out
})

function addRow() {
  const pkg = newPkg.value.trim()
  const sdk = newSdk.value.trim()
  if (!pkg || !sdk) {
    toast('请同时填写 package_name 与 sdk_name', 'error')
    return
  }
  rules.value.unshift({ package_name: pkg, sdk_name: sdk })
  newPkg.value = ''
  newSdk.value = ''
}

function removeRow(idx) {
  rules.value.splice(idx, 1)
}

async function save() {
  const cleaned = rules.value
    .map((r) => ({ package_name: r.package_name.trim(), sdk_name: r.sdk_name.trim() }))
    .filter((r) => r.package_name && r.sdk_name)
  if (!cleaned.length) {
    toast('SDK 规则列表不能为空', 'error')
    return
  }
  saving.value = true
  try {
    const res = await put('/api/sdk-rules', { rules: cleaned })
    toast(`第三方 SDK 规则已保存（${res?.count ?? cleaned.length} 条）`, 'success')
    store.ui.showSdkRules = false
  } catch (e) {
    toast(e.message || '保存 SDK 规则失败', 'error')
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <ModalShell title="第三方 SDK 识别库" width="760px" @close="store.ui.showSdkRules = false">
    <div class="add-bar">
      <input v-model="newPkg" class="input mono pkg-input" placeholder="package_name，例如 com.umeng" @keyup.enter="addRow" />
      <input v-model="newSdk" class="input sdk-input" placeholder="sdk_name，例如 友盟 SDK" @keyup.enter="addRow" />
      <button class="btn btn-accent" @click="addRow">+ 新增行</button>
    </div>

    <div class="filter-bar">
      <input v-model="keyword" class="input search-input" placeholder="搜索 package_name 或 sdk_name…" />
      <span class="muted count-text">共 {{ rules.length }} 条，显示 {{ filtered.length }} 条</span>
    </div>

    <div v-if="loading" class="loading-tip">加载中…</div>
    <div v-else class="sdk-table-wrap">
      <table class="sdk-table">
        <thead>
          <tr>
            <th style="width: 42%">package_name（包名前缀）</th>
            <th style="width: 44%">sdk_name（SDK 名称）</th>
            <th style="width: 14%; text-align: center">操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="{ r, idx } in filtered" :key="idx">
            <td><input v-model="r.package_name" class="input mono cell-input" /></td>
            <td><input v-model="r.sdk_name" class="input cell-input" /></td>
            <td class="center">
              <button class="btn btn-danger-ghost btn-sm" @click="removeRow(idx)">删除</button>
            </td>
          </tr>
        </tbody>
      </table>
      <div v-if="!filtered.length" class="empty-tip">无匹配规则</div>
    </div>

    <template #footer>
      <button class="btn" @click="store.ui.showSdkRules = false">取消</button>
      <button class="btn btn-accent" :disabled="saving || loading" @click="save">{{ saving ? '保存中…' : '保存全部规则' }}</button>
    </template>
  </ModalShell>
</template>

<style scoped>
.add-bar {
  display: flex;
  gap: 8px;
  margin-bottom: 10px;
}

.pkg-input {
  flex: 1.3;
}

.sdk-input {
  flex: 1;
}

.filter-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 10px;
}

.search-input {
  width: 290px;
}

.count-text {
  font-size: 11.5px;
}

.loading-tip {
  text-align: center;
  padding: 40px;
  color: var(--muted);
}

.sdk-table-wrap {
  max-height: 48vh;
  overflow: auto;
  border: 1px solid var(--border);
  border-radius: 8px;
}

.sdk-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
}

.sdk-table th {
  position: sticky;
  top: 0;
  background: #182131;
  color: var(--muted);
  text-align: left;
  font-weight: 500;
  padding: 8px 10px;
  border-bottom: 1px solid var(--border);
  z-index: 1;
}

.sdk-table td {
  padding: 4px 8px;
  border-bottom: 1px solid rgba(34, 48, 71, 0.45);
}

.center {
  text-align: center;
}

.cell-input {
  width: 100%;
  padding: 4px 8px;
  font-size: 11.5px;
  background: transparent;
  border-color: transparent;
}

.cell-input:hover,
.cell-input:focus {
  background: #0d1420;
  border-color: var(--accent);
}

.empty-tip {
  text-align: center;
  padding: 24px;
  color: var(--muted);
}
</style>
