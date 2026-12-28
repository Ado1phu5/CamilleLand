import { reactive } from 'vue'
import { get, post, put, del } from './api'
import { DEFAULT_MODULES } from './constants'
import { createSessionSocket } from './ws'

const initialModuleEnabled = {}
DEFAULT_MODULES.forEach((m) => {
  initialModuleEnabled[m.name] = true
})

export const store = reactive({
  health: null,
  healthOk: false,
  mode: 'frida', // 'frida' | 'demo'
  devices: [],
  deviceSerial: '',
  devicesLoading: false,
  packages: [],
  pkgInput: '',
  starting: false,
  stopping: false,
  advOpen: false,
  adv: {
    launch_mode: 'am_attach',
    clear_data: false,
    evidence_delay_ms: 800,
    is_attach: false,
    wait_time: 0,
    host: '',
    enable_tracerpid_bypass: false,
    auto_t0: false,
  },
  modules: DEFAULT_MODULES.slice(),
  moduleEnabled: initialModuleEnabled,
  sessions: [],
  historyOpen: false,
  currentSid: null,
  sessionState: null,
  sessionMeta: null,
  sessionLoading: false,
  events: [],
  markers: [],
  selectedEventId: null,
  autoScroll: true,
  wsConnected: false,
  customHooks: [],
  customHooksLoading: false,
  ui: {
    showRules: false,
    showSdkRules: false,
    customHookModal: false,
    customHookPrefill: null,
  },
  toasts: [],
})

let toastSeq = 1
export function toast(message, type = 'info', duration = 3200) {
  if (!message) return
  const msg = String(message)
  if (store.toasts.some((t) => t.message === msg && t.type === type)) return
  const id = toastSeq++
  store.toasts.push({ id, message: msg, type })
  while (store.toasts.length > 3) store.toasts.shift()
  setTimeout(() => {
    const idx = store.toasts.findIndex((t) => t.id === id)
    if (idx >= 0) store.toasts.splice(idx, 1)
  }, duration)
}

export function isLiveStatus(status) {
  return status === 'starting' || status === 'running'
}

export function isSessionLive() {
  return !!(store.sessionState && isLiveStatus(store.sessionState.status))
}

// ---------------- 内部会话/WS 状态 ----------------
let sessionSocket = null
let wsReconnectTimer = null
let selectToken = 0
let seenIds = new Set()
let maxEventId = 0
let sdkSubjects = new Set()
let wsEverConnected = false

function closeSessionWs() {
  if (wsReconnectTimer) {
    clearTimeout(wsReconnectTimer)
    wsReconnectTimer = null
  }
  if (sessionSocket) {
    sessionSocket.close()
    sessionSocket = null
  }
  store.wsConnected = false
}

function computeStatsFromEvents(events) {
  const stats = { total: 0, risk: 0, high: 0, medium: 0, sdk_count: 0 }
  const sdkSet = new Set()
  for (const ev of events) {
    stats.total += 1
    if (ev.verdict_level && ev.verdict_level !== 'none') stats.risk += 1
    if (ev.verdict_level === 'high') stats.high += 1
    if (ev.verdict_level === 'medium') stats.medium += 1
    if (ev.is_third_party && ev.subject && ev.subject !== 'APP本身') sdkSet.add(ev.subject)
  }
  stats.sdk_count = sdkSet.size
  return stats
}

function syncModuleEnabledFromState(state) {
  if (!state || !Array.isArray(state.enabled_modules)) return
  // 仅在运行中或后端给出非空列表时同步开关显示
  if (!isLiveStatus(state.status) && state.enabled_modules.length === 0) return
  const set = new Set(state.enabled_modules)
  store.modules.forEach((m) => {
    store.moduleEnabled[m.name] = set.has(m.name)
  })
}

function applySessionState(state) {
  if (!state) return
  store.sessionState = {
    ...store.sessionState,
    ...state,
    stats: {
      total: 0,
      risk: 0,
      high: 0,
      medium: 0,
      sdk_count: 0,
      ...((store.sessionState && store.sessionState.stats) || {}),
      ...(state.stats || {}),
    },
  }
  if (Array.isArray(state.enabled_modules)) {
    syncModuleEnabledFromState(state)
  }
}

function pushEvent(ev) {
  if (!ev || typeof ev !== 'object') return
  if (ev.id !== undefined && ev.id !== null) {
    if (seenIds.has(ev.id)) return
    seenIds.add(ev.id)
    if (Number(ev.id) > maxEventId) maxEventId = Number(ev.id)
  }
  store.events.push(ev)
  if (store.events.length > 3000) {
    store.events.splice(0, store.events.length - 3000)
    seenIds = new Set(store.events.map((e) => e.id).filter((id) => id !== undefined && id !== null))
  }

  // 本地乐观更新统计（后端 status 到达时会以权威值覆盖）
  if (store.sessionState) {
    if (!store.sessionState.stats) store.sessionState.stats = computeStatsFromEvents(store.events)
    const st = store.sessionState.stats
    st.total = (st.total || 0) + 1
    if (ev.verdict_level && ev.verdict_level !== 'none') st.risk = (st.risk || 0) + 1
    if (ev.verdict_level === 'high') st.high = (st.high || 0) + 1
    if (ev.verdict_level === 'medium') st.medium = (st.medium || 0) + 1
    if (ev.is_third_party && ev.subject && ev.subject !== 'APP本身' && !sdkSubjects.has(ev.subject)) {
      sdkSubjects.add(ev.subject)
      st.sdk_count = Math.max((st.sdk_count || 0) + 1, sdkSubjects.size)
    }
  }
}

async function catchUpEvents(sid) {
  try {
    const data = await get(`/api/sessions/${sid}/events?after_id=${maxEventId}&limit=2000`)
    if (store.currentSid !== sid || !data || !Array.isArray(data.events)) return
    data.events.forEach(pushEvent)
  } catch {}
}

function openSessionWs(sid) {
  if (store.currentSid !== sid) return
  sessionSocket = createSessionSocket(sid, {
    onOpen() {
      if (store.currentSid !== sid) return
      store.wsConnected = true
      if (wsEverConnected) catchUpEvents(sid)
      wsEverConnected = true
    },
    onMessage(msg) {
      if (store.currentSid !== sid || !msg) return
      if (msg.type === 'event') {
        pushEvent(msg.data)
      } else if (msg.type === 'status') {
        applySessionState(msg.data)
      } else if (msg.type === 'markers') {
        store.markers = Array.isArray(msg.data) ? msg.data : []
      } else if (msg.type === 'marker') {
        const m = msg.data
        if (m) {
          const dup = store.markers.some(
            (x) =>
              (m.id !== undefined && x.id === m.id) ||
              (x.ts_ms === m.ts_ms && x.kind === m.kind && x.label === m.label)
          )
          if (!dup) {
            store.markers.push(m)
            if (store.markers.length > 200) store.markers.splice(0, store.markers.length - 200)
          }
        }
      }
    },
    onClose() {
      if (store.currentSid !== sid) return
      store.wsConnected = false
      if (wsReconnectTimer) clearTimeout(wsReconnectTimer)
      wsReconnectTimer = setTimeout(() => {
        wsReconnectTimer = null
        if (store.currentSid === sid) openSessionWs(sid)
      }, 2000)
    },
  })
}

// ---------------- 顶层 REST 操作 ----------------
export async function fetchHealth() {
  try {
    const data = await get('/api/health')
    store.health = data
    store.healthOk = !!(data && data.ok)
  } catch {
    store.healthOk = false
  }
}

export async function fetchModules() {
  try {
    const data = await get('/api/modules')
    if (Array.isArray(data) && data.length) {
      const labels = {}
      data.forEach((m) => {
        labels[m.name] = m.label
        if (!(m.name in store.moduleEnabled)) store.moduleEnabled[m.name] = true
      })
      store.modules = DEFAULT_MODULES.map((m) => ({ name: m.name, label: labels[m.name] || m.label }))
      data.forEach((m) => {
        if (!store.modules.some((x) => x.name === m.name)) store.modules.push(m)
      })
    }
  } catch {}
}

export async function fetchDevices(silent = true) {
  store.devicesLoading = true
  try {
    const data = await get('/api/devices')
    store.devices = Array.isArray(data) ? data : []
    if (store.devices.length && !store.devices.some((d) => d.id === store.deviceSerial)) {
      store.deviceSerial = store.devices[0].id
    }
    fetchPackages()
  } catch (e) {
    store.devices = []
    if (!silent) toast(e.message, 'error')
  } finally {
    store.devicesLoading = false
  }
}

export async function fetchPackages() {
  try {
    const q = store.deviceSerial ? `?serial=${encodeURIComponent(store.deviceSerial)}` : ''
    const data = await get(`/api/packages${q}`)
    store.packages = Array.isArray(data) ? data : []
  } catch {
    store.packages = []
  }
}

export async function fetchSessions() {
  try {
    const data = await get('/api/sessions')
    store.sessions = Array.isArray(data) ? data : []
  } catch {}
}

export async function fetchCustomHooks() {
  store.customHooksLoading = true
  try {
    const data = await get('/api/custom-hooks')
    store.customHooks = Array.isArray(data) ? data : []
  } catch (e) {
    toast(e.message, 'error')
  } finally {
    store.customHooksLoading = false
  }
}

export async function selectSession(sid, opts = {}) {
  if (!sid) return
  const token = ++selectToken
  closeSessionWs()
  store.currentSid = sid
  store.events = []
  store.markers = []
  store.selectedEventId = null
  store.sessionMeta = null
  store.sessionLoading = true
  seenIds = new Set()
  maxEventId = 0
  sdkSubjects = new Set()
  wsEverConnected = false
  if (opts.initialState) {
    store.sessionState = { ...opts.initialState }
  } else {
    store.sessionState = null
  }

  const [stateRes, evRes] = await Promise.allSettled([
    get(`/api/sessions/${sid}`),
    get(`/api/sessions/${sid}/events?limit=2000`),
  ])
  if (token !== selectToken || store.currentSid !== sid) return

  if (stateRes.status === 'fulfilled' && stateRes.value) {
    const r = stateRes.value
    store.sessionMeta = r.session || null
    if (r.markers) store.markers = r.markers
    applySessionState(r.state)
  }
  if (evRes.status === 'fulfilled' && evRes.value) {
    const list = Array.isArray(evRes.value.events) ? evRes.value.events : []
    list.forEach((ev) => {
      if (ev.id !== undefined && ev.id !== null) {
        seenIds.add(ev.id)
        if (Number(ev.id) > maxEventId) maxEventId = Number(ev.id)
      }
      if (ev.is_third_party && ev.subject && ev.subject !== 'APP本身') sdkSubjects.add(ev.subject)
      store.events.push(ev)
    })
    if (store.events.length > 3000) store.events.splice(0, store.events.length - 3000)
    if (!store.markers.length && Array.isArray(evRes.value.markers)) {
      store.markers = evRes.value.markers
    }
    if (!store.sessionState) {
      store.sessionState = {
        session_id: sid,
        package: store.sessionMeta?.package || '',
        mode: store.sessionMeta?.mode || 'frida',
        status: store.sessionMeta?.status || 'stopped',
        agreed: !!store.sessionMeta?.agreed,
        t0_ts_ms: store.sessionMeta?.t0_ts_ms || null,
        created_at: store.sessionMeta?.created_at || null,
        stats: computeStatsFromEvents(store.events),
      }
    } else if (!store.sessionState.stats || !store.sessionState.stats.total) {
      store.sessionState.stats = computeStatsFromEvents(store.events)
    }
    if (!sdkSubjects.size) {
      store.sessionState.stats.sdk_count = Math.max(store.sessionState.stats.sdk_count || 0, 0)
    }
  }
  if (store.sessionState && store.sessionState.stats) {
    store.sessionState.stats.sdk_count = Math.max(store.sessionState.stats.sdk_count || 0, sdkSubjects.size)
  }
  if (stateRes.status === 'rejected' && evRes.status === 'rejected') {
    toast(stateRes.reason?.message || '加载会话失败', 'error')
  }
  store.sessionLoading = false
  openSessionWs(sid)
}

export async function startSession({ demo = false, exactDemo = false } = {}) {
  if (store.starting) return
  const mode = demo ? 'demo' : store.mode
  let pkg = store.pkgInput.trim()
  if (demo || mode === 'demo') {
    if (!pkg) pkg = 'com.demo.privacy'
  }
  if (!pkg) {
    toast('请输入目标包名或进程 PID', 'error')
    return
  }
  let body
  if (exactDemo) {
    body = { package: 'com.demo.privacy', mode: 'demo', options: {} }
  } else {
    const selectedModules = store.modules.map((m) => m.name).filter((n) => store.moduleEnabled[n] !== false)
    if (selectedModules.length === 0) {
      toast('请至少开启一个 Hook 模块', 'error')
      return
    }
    const options = {
      device_serial: store.deviceSerial || null,
      launch_mode: store.adv.launch_mode || 'am_attach',
      is_attach: store.adv.launch_mode === 'attach',
      clear_data: !!store.adv.clear_data,
      evidence_delay_ms: Math.max(0, Number(store.adv.evidence_delay_ms) || 0),
      wait_time: Math.max(0, Number(store.adv.wait_time) || 0),
      enable_tracerpid_bypass: !!store.adv.enable_tracerpid_bypass,
      auto_t0: !!store.adv.auto_t0,
      use_modules: selectedModules.length === store.modules.length ? [] : selectedModules,
    }
    if (store.adv.host && store.adv.host.trim()) options.host = store.adv.host.trim()
    body = { package: pkg, mode, options }
  }
  store.starting = true
  try {
    const res = await post('/api/sessions', body)
    if (res && res.session_id) {
      store.mode = mode
      store.sessionState = res.state || null
      await selectSession(res.session_id, { initialState: res.state })
      fetchSessions()
      toast(mode === 'demo' ? '演示会话已启动' : `已启动检测：${pkg}`, 'success')
    }
  } catch (e) {
    toast(e.message || '启动检测失败', 'error', 5000)
  } finally {
    store.starting = false
  }
}

export async function startDemoSession() {
  store.mode = 'demo'
  return startSession({ demo: true, exactDemo: true })
}

export async function stopSession() {
  const sid = store.currentSid
  if (!sid || store.stopping) return
  store.stopping = true
  try {
    const res = await post(`/api/sessions/${sid}/stop`)
    if (res && res.state) applySessionState(res.state)
    else if (store.sessionState) store.sessionState.status = 'stopped'
    fetchSessions()
    toast('检测已停止', 'info')
  } catch (e) {
    toast(e.message, 'error')
  } finally {
    store.stopping = false
  }
}

export async function markAgreed(agreed, source = 'manual') {
  if (!store.currentSid) {
    toast('请先启动或选择一个会话', 'info')
    return false
  }
  if (store.sessionState?.status !== 'running') {
    toast('当前选中的是历史/未运行会话，不可修改同意状态（请启动新检测，或从历史会话切回运行中的会话）', 'info')
    return false
  }
  try {
    const res = await post(`/api/sessions/${store.currentSid}/agreed`, {
      agreed: !!agreed,
      source,
    })
    if (!store.sessionState) store.sessionState = { stats: {} }
    if (res && typeof res.agreed !== 'undefined') store.sessionState.agreed = res.agreed
    else store.sessionState.agreed = !!agreed
    if (res && 't0_ts_ms' in res) store.sessionState.t0_ts_ms = res.t0_ts_ms
    toast(agreed ? '已标记同意隐私政策，记录 T0' : '已重置为同意隐私政策前', 'success')
    return true
  } catch (e) {
    toast(e.message || 'T0 状态更新失败', 'error')
    return false
  }
}

export async function setModuleEnabled(moduleName, enable) {
  const prev = store.moduleEnabled[moduleName]
  store.moduleEnabled[moduleName] = enable
  if (isSessionLive() && store.currentSid) {
    try {
      const res = await post(`/api/sessions/${store.currentSid}/modules`, {
        module: moduleName,
        enable: !!enable,
      })
      if (res && Array.isArray(res.enabled_modules)) {
        const set = new Set(res.enabled_modules)
        store.modules.forEach((m) => {
          store.moduleEnabled[m.name] = set.has(m.name)
        })
      }
    } catch (e) {
      store.moduleEnabled[moduleName] = prev
      toast(`模块切换失败：${e.message}`, 'error')
    }
  }
}

export function exportReport(kind) {
  if (!store.currentSid) {
    toast('请先选择要导出的会话', 'info')
    return
  }
  const a = document.createElement('a')
  a.href = `/api/sessions/${store.currentSid}/export/${kind}`
  a.target = '_blank'
  a.rel = 'noopener'
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
}

// ---------------- 自定义 Hook ----------------
export function openCustomHookModal(prefill = null) {
  store.ui.customHookPrefill = prefill
  store.ui.customHookModal = true
}

export async function saveCustomHook(form) {
  const args = Array.isArray(form.args)
    ? form.args
    : String(form.args || '')
        .split(/[,，\n]/)
        .map((s) => s.trim())
        .filter(Boolean)
  const payload = {
    class_name: String(form.class_name || '').trim(),
    method_name: String(form.method_name || '').trim(),
    args,
    action: String(form.action || '').trim(),
    messages: String(form.messages || '').trim(),
    enabled: form.enabled !== false,
  }
  if (!payload.class_name || !payload.method_name || !payload.action) {
    toast('请填写类名、方法名和行为名称', 'error')
    return false
  }
  try {
    if (form.id) {
      await put(`/api/custom-hooks/${form.id}`, payload)
      toast('自定义 Hook 规则已更新', 'success')
    } else {
      await post('/api/custom-hooks', payload)
      toast('自定义 Hook 规则已保存', 'success')
    }
    await fetchCustomHooks()
    store.ui.customHookModal = false
    return true
  } catch (e) {
    toast(e.message || '保存失败', 'error')
    return false
  }
}

export async function toggleCustomHook(hook, enable) {
  const payload = {
    class_name: hook.class_name,
    method_name: hook.method_name,
    args: Array.isArray(hook.args) ? hook.args : [],
    action: hook.action || hook.method_name,
    messages: hook.messages || '',
    enabled: !!enable,
  }
  try {
    await put(`/api/custom-hooks/${hook.id}`, payload)
    hook.enabled = !!enable
  } catch (e) {
    toast(e.message, 'error')
  }
}

export async function deleteCustomHook(hook) {
  try {
    await del(`/api/custom-hooks/${hook.id}`)
    store.customHooks = store.customHooks.filter((h) => h.id !== hook.id)
    toast('已删除自定义 Hook 规则', 'success')
  } catch (e) {
    toast(e.message, 'error')
  }
}

export async function pushCustomHookToSession(hook) {
  if (!store.currentSid) {
    toast('当前没有选中的会话', 'info')
    return
  }
  const payload = {
    class_name: hook.class_name,
    method_name: hook.method_name,
    args: Array.isArray(hook.args) ? hook.args : [],
    action: hook.action || `自定义-${hook.method_name}`,
    messages: hook.messages || '',
  }
  try {
    await post(`/api/sessions/${store.currentSid}/custom-hook`, payload)
    toast('已下发到运行中的进程', 'success')
  } catch (e) {
    toast(e.message || '下发失败', 'error')
  }
}
