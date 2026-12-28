<style>
.server-cluster {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  flex-shrink: 0;
}

.server-btn {
  white-space: nowrap;
  border-color: rgba(56, 189, 248, 0.4);
  color: #38bdf8;
}

.server-btn.srv-ready {
  border-color: rgba(16, 185, 129, 0.45);
  color: #34d399;
}

.server-btn.srv-need {
  border-color: rgba(245, 158, 11, 0.65);
  background: rgba(245, 158, 11, 0.12);
  color: #fbbf24;
}

.server-state-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 4px 9px;
  border-radius: 20px;
  font-size: 11.5px;
  white-space: nowrap;
  cursor: pointer;
  user-select: none;
  border: 1px solid #2b3a52;
  color: #94a3b8;
  background: rgba(15, 22, 34, 0.8);
  transition: all 0.2s ease;
}

.server-state-pill .srv-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #64748b;
  flex-shrink: 0;
}

.server-state-pill.srv-ok {
  color: #34d399;
  border-color: rgba(16, 185, 129, 0.45);
  background: rgba(16, 185, 129, 0.12);
}

.server-state-pill.srv-ok .srv-dot {
  background: #10b981;
  box-shadow: 0 0 6px rgba(16, 185, 129, 0.8);
}

.server-state-pill.srv-down {
  color: #fbbf24;
  border-color: rgba(245, 158, 11, 0.55);
  background: rgba(245, 158, 11, 0.14);
}

.server-state-pill.srv-down .srv-dot {
  background: #f59e0b;
}

.server-state-pill.srv-busy .srv-dot {
  background: #38bdf8;
}

.server-state-pill:hover {
  border-color: #38bdf8;
}
.server-btn:hover:not(:disabled) {
  background: rgba(56, 189, 248, 0.12);
}
@media (max-width: 1560px) {
  .topbar-row {
    flex-wrap: nowrap;
    gap: 6px;
  }
  .device-select {
    max-width: 172px;
  }
  .pkg-input {
    width: 178px;
  }
}
</style>

<script setup>
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import {
  store,
  fetchDevices,
  fetchPackages,
  fetchSessions,
  startSession,
  stopSession,
  selectSession,
  exportReport,
  isLiveStatus,
} from '../store'
import { STATUS_LABELS } from '../constants'
import { formatDateTime, shortSid } from '../utils'
import { post, get } from '../api'
import { toast } from '../store'
import EnvCheckModal from './modals/EnvCheckModal.vue'
import PackagePicker from './PackagePicker.vue'

const envModalOpen = ref(false)
const envReport = ref(null)
const envLoading = ref(false)

const serverBusy = ref(false)
const serverState = ref('unknown') // ok | down | busy | unknown
const serverAccess = ref('') // full | jailed | ''
const prevServerOk = ref(false)
const serverMsg = ref('未检测')
let serverPollTimer = null

async function openEnvCheck() {
  envModalOpen.value = true
  envLoading.value = true
  try {
    envReport.value = await post('/api/devices/env-check', {
      serial: store.deviceSerial || '',
      try_adb_root: false,
    })
  } catch (err) {
    toast(`环境体检请求失败：${err.message}`, 'error')
    envModalOpen.value = false
  } finally {
    envLoading.value = false
  }
}

async function refreshServerStatus(silent = true) {
  if (store.mode === 'demo' || serverBusy.value) return
  try {
    const q = store.deviceSerial ? `?serial=${encodeURIComponent(store.deviceSerial)}` : ''
    const res = await get(`/api/devices/frida-server/status${q}`)
    serverAccess.value = (res && res.access) || ''
    serverState.value = res && res.frida_ok ? 'ok' : 'down'
    serverMsg.value = res && res.frida_ok ? `运行正常 (${res.latency_ms}ms)` : '未运行'
  } catch (err) {
    serverState.value = 'unknown'
    serverMsg.value = '状态未知'
    if (!silent) toast(`查询 server 状态失败：${err.message}`, 'error')
  }
}

watch(
  () => [store.deviceSerial, store.mode],
  () => {
    if (store.mode !== 'demo') {
      refreshServerStatus(true)
    }
  }
)

onMounted(() => {
  setTimeout(() => refreshServerStatus(true), 600)
  serverPollTimer = setInterval(() => refreshServerStatus(true), 8000)
})

onBeforeUnmount(() => {
  if (serverPollTimer) clearInterval(serverPollTimer)
})

async function onStartFridaServer() {
  if (serverBusy.value) return
  prevServerOk.value = serverState.value === 'ok'
  serverBusy.value = true
  serverState.value = 'busy'
  serverMsg.value = '启动中…'
  try {
    const res = await post('/api/devices/frida-server', {
      serial: store.deviceSerial || '',
      action: 'start',
    })
    if (res && res.ok) {
      serverState.value = 'ok'
      serverMsg.value = res.message || '运行正常'
      if (res.precheck) envReport.value = res.precheck
      toast(`frida-server 已就绪：${res.message || '握手成功'}`, 'success')
      if (envModalOpen.value) envModalOpen.value = false
    } else if (res && res.precheck_blocked) {
      serverState.value = 'down'
      serverMsg.value = (res && res.message) || '环境预检未通过'
      envReport.value = res.precheck || null
      envModalOpen.value = true
      toast('环境预检未通过，已拦截部署，请查看体检报告', 'error')
    } else {
      serverState.value = 'down'
      serverMsg.value = (res && res.message) || '启动失败'
      if (res && res.precheck) envReport.value = res.precheck
      toast((res && res.message) || 'frida-server 启动失败', 'error')
      if (envModalOpen.value) envModalOpen.value = false
    }
    await fetchDevices(false)
    if (res && res.ok) {
      await refreshServerStatus(true)
    }
  } catch (err) {
    serverState.value = 'down'
    serverMsg.value = `请求异常：${err.message}`
    toast(`拉起 frida-server 失败：${err.message}`, 'error')
  } finally {
    serverBusy.value = false
  }
}

const historyRef = ref(null)
const loadingHistory = ref(false)

const isLive = () => store.sessionState && isLiveStatus(store.sessionState.status)

function onModeChange(m) {
  store.mode = m
}

async function openHistory() {
  store.historyOpen = !store.historyOpen
  if (store.historyOpen) {
    loadingHistory.value = true
    await fetchSessions()
    loadingHistory.value = false
  }
}

function onDocClick(e) {
  if (store.historyOpen && historyRef.value && !historyRef.value.contains(e.target)) {
    store.historyOpen = false
  }
}

onMounted(() => document.addEventListener('mousedown', onDocClick))
onBeforeUnmount(() => document.removeEventListener('mousedown', onDocClick))

async function chooseSession(s) {
  const sid = s.session_id || s.id
  store.historyOpen = false
  if (!sid) return
  await selectSession(sid)
}

function onRefreshDevices() {
  fetchDevices(false)
}

function getSessStatus(s) {
  return s.live_state?.status || s.state?.status || s.status
}
</script>

<template>
  <header class="topbar">
    <div class="topbar-row">
      <!-- 品牌 + 健康状态 -->
      <div class="brand">
        <div class="brand-logo">CI</div>
        <div class="brand-text">
          <div class="brand-title">CAMILLE <span class="brand-sep">·</span> 隐私合规中岛</div>
          <div class="brand-sub mono">ANDROID PRIVACY WORKBENCH</div>
        </div>
      </div>

      <div class="health-pill" :title="store.health ? `ADB 设备数：${store.health.device_count ?? 0}，Web 构建：${store.health.web_built}` : '后端健康检查'">
        <span class="dot" :class="store.healthOk ? 'dot-green' : 'dot-red'"></span>
        <span class="health-text">{{ store.healthOk ? `Frida ${store.health?.frida_version || '就绪'}` : '后端离线' }}</span>
      </div>

      <!-- 模式切换 -->
      <div class="mode-switch">
        <button class="mode-btn" :class="{ active: store.mode === 'frida' }" @click="onModeChange('frida')">
          真实设备
        </button>
        <button class="mode-btn" :class="{ active: store.mode === 'demo' }" @click="onModeChange('demo')">
          演示模式
        </button>
      </div>

      <!-- 设备下拉 -->
      <div class="device-box">
        <select
          v-model="store.deviceSerial"
          class="select device-select"
          :disabled="store.mode === 'demo'"
          :title="store.mode === 'demo' ? '演示模式无需真机' : '选择目标 ADB/Frida 设备'"
          @change="fetchPackages"
        >
          <option value="">{{ store.devices.length ? '默认设备' : '无设备·可切演示模式' }}</option>
          <option v-for="d in store.devices" :key="d.id" :value="d.id">
            {{ d.name && d.name !== d.id ? `${d.name} (${d.id})` : d.id }}{{ d.frida_ok ? '' : ' [server未运行]' }}
          </option>
        </select>
        <button class="btn btn-sm icon-btn" title="刷新设备列表" :disabled="store.devicesLoading" @click="onRefreshDevices">
          <span :class="{ spin: store.devicesLoading }">↻</span>
        </button>
        <div class="server-cluster">
          <button
            class="btn btn-sm server-btn"
            :class="{ 'srv-ready': serverState === 'ok', 'srv-need': serverState === 'down' }"
            :title="serverState === 'ok' ? '设备 frida-server 正在运行，点击将停止并重新启动一个干净实例' : '自动检查并在设备上部署启动 frida-server：若未安装或版本不一致，会自动下载 16.5.9 对应架构版本并 push 启动（首次需数十秒下载）'"
            :disabled="serverBusy || store.mode === 'demo'"
            @click="onStartFridaServer"
          >
            {{ serverBusy ? (serverState === 'busy' && prevServerOk ? '重启中…' : '部署/拉起中…') : (serverState === 'ok' ? '↻ 重启 server' : '⚡ 拉起 server') }}
          </button>
          <span
            class="server-state-pill"
            :class="'srv-' + serverState"
            title="点击查看设备环境体检报告（Root / CPU 架构 / SELinux / server 现状）"
            @click="openEnvCheck"
          >
            <span class="srv-dot"></span>
            <span class="srv-text">
              {{
                store.mode === 'demo'
                  ? '演示无需 server'
                  : serverBusy || serverState === 'busy'
                  ? '部署/启动中…'
                  : serverState === 'ok'
                  ? 'server 运行中'
                  : serverState === 'down'
                  ? (serverAccess === 'jailed' ? '非 root 受限模式' : 'server 未运行')
                  : '检测 server…'
              }}
            </span>
          </span>
        </div>
      </div>

      <!-- 包名 / PID 选择器（自定义下拉面板，不随后台刷新消失） -->
      <PackagePicker />

      <!-- 主按钮 -->
      <button
        v-if="isLive()"
        class="btn btn-stop main-btn"
        :disabled="store.stopping"
        @click="stopSession"
      >
        ■ 停止检测
      </button>
      <button
        v-else
        class="btn btn-start main-btn"
        :disabled="store.starting"
        @click="startSession()"
      >
        {{ store.starting ? '启动中…' : '▶ 启动检测' }}
      </button>

      <button
        class="btn"
        :class="{ 'btn-accent': store.advOpen }"
        title="高级启动参数"
        @click="store.advOpen = !store.advOpen"
      >
        高级选项 {{ store.advOpen ? '▴' : '▾' }}
      </button>

      <div class="topbar-spacer"></div>

      <!-- 导出 -->
      <button class="btn" :disabled="!store.currentSid" title="导出当前选中会话的 Excel 合规报告" @click="exportReport('excel')">
        导出 Excel
      </button>
      <button class="btn" :disabled="!store.currentSid" title="导出当前选中会话的 Word 报告" @click="exportReport('word')">
        导出 Word
      </button>

      <!-- 历史会话 -->
      <div class="history-wrap" ref="historyRef">
        <button class="btn" :class="{ 'btn-accent': store.historyOpen }" @click="openHistory">
          历史会话 ▾
        </button>
        <Transition name="pop">
          <div v-if="store.historyOpen" class="history-panel">
            <div class="history-head">
              <span>历史会话记录</span>
              <button class="btn btn-ghost btn-sm" @click="fetchSessions">刷新</button>
            </div>
            <div v-if="loadingHistory" class="history-empty">加载中…</div>
            <div v-else-if="!store.sessions.length" class="history-empty">暂无历史会话</div>
            <div v-else class="history-list">
              <div
                v-for="(s, i) in store.sessions"
                :key="s.session_id || s.id || i"
                class="history-item"
                :class="{ active: (s.session_id || s.id) === store.currentSid }"
                @click="chooseSession(s)"
              >
                <div class="history-line1">
                  <span class="mono pkg">{{ s.package || '未知包名' }}</span>
                  <span class="chip" :class="s.mode === 'demo' ? 'chip-info' : 'chip-none'">
                    {{ s.mode === 'demo' ? '演示' : '真机' }}
                  </span>
                  <span
                    class="chip"
                    :class="{
                      'chip-low': getSessStatus(s) === 'running',
                      'chip-high': getSessStatus(s) === 'error',
                      'chip-none': !['running', 'error'].includes(getSessStatus(s)),
                    }"
                  >
                    {{ STATUS_LABELS[getSessStatus(s)] || getSessStatus(s) || '未知' }}
                  </span>
                </div>
                <div class="history-line2 mono">
                  <span>{{ formatDateTime(s.created_at) }}</span>
                  <span>{{ shortSid(s.session_id || s.id) }}</span>
                </div>
              </div>
            </div>
          </div>
        </Transition>
      </div>
    </div>

    <!-- 高级选项折叠抽屉 -->
    <Transition name="fade">
      <div v-if="store.advOpen" class="adv-drawer">
        <label class="adv-item">
          <span class="adv-name">注入方式</span>
          <select v-model="store.adv.launch_mode" class="select adv-mode-select">
            <option value="am_attach">冷启动拉起 + 抢注入（推荐，防 spawn 超时）</option>
            <option value="spawn">Frida 原生 spawn</option>
            <option value="attach">Attach 已运行进程</option>
          </select>
        </label>

        <label
          v-if="store.adv.launch_mode === 'am_attach'"
          class="adv-item switch-label"
          title="先 am force-stop 并 pm clear 清空应用数据，恢复首次启动隐私弹窗状态（用于测同意前收集）"
        >
          <span class="switch">
            <input type="checkbox" v-model="store.adv.clear_data" />
            <span class="slider"></span>
          </span>
          <span>清除数据复现首启弹窗</span>
        </label>

        <label class="adv-item" title="敏感行为触发后延迟该时间再截取证图，确保截到权限弹窗等界面变化结果；0 为立即截图">
          <span class="adv-name">取证截图延迟(ms)</span>
          <input type="number" min="0" max="5000" step="100" v-model.number="store.adv.evidence_delay_ms" class="input adv-num mono" style="width: 82px" />
        </label>

        <label class="adv-item">
          <span class="adv-name">延迟 Hook (秒)</span>
          <input type="number" min="0" step="1" v-model.number="store.adv.wait_time" class="input adv-num mono" />
        </label>

        <label class="adv-item host-item">
          <span class="adv-name">远程 Frida Host</span>
          <input
            type="text"
            v-model="store.adv.host"
            class="input mono host-input"
            placeholder="留空用 USB/设备，例 127.0.0.1:27042"
          />
        </label>

        <label class="adv-item switch-label">
          <span class="switch">
            <input type="checkbox" v-model="store.adv.enable_tracerpid_bypass" />
            <span class="slider"></span>
          </span>
          <span>绕过 TracerPid 反调试</span>
        </label>

        <label class="adv-item switch-label" title="启动即视为已同意隐私政策（auto_t0）">
          <span class="switch">
            <input type="checkbox" v-model="store.adv.auto_t0" />
            <span class="slider"></span>
          </span>
          <span>启动即视为已同意（auto_t0）</span>
        </label>
      </div>
    </Transition>

    <EnvCheckModal
      v-if="envModalOpen"
      :report="envReport"
      :loading="envLoading"
      :launching="serverBusy"
      @close="envModalOpen = false"
      @recheck="openEnvCheck"
      @launch="onStartFridaServer"
    />
  </header>
</template>

<style scoped>
.topbar {
  position: relative;
  z-index: 100;
  background: linear-gradient(180deg, #131b29 0%, #101723 100%);
  border-bottom: 1px solid var(--border);
  flex-shrink: 0;
}

.topbar-row {
  display: flex;
  align-items: center;
  flex-wrap: nowrap;
  gap: 8px;
  padding: 8px 14px;
}

.brand {
  display: flex;
  align-items: center;
  gap: 9px;
  padding-right: 6px;
}

.brand-logo {
  width: 32px;
  height: 32px;
  border-radius: 8px;
  background: linear-gradient(135deg, rgba(56, 189, 248, 0.25), rgba(56, 189, 248, 0.05));
  border: 1px solid rgba(56, 189, 248, 0.5);
  color: var(--accent);
  font-family: var(--mono);
  font-weight: 700;
  font-size: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 0 16px rgba(56, 189, 248, 0.15);
}

.brand-title {
  font-size: 14px;
  font-weight: 700;
  letter-spacing: 0.3px;
  white-space: nowrap;
}

.brand-sep {
  color: var(--accent);
}

.brand-sub {
  font-size: 9px;
  color: #64748b;
  letter-spacing: 1.4px;
}

.health-pill {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 5px 9px;
  background: rgba(11, 15, 23, 0.6);
  border: 1px solid var(--border);
  border-radius: 999px;
  font-size: 11.5px;
  color: var(--muted);
  white-space: nowrap;
}

.mode-switch {
  display: flex;
  background: #0b121d;
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 2px;
}

.mode-btn {
  border: none;
  background: transparent;
  color: var(--muted);
  padding: 4px 10px;
  font-size: 12px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.18s ease;
  white-space: nowrap;
}

.mode-btn.active {
  background: rgba(56, 189, 248, 0.18);
  color: var(--accent);
  font-weight: 600;
}

.device-box {
  display: flex;
  align-items: center;
  gap: 4px;
}

.device-select {
  width: 175px;
  font-size: 12px;
  padding: 5px 8px;
}

.icon-btn {
  padding: 5px 8px;
}

.spin {
  display: inline-block;
  animation: rotate 0.8s linear infinite;
}

@keyframes rotate {
  to {
    transform: rotate(360deg);
  }
}

.pkg-input {
  width: 205px;
  min-width: 130px;
  flex-shrink: 1;
  padding: 6px 10px;
  font-size: 12px;
}

.main-btn {
  padding: 6px 16px;
  font-size: 13px;
}

.topbar-spacer {
  flex: 1;
  min-width: 4px;
}

.history-wrap {
  position: relative;
}

.history-panel {
  position: absolute;
  right: 0;
  top: calc(100% + 6px);
  width: 340px;
  max-height: 420px;
  background: #131b28;
  border: 1px solid #2b3b55;
  border-radius: 10px;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.6);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  z-index: 300;
}

.history-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 9px 12px;
  border-bottom: 1px solid var(--border);
  font-weight: 600;
  font-size: 12.5px;
}

.history-empty {
  padding: 24px;
  text-align: center;
  color: var(--muted);
}

.history-list {
  overflow-y: auto;
}

.history-item {
  padding: 9px 12px;
  border-bottom: 1px solid rgba(34, 48, 71, 0.55);
  cursor: pointer;
  transition: background 0.15s ease;
}

.history-item:hover {
  background: var(--panel-2);
}

.history-item.active {
  background: rgba(56, 189, 248, 0.09);
  border-left: 3px solid var(--accent);
  padding-left: 9px;
}

.history-line1 {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
}

.history-line1 .pkg {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 12px;
  font-weight: 600;
}

.history-line2 {
  display: flex;
  justify-content: space-between;
  margin-top: 5px;
  font-size: 10.5px;
  color: var(--muted);
}

.adv-drawer {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 18px;
  padding: 10px 16px;
  background: #0f1622;
  border-top: 1px solid rgba(34, 48, 71, 0.8);
}

.adv-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: #cbd5e1;
}

.switch-label {
  cursor: pointer;
}

.adv-name {
  color: var(--muted);
  white-space: nowrap;
}

.adv-mode-select {
  min-width: 270px;
}

.adv-num {
  width: 70px;
  padding: 4px 8px;
}

.host-input {
  width: 225px;
  padding: 4px 8px;
}

@media (max-width: 1420px) {
  .topbar-row {
    gap: 6px;
    padding: 7px 10px;
  }
  .brand-title {
    font-size: 13px;
  }
  .brand-sub {
    display: none;
  }
  .device-select {
    width: 146px;
  }
  .pkg-input {
    width: 168px;
  }
  .topbar-row > .btn {
    padding: 5px 9px;
    font-size: 12px;
  }
  .main-btn {
    padding: 6px 12px;
  }
}
</style>
