<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { get } from '../api'
import { store, startSession, isLiveStatus } from '../store'

const emit = defineEmits([])

const open = ref(false)
const tab = ref('packages') // packages | pids
const loadingPkgs = ref(false)
const loadingProcs = ref(false)
const procs = ref([])
const procsLoadedFor = ref('')
const rootRef = ref(null)
const activeIndex = ref(-1)

const isLive = computed(() => store.sessionState && isLiveStatus(store.sessionState.status))

const filteredPackages = computed(() => {
  const q = (store.pkgInput || '').trim().toLowerCase()
  const list = store.packages || []
  if (!q) return list
  return list.filter((p) => (p.package || '').toLowerCase().includes(q))
})

const filteredProcs = computed(() => {
  const q = (store.pkgInput || '').trim().toLowerCase()
  // 把含包名特征的进程排在前面，方便挑选目标 App
  const sorted = [...procs.value].sort((a, b) => {
    const da = (a.name || '').includes('.') ? 0 : 1
    const db = (b.name || '').includes('.') ? 0 : 1
    if (da !== db) return da - db
    return String(a.name).localeCompare(String(b.name))
  })
  if (!q) return sorted
  return sorted.filter(
    (p) => String(p.pid).includes(q) || (p.name || '').toLowerCase().includes(q)
  )
})

async function loadPackages(force = false) {
  if (loadingPkgs.value) return
  if (!force && store.packages && store.packages.length > 0) return
  loadingPkgs.value = true
  try {
    const q = store.deviceSerial ? `?serial=${encodeURIComponent(store.deviceSerial)}` : ''
    const data = await get(`/api/packages${q}`)
    store.packages = Array.isArray(data) ? data : []
  } catch {
    // 静默失败，用户仍可手输
  } finally {
    loadingPkgs.value = false
  }
}

async function loadProcesses(force = false) {
  if (loadingProcs.value) return
  const serialKey = store.deviceSerial || '__default__'
  if (!force && procsLoadedFor.value === serialKey && procs.value.length > 0) return
  loadingProcs.value = true
  try {
    const q = store.deviceSerial ? `?serial=${encodeURIComponent(store.deviceSerial)}` : ''
    const data = await get(`/api/processes${q}`)
    procs.value = Array.isArray(data) ? data : []
    procsLoadedFor.value = serialKey
  } catch {
    procs.value = []
  } finally {
    loadingProcs.value = false
  }
}

function showPanel(t) {
  open.value = true
  if (t) tab.value = t
  activeIndex.value = -1
  if (store.mode === 'demo') return
  loadPackages(false)
  if (tab.value === 'pids') loadProcesses(false)
}

function togglePanel() {
  if (open.value) {
    open.value = false
  } else {
    showPanel()
  }
}

function switchTab(t) {
  tab.value = t
  activeIndex.value = -1
  if (t === 'pids') loadProcesses(false)
}

function pick(val) {
  store.pkgInput = String(val)
  open.value = false
}

function onInput() {
  activeIndex.value = -1
  if (!open.value) open.value = true
  if (tab.value === 'pids') loadProcesses(false)
}

function onKeydown(e) {
  if (e.key === 'Escape') {
    open.value = false
    return
  }
  if (e.key === 'ArrowDown' && open.value) {
    e.preventDefault()
    const n = tab.value === 'packages' ? filteredPackages.value.length : filteredProcs.value.length
    if (n > 0) activeIndex.value = (activeIndex.value + 1) % Math.min(n, 30)
    return
  }
  if (e.key === 'ArrowUp' && open.value) {
    e.preventDefault()
    const n = tab.value === 'packages' ? filteredPackages.value.length : filteredProcs.value.length
    if (n > 0) activeIndex.value = (activeIndex.value - 1 + Math.min(n, 30)) % Math.min(n, 30)
    return
  }
  if (e.key === 'Enter') {
    const list = tab.value === 'packages' ? filteredPackages.value : filteredProcs.value
    if (open.value && activeIndex.value >= 0 && list[activeIndex.value]) {
      e.preventDefault()
      pick(tab.value === 'packages' ? list[activeIndex.value].package : list[activeIndex.value].pid)
      return
    }
    open.value = false
    if (!isLive.value && !store.starting) startSession()
  }
}

function onDocMouseDown(e) {
  if (rootRef.value && !rootRef.value.contains(e.target)) {
    open.value = false
  }
}

onMounted(() => document.addEventListener('mousedown', onDocMouseDown))
onBeforeUnmount(() => document.removeEventListener('mousedown', onDocMouseDown))
</script>

<template>
  <div ref="rootRef" class="pkg-picker">
    <input
      v-model="store.pkgInput"
      class="input pkg-input mono"
      :placeholder="store.mode === 'demo' ? 'com.demo.privacy' : '包名或 PID（点击下拉选择）'"
      @focus="showPanel()"
      @input="onInput"
      @keydown="onKeydown"
    />
    <button type="button" class="picker-arrow" :title="open ? '收起列表' : '展开包名 / PID 列表'" @click="togglePanel">
      <span :class="{ rotate: open }">▾</span>
    </button>

    <Transition name="dropdown">
      <div v-if="open" class="pkg-panel" @mousedown.prevent>
        <div class="pp-tabs">
          <button type="button" class="pp-tab" :class="{ active: tab === 'packages' }" @click="switchTab('packages')">
            已安装应用<span v-if="store.packages.length" class="pp-cnt">{{ filteredPackages.length }}</span>
          </button>
          <button type="button" class="pp-tab" :class="{ active: tab === 'pids' }" @click="switchTab('pids')">
            运行进程 PID<span v-if="procs.length" class="pp-cnt">{{ filteredProcs.length }}</span>
          </button>
          <button
            type="button"
            class="pp-refresh"
            title="重新拉取列表"
            @click="tab === 'packages' ? loadPackages(true) : loadProcesses(true)"
          >↻</button>
        </div>

        <div class="pp-list">
          <!-- 已安装应用列表 -->
          <template v-if="tab === 'packages'">
            <div v-if="loadingPkgs && !store.packages.length" class="pp-empty">正在加载应用列表…</div>
            <div v-else-if="!filteredPackages.length" class="pp-empty">
              {{ store.packages.length ? '无匹配的包名，可直接手输后回车' : '未获取到应用列表（确认设备在线或手输包名）' }}
            </div>
            <div
              v-for="(p, i) in filteredPackages.slice(0, 200)"
              :key="p.package"
              class="pp-item"
              :class="{ active: i === activeIndex && i < 30 }"
              :title="'点击填入包名 ' + p.package"
              @click="pick(p.package)"
            >
              <span class="pp-main mono">{{ p.package }}</span>
            </div>
            <div v-if="filteredPackages.length > 200" class="pp-more muted">其余 {{ filteredPackages.length - 200 }} 项请通过输入关键字过滤</div>
          </template>

          <!-- 运行中进程 PID 列表 -->
          <template v-else>
            <div v-if="loadingProcs && !procs.length" class="pp-empty">正在读取运行进程…</div>
            <div v-else-if="!filteredProcs.length" class="pp-empty">
              {{ procs.length ? '无匹配的进程，可直接输入 PID 数字' : '暂无运行进程数据（需设备在线）' }}
            </div>
            <div
              v-for="(p, i) in filteredProcs.slice(0, 200)"
              :key="p.pid + '_' + p.name"
              class="pp-item"
              :class="{ active: i === activeIndex && i < 30 }"
              :title="'点击填入 PID ' + p.pid + '（启动时将自动以 Attach 模式附加该进程）'"
              @click="pick(p.pid)"
            >
              <span class="pp-pid mono">{{ p.pid }}</span>
              <span class="pp-procname mono" :title="p.name">{{ p.name }}</span>
            </div>
          </template>
        </div>
        <div class="pp-foot muted">点击填入 · 点外部或 Esc 关闭 · 输入 PID 启动将自动 Attach</div>
      </div>
    </Transition>
  </div>
</template>

<style scoped>
.pkg-picker {
  position: relative;
  display: flex;
  align-items: center;
  flex-shrink: 1;
  min-width: 150px;
}

.pkg-input {
  width: 100%;
  min-width: 0;
  padding-right: 26px !important;
}

.picker-arrow {
  position: absolute;
  right: 1px;
  top: 1px;
  bottom: 1px;
  width: 24px;
  border: none;
  background: transparent;
  color: #94a3b8;
  cursor: pointer;
  font-size: 13px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 0 6px 6px 0;
}
.picker-arrow:hover {
  color: #38bdf8;
}
.picker-arrow .rotate {
  display: inline-block;
  transform: rotate(180deg);
  transition: transform 0.15s ease;
}

.pkg-panel {
  position: absolute;
  top: calc(100% + 5px);
  left: 0;
  width: 340px;
  max-width: 78vw;
  background: #131b28;
  border: 1px solid #2b3d58;
  border-radius: 9px;
  box-shadow: 0 14px 34px rgba(0, 0, 0, 0.55);
  z-index: 500;
  overflow: hidden;
}

.pp-tabs {
  display: flex;
  align-items: center;
  background: #0f1622;
  border-bottom: 1px solid #223047;
  padding: 4px 6px 0;
  gap: 4px;
}

.pp-tab {
  border: none;
  background: transparent;
  color: #94a3b8;
  font-size: 12px;
  padding: 6px 10px;
  cursor: pointer;
  border-bottom: 2px solid transparent;
}
.pp-tab.active {
  color: #38bdf8;
  border-bottom-color: #38bdf8;
  font-weight: 500;
}
.pp-cnt {
  margin-left: 4px;
  font-size: 10.5px;
  background: rgba(56, 189, 248, 0.12);
  border-radius: 4px;
  padding: 0 4px;
}
.pp-refresh {
  margin-left: auto;
  margin-bottom: 4px;
  border: 1px solid #2b3d58;
  background: transparent;
  color: #94a3b8;
  border-radius: 4px;
  cursor: pointer;
  padding: 0 6px;
  font-size: 12px;
}
.pp-refresh:hover {
  color: #38bdf8;
}

.pp-list {
  max-height: 280px;
  overflow-y: auto;
  padding: 4px;
}
.pp-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 8px;
  border-radius: 5px;
  cursor: pointer;
  font-size: 12px;
  transition: background 0.1s ease;
}
.pp-item:hover,
.pp-item.active {
  background: rgba(56, 189, 248, 0.14);
}
.pp-main {
  color: #e2e8f0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.pp-pid {
  color: #38bdf8;
  min-width: 44px;
  font-weight: 500;
}
.pp-procname {
  color: #cbd5e1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.pp-empty {
  padding: 20px 12px;
  text-align: center;
  font-size: 12px;
  color: #94a3b8;
}
.pp-more {
  font-size: 11px;
  text-align: center;
  padding: 6px;
}
.pp-foot {
  font-size: 10.5px;
  padding: 5px 10px;
  border-top: 1px solid #223047;
  background: #0f1622;
}

.dropdown-enter-active,
.dropdown-leave-active {
  transition: opacity 0.12s ease, transform 0.12s ease;
}
.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}
</style>
