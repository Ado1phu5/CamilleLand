<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import ModalShell from '../ModalShell.vue'
import { get, post, upload } from '../../api'
import { store, selectSession, fetchDevices, toast } from '../../store'

const props = defineProps({
  initialTab: { type: String, default: 'gadget' },
})
const emit = defineEmits(['close'])

const activeTab = ref(props.initialTab)
const serial = computed(() => store.deviceSerial || '')

// ==================== Tab 1: Gadget 注入 ====================
const gForm = ref({
  package: (!/^\d+$/.test(store.pkgInput || '') ? store.pkgInput : '') || '',
  apk_path: '',
  abi: '',
  on_load_wait: true,
  uninstall_first: true,
  grant_runtime_permissions: false,
  custom_inject_class: '',
})
const gPkgInput = computed({
  get: () => (gForm.value.sourceMode === 'upload' ? '' : gForm.value.package),
  set: (v) => { gForm.value.package = v },
})
const sourceMode = ref('device') // device | upload
const selectedFile = ref(null)
const uploading = ref(false)
const pkgList = ref([])
const pkgLoading = ref(false)
const abiLoading = ref(false)
const jobId = ref('')
const job = ref(null)
let jobTimer = null

const buildRunning = computed(() => job.value && job.value.status === 'running')

async function loadPkgList() {
  if (!serial.value) return
  pkgLoading.value = true
  try {
    const res = await get(`/api/packages?serial=${encodeURIComponent(serial.value)}`)
    pkgList.value = Array.isArray(res) ? res : []
  } catch {
    pkgList.value = []
  } finally {
    pkgLoading.value = false
  }
}

async function loadAbi() {
  if (!serial.value || gForm.value.abi) return
  abiLoading.value = true
  try {
    const r = await post('/api/devices/env-check', { serial: serial.value, try_adb_root: false })
    if (r && r.summary && r.summary.abi) gForm.value.abi = r.summary.abi
  } catch {
    // 忽略，后端会自动识别
  } finally {
    abiLoading.value = false
  }
}

async function startBuild() {
  if (buildRunning.value || uploading.value) return
  job.value = null
  try {
    let apkPath = ''
    if (sourceMode.value === 'upload') {
      if (!selectedFile.value) return toast('请先选择本地 APK 文件', 'info')
      uploading.value = true
      const up = await upload('/api/gadget/upload', selectedFile.value)
      apkPath = up.apk_path
      uploading.value = false
    }
    if (sourceMode.value === 'device' && !gForm.value.package.trim()) {
      return toast('请填写或选择设备上的目标应用包名', 'info')
    }
    const res = await post('/api/gadget/inject', {
      serial: serial.value,
      package: sourceMode.value === 'device' ? gForm.value.package.trim() : '',
      apk_path: apkPath,
      abi: gForm.value.abi.trim(),
      on_load_wait: gForm.value.on_load_wait,
      uninstall_first: gForm.value.uninstall_first,
      grant_runtime_permissions: gForm.value.grant_runtime_permissions,
      custom_inject_class: gForm.value.custom_inject_class.trim(),
      options: {},
    })
    jobId.value = res.job_id
    pollJob()
  } catch (e) {
    uploading.value = false
    toast(e.message, 'error')
  }
}

async function pollJob() {
  if (!jobId.value) return
  try {
    const j = await get(`/api/gadget/jobs/${encodeURIComponent(jobId.value)}`)
    job.value = j
    if (j.status === 'running') {
      jobTimer = setTimeout(pollJob, 1000)
    } else if (j.status === 'done') {
      if (j.session_id) {
        store.mode = 'frida'
        store.pkgInput = j.result?.package || gForm.value.package
        await selectSession(j.session_id)
        toast('Gadget 注入成功！已自动连接并开始实时检测', 'success')
        emit('close')
      } else {
        toast('APK 已重签名（未自动安装或未启动 Hook）', 'success')
      }
    } else if (j.status === 'error') {
      toast('Gadget 构建失败，请查看日志详情', 'error')
    }
  } catch (e) {
    jobTimer = setTimeout(pollJob, 2000)
  }
}

// ==================== Tab 2: 权限预授权 ====================
const permPackage = ref(gForm.value.package || '')
const permItems = ref([])
const permLoading = ref(false)
const permBusy = ref('')

async function fetchPermState() {
  if (!permPackage.value.trim()) return toast('请输入目标应用包名', 'info')
  permLoading.value = true
  try {
    const r = await get(`/api/devices/permissions?serial=${encodeURIComponent(serial.value)}&package=${encodeURIComponent(permPackage.value.trim())}`)
    permItems.value = r.items || []
  } catch (e) {
    toast(e.message, 'error')
  } finally {
    permLoading.value = false
  }
}

async function runPerm(action, keys = []) {
  if (!permPackage.value.trim()) return toast('请输入目标应用包名', 'info')
  const tag = action + (keys[0] || '')
  if (permBusy.value) return
  permBusy.value = tag
  try {
    const r = await post('/api/devices/permissions', {
      serial: serial.value,
      package: permPackage.value.trim(),
      action,
      keys,
    })
    if (r.items) permItems.value = r.items
    if (r.ok) {
      toast(`权限操作完成（成功 ${r.succeeded}/${r.total}）`, 'success')
    } else {
      const firstErr = (r.results || []).find((x) => !x.ok)
      toast(`权限设置失败：${firstErr?.detail || '部分权限不可更改（非运行时权限）'}`, 'warning')
    }
  } catch (e) {
    toast(e.message, 'error')
  } finally {
    permBusy.value = ''
  }
}

// ==================== Tab 3: 无线调试 / Shizuku ====================
const wAddress = ref('')
const wPairAddr = ref('')
const wPairCode = ref('')
const wBusy = ref(false)
const tcpipResult = ref('')

async function doWireless(action, address = '', code = '') {
  if (wBusy.value) return
  wBusy.value = true
  try {
    const r = await post('/api/devices/wireless', { action, address, code, serial: serial.value })
    if (r.ok) {
      toast(r.message || '操作成功', 'success')
      if (action === 'tcpip') tcpipResult.value = r.address || ''
      if (action === 'connect') store.deviceSerial = r.serial || wAddress.value
      await fetchDevices(false)
    } else {
      toast(r.message || '操作失败', 'error')
    }
  } catch (e) {
    toast(e.message, 'error')
  } finally {
    wBusy.value = false
  }
}

const shizuku = ref(null)
const shizukuLoading = ref(false)

async function refreshShizuku() {
  shizukuLoading.value = true
  try {
    shizuku.value = await get(`/api/devices/shizuku?serial=${encodeURIComponent(serial.value)}`)
  } catch (e) {
    toast(e.message, 'error')
  } finally {
    shizukuLoading.value = false
  }
}

onMounted(() => {
  if (activeTab.value === 'gadget' || sourceMode.value === 'device') {
    loadPkgList()
    loadAbi()
  }
  if (activeTab.value === 'perms' && permPackage.value) fetchPermState()
  if (activeTab.value === 'wireless') refreshShizuku()
})

function switchTab(k) {
  activeTab.value = k
  if (k === 'perms' && !permItems.value.length && permPackage.value) fetchPermState()
  if (k === 'wireless' && !shizuku.value) refreshShizuku()
}

onBeforeUnmount(() => {
  if (jobTimer) clearTimeout(jobTimer)
})
</script>

<template>
  <ModalShell title="非 Root 与注入工具箱（Gadget / 权限 / 无线调试）" width="760px" @close="emit('close')">
    <div class="tab-bar">
      <button class="tab-btn" :class="{ active: activeTab === 'gadget' }" @click="switchTab('gadget')">
        🧬 Gadget 注入（免 Root）
      </button>
      <button class="tab-btn" :class="{ active: activeTab === 'perms' }" @click="switchTab('perms')">
        🔑 权限预授权
      </button>
      <button class="tab-btn" :class="{ active: activeTab === 'wireless' }" @click="switchTab('wireless')">
        📶 无线调试 / Shizuku
      </button>
    </div>

    <!-- TAB 1: Gadget -->
    <div v-if="activeTab === 'gadget'" class="tab-body">
      <div class="hint-box blue">
        原理：把官方 frida-gadget 注入进目标 APK 并重新签名安装，App 启动时自带 Frida 服务端，<b>无需手机 Root、无需系统 frida-server</b>，适配 Android 12/13/14/15/16。
      </div>
      <div v-if="!serial" class="hint-box amber">当前未选择设备，重打包包将不会自动安装（仍可选择上传 APK 仅重打包下载）。</div>

      <div class="form-row">
        <label class="form-label">APK 来源</label>
        <div class="seg-group">
          <button class="seg-btn" :class="{ active: sourceMode === 'device' }" @click="sourceMode = 'device'">从设备提取已装应用</button>
          <button class="seg-btn" :class="{ active: sourceMode === 'upload' }" @click="sourceMode = 'upload'">上传本地 APK 文件</button>
        </div>
      </div>

      <div v-if="sourceMode === 'device'" class="form-row">
        <label class="form-label">目标包名</label>
        <div class="pkg-row">
          <input v-model="gForm.package" class="input mono flex1" list="gadget-pkg-list" placeholder="例如 com.example.app" />
          <datalist id="gadget-pkg-list">
            <option v-for="p in pkgList" :key="p.package" :value="p.package">{{ p.package }}</option>
          </datalist>
          <button class="btn btn-sm" :disabled="!serial || pkgLoading" @click="loadPkgList">{{ pkgLoading ? '读取中…' : '拉取列表' }}</button>
          <button class="btn btn-sm" :disabled="!serial || abiLoading" @click="loadAbi">{{ abiLoading ? '检测中…' : '检测 ABI' }}</button>
        </div>
      </div>

      <div v-else class="form-row">
        <label class="form-label">本地 APK</label>
        <div class="pkg-row">
          <input
            type="file"
            accept=".apk"
            class="file-input flex1"
            @change="selectedFile = $event.target.files?.[0] || null"
          />
        </div>
      </div>

      <div class="form-grid">
        <div class="form-row compact">
          <label class="form-label">CPU 架构 ABI</label>
          <input v-model="gForm.abi" class="input mono" placeholder="自动识别（如 arm64-v8a）" />
        </div>
        <div class="form-row compact">
          <label class="form-label">自定义注入类名（可选）</label>
          <input v-model="gForm.custom_inject_class" class="input mono" placeholder="默认自动找 Application" />
        </div>
      </div>

      <label class="check-row" title="App 在加载 so 时暂停，等 Python 连上并下发 Hook 后再继续，冷启动调用零遗漏">
        <input type="checkbox" v-model="gForm.on_load_wait" />
        <span>阻塞首启等待 Hook 挂载（推荐：抓「同意前收集」零遗漏，连接后自动放行）</span>
      </label>
      <label class="check-row warn-text" title="重签名后签名与原包不同，Android 不允许直接覆盖安装">
        <input type="checkbox" v-model="gForm.uninstall_first" />
        <span>安装前卸载原签名应用（注意：会清空原 App 本地数据与登录态）</span>
      </label>
      <label class="check-row">
        <input type="checkbox" v-model="gForm.grant_runtime_permissions" />
        <span>安装时预授权全部运行时权限（adb install -g，按需勾选）</span>
      </label>

      <div class="warn-banner">
        提示：强签名校验、加固壳或银行类 App 重打包后可能因自校验拒绝运行。建议先用普通应用或模拟器验证链路。
      </div>

      <div class="action-row">
        <button class="btn btn-accent btn-lg" :disabled="buildRunning || uploading" @click="startBuild">
          {{ uploading ? '上传 APK 中…' : buildRunning ? '正在反编译注入重签名…' : '开始注入并重打包安装' }}
        </button>
        <span class="muted small-note" v-if="!buildRunning">全过程自动完成：拉取/上传 → 反编译 → 插桩 → 签名 → 装机 → 自动连接 Hook</span>
      </div>

      <div v-if="job" class="job-box">
        <div class="job-head">
          <span>构建任务 #{{ job.job_id }}</span>
          <span class="chip" :class="job.status === 'done' ? 'chip-low' : job.status === 'error' ? 'chip-high' : 'chip-medium'">
            {{ job.status === 'running' ? '进行中' : job.status === 'done' ? '已完成' : '失败' }}
          </span>
        </div>
        <div class="log-box mono">
          <div v-for="(l, idx) in job.logs" :key="idx" class="log-line">{{ l.text }}</div>
        </div>
        <div v-if="job.status === 'error'" class="err-text">{{ job.error }}</div>
        <div v-if="job.status === 'done' && job.result && !job.result.installed" class="ok-text">
          重签名包已生成：{{ job.result.signed_apk }}（可用 adb install 手动安装）
        </div>
      </div>
    </div>

    <!-- TAB 2: 权限预授权 -->
    <div v-else-if="activeTab === 'perms'" class="tab-body">
      <div class="hint-box blue">
        通过 ADB 原生 `pm grant / revoke` 管理敏感运行时权限，<b>无需 Root、无需 frida-server</b>。适合验证「用户授予权限后是否超范围收集」「拒绝/撤销权限后是否仍偷跑读取」。
      </div>
      <div class="pkg-row perm-bar">
        <input v-model="permPackage" class="input mono flex1" placeholder="目标应用包名（如 com.example.app）" />
        <button class="btn" :disabled="permLoading" @click="fetchPermState">{{ permLoading ? '读取中…' : '读取权限状态' }}</button>
        <button class="btn btn-accent" :disabled="!!permBusy" @click="runPerm('all_grant')">一键全部授予</button>
        <button class="btn btn-danger-ghost" :disabled="!!permBusy" @click="runPerm('all_revoke')">一键全部撤销</button>
      </div>

      <div class="perm-grid">
        <div v-for="it in permItems" :key="it.key" class="perm-card">
          <div class="perm-info">
            <div class="perm-name">{{ it.label }}</div>
            <span class="chip" :class="it.granted ? 'chip-low' : 'chip-none'">{{ it.granted ? '已授予' : '未授予' }}</span>
          </div>
          <div class="perm-btns">
            <button class="btn btn-sm" :class="{ 'btn-accent': !it.granted }" :disabled="it.granted || !!permBusy" @click="runPerm('grant', [it.key])">授予</button>
            <button class="btn btn-sm" :disabled="!it.granted || !!permBusy" @click="runPerm('revoke', [it.key])">撤销</button>
          </div>
        </div>
      </div>
      <div class="warn-banner">
        注意：撤销（revoke）权限时 Android 系统可能会强制重启目标 App 进程；应用未声明的非运行时权限会跳过并提示不适用。
      </div>
    </div>

    <!-- TAB 3: 无线调试 / Shizuku -->
    <div v-else class="tab-body">
      <div class="sub-card">
        <div class="sub-title">📶 Android 11+ 无线调试连接</div>
        <div class="pkg-row">
          <input v-model="wAddress" class="input mono flex1" placeholder="设备 IP:连接端口（如 192.168.1.100:38025）" />
          <button class="btn btn-accent" :disabled="wBusy" @click="doWireless('connect', wAddress)">无线连接</button>
        </div>
        <div class="muted small-note">提示：手机「开发者选项 → 无线调试」页面显示的端口是连接端口；首次配对用下方的配对端口。</div>

        <div class="divider"></div>
        <div class="pair-label">首次使用配对（使用「使用配对码配对设备」弹窗里的端口和 6 位配对码）：</div>
        <div class="pkg-row">
          <input v-model="wPairAddr" class="input mono flex1" placeholder="IP:配对端口（如 192.168.1.100:42911）" />
          <input v-model="wPairCode" class="input mono code-input" placeholder="6位配对码" maxlength="8" />
          <button class="btn" :disabled="wBusy" @click="doWireless('pair', wPairAddr, wPairCode)">配对</button>
        </div>

        <div class="divider"></div>
        <div class="pkg-row">
          <button class="btn" :disabled="wBusy || !serial" @click="doWireless('tcpip')">将当前 USB 设备切换为无线监听 (tcpip 5555)</button>
          <button v-if="tcpipResult" class="btn btn-accent btn-sm" @click="wAddress = tcpipResult; doWireless('connect', tcpipResult)">
            立即无线连接 {{ tcpipResult }}
          </button>
        </div>
      </div>

      <div class="sub-card">
        <div class="sub-head-row">
          <span class="sub-title">🧩 Shizuku 状态检测</span>
          <button class="btn btn-sm" :disabled="shizukuLoading" @click="refreshShizuku">{{ shizukuLoading ? '检测中…' : '↻ 刷新' }}</button>
        </div>
        <div v-if="shizuku" class="sz-body">
          <div class="sz-tags">
            <span class="chip" :class="shizuku.installed ? 'chip-low' : 'chip-none'">{{ shizuku.installed ? '已安装 Shizuku' : '未安装 Shizuku' }}</span>
            <span class="chip" :class="shizuku.running ? 'chip-low' : 'chip-medium'">{{ shizuku.running ? `服务运行中 (PID ${shizuku.pid})` : '服务未运行' }}</span>
            <span v-if="shizuku.rish_uid" class="chip chip-low">{{ shizuku.rish_uid }}</span>
          </div>
          <div v-if="shizuku.rish_path" class="muted small-note">可执行脚本：{{ shizuku.rish_path }}</div>
          <p class="sz-note">{{ shizuku.note }}</p>
        </div>
      </div>
    </div>
  </ModalShell>
</template>

<style scoped>
.tab-bar {
  display: flex;
  gap: 8px;
  margin-bottom: 14px;
  border-bottom: 1px solid #223047;
  padding-bottom: 10px;
}
.tab-btn {
  background: #192232;
  color: #94a3b8;
  border: 1px solid #223047;
  border-radius: 7px;
  padding: 7px 13px;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.15s;
}
.tab-btn.active {
  color: #38bdf8;
  border-color: rgba(56, 189, 248, 0.5);
  background: rgba(56, 189, 248, 0.1);
}
.tab-body {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.hint-box {
  font-size: 12px;
  line-height: 1.6;
  padding: 8px 10px;
  border-radius: 7px;
  border: 1px solid #223047;
}
.hint-box.blue {
  color: #cbd5e1;
  background: rgba(56, 189, 248, 0.07);
  border-color: rgba(56, 189, 248, 0.25);
}
.hint-box.amber {
  color: #fbbf24;
  background: rgba(245, 158, 11, 0.08);
  border-color: rgba(245, 158, 11, 0.3);
}
.form-row {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.form-label {
  font-size: 12px;
  color: #94a3b8;
}
.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}
.seg-group {
  display: flex;
  gap: 6px;
}
.seg-btn {
  background: #192232;
  color: #94a3b8;
  border: 1px solid #223047;
  border-radius: 6px;
  padding: 6px 12px;
  font-size: 12px;
  cursor: pointer;
}
.seg-btn.active {
  color: #38bdf8;
  border-color: #38bdf8;
}
.pkg-row {
  display: flex;
  align-items: center;
  gap: 8px;
}
.flex1 {
  flex: 1;
  min-width: 0;
}
.file-input {
  color: #cbd5e1;
  font-size: 12px;
}
.check-row {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  font-size: 12px;
  color: #cbd5e1;
  cursor: pointer;
  line-height: 1.5;
}
.warn-text {
  color: #fbbf24;
}
.warn-banner {
  font-size: 11.5px;
  color: #fbbf24;
  background: rgba(245, 158, 11, 0.08);
  border: 1px dashed rgba(245, 158, 11, 0.35);
  border-radius: 6px;
  padding: 7px 10px;
}
.action-row {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
.btn-lg {
  padding: 9px 18px;
  font-size: 13px;
  font-weight: 600;
}
.small-note {
  font-size: 11px;
  color: #94a3b8;
}
.job-box {
  border: 1px solid #223047;
  border-radius: 8px;
  padding: 10px;
  background: #0d1320;
}
.job-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  margin-bottom: 8px;
}
.log-box {
  max-height: 180px;
  overflow-y: auto;
  font-size: 11px;
  color: #cbd5e1;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-all;
}
.err-text {
  color: #f43f5e;
  font-size: 12px;
  margin-top: 8px;
  white-space: pre-wrap;
  word-break: break-all;
}
.ok-text {
  color: #10b981;
  font-size: 12px;
  margin-top: 8px;
  word-break: break-all;
}
.perm-bar {
  flex-wrap: wrap;
}
.perm-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}
.perm-card {
  background: #192232;
  border: 1px solid #223047;
  border-radius: 8px;
  padding: 10px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.perm-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 6px;
}
.perm-name {
  font-size: 12px;
  font-weight: 500;
  color: #e2e8f0;
}
.perm-btns {
  display: flex;
  gap: 6px;
}
.sub-card {
  background: #192232;
  border: 1px solid #223047;
  border-radius: 8px;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.sub-head-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.sub-title {
  font-size: 13px;
  font-weight: 600;
  color: #e2e8f0;
}
.divider {
  height: 1px;
  background: #223047;
  margin: 4px 0;
}
.pair-label {
  font-size: 12px;
  color: #94a3b8;
}
.code-input {
  width: 130px;
}
.sz-body {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.sz-tags {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
.sz-note {
  font-size: 12px;
  color: #94a3b8;
  line-height: 1.6;
  margin: 4px 0 0;
}
</style>
