<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { get, post } from '../api'
import { createScreenSocket } from '../ws'
import { store, markAgreed, startDemoSession, isLiveStatus, toast } from '../store'
import { MARKER_COLORS } from '../constants'
import { formatHMS } from '../utils'

const imgUrl = ref('')
const screenError = ref('')
const wsOpen = ref(false)
const fps = ref(0)
const hasFrame = ref(false)
const liveCapture = ref(false) // 实时捕捉截图默认关闭，手动开启后才持续拉流
const snapBusy = ref(false)
const tapAgreeNext = ref(false)
const tapBusy = ref(false)
const screenSize = ref({ width: 1080, height: 1920 })
const ripples = ref([])
const screenBoxRef = ref(null)

let screenSocket = null
let reconnectTimer = null
let lastObjUrl = null
let frameTimes = []
let rippleSeq = 1
const nowTick = ref(Date.now())
const viewportH = ref(window.innerHeight)
let clockTimer = null
let demoFrameTimer = null
let demoObjUrl = null
const demoImgUrl = ref('')

const isDemoSession = computed(() => store.sessionState?.mode === 'demo' && !!store.currentSid)
const displayImgUrl = computed(() => {
  if (isDemoSession.value && demoImgUrl.value) return demoImgUrl.value
  if (!screenError.value) return imgUrl.value
  return ''
})
const hasDisplayFrame = computed(() => !!displayImgUrl.value)

async function fetchDemoFrame() {
  if (!isDemoSession.value || !store.currentSid) return
  try {
    const resp = await fetch(`/api/sessions/${store.currentSid}/screen-frame?t=${Date.now()}`)
    if (!resp.ok) return
    const blob = await resp.blob()
    const url = URL.createObjectURL(blob)
    if (demoObjUrl) URL.revokeObjectURL(demoObjUrl)
    demoObjUrl = url
    demoImgUrl.value = url
    screenSize.value = { width: 216, height: 384 }
  } catch {
    // 忽略单次拉帧失败
  }
}

watch(
  () => [store.currentSid, isDemoSession.value],
  () => {
    if (demoObjUrl) {
      URL.revokeObjectURL(demoObjUrl)
      demoObjUrl = null
    }
    demoImgUrl.value = ''
    if (isDemoSession.value) {
      fetchDemoFrame()
    } else {
      loadScreenSize()
    }
  }
)

function connectScreen() {
  if (screenSocket) {
    screenSocket.close()
    screenSocket = null
  }
  if (reconnectTimer) {
    clearTimeout(reconnectTimer)
    reconnectTimer = null
  }
  if (!liveCapture.value) return
  const serial = store.deviceSerial || ''
  screenSocket = createScreenSocket(serial, {
    onOpen() {
      wsOpen.value = true
      if (document.hidden && screenSocket && screenSocket.send) {
        screenSocket.send('pause')
      }
    },
    onFrame(blob) {
      screenError.value = ''
      hasFrame.value = true
      const url = URL.createObjectURL(blob)
      const old = lastObjUrl
      lastObjUrl = url
      imgUrl.value = url
      if (old) setTimeout(() => URL.revokeObjectURL(old), 1500)
      const now = Date.now()
      frameTimes.push(now)
      frameTimes = frameTimes.filter((t) => now - t < 2000)
      fps.value = Math.max(1, Math.round(frameTimes.length / 2))
    },
    onError(message) {
      screenError.value = message || '未检测到 ADB 设备或截图失败'
      fps.value = 0
      frameTimes = []
    },
    onClose() {
      wsOpen.value = false
      fps.value = 0
      if (screenSocket && liveCapture.value) {
        reconnectTimer = setTimeout(connectScreen, 2000)
      }
    },
  })
}

watch(
  () => store.deviceSerial,
  () => {
    connectScreen()
    loadScreenSize()
  }
)

watch(liveCapture, (on) => {
  if (on) {
    connectScreen()
  } else {
    const s = screenSocket
    screenSocket = null
    if (s) s.close()
    if (reconnectTimer) {
      clearTimeout(reconnectTimer)
      reconnectTimer = null
    }
    wsOpen.value = false
    fps.value = 0
  }
})

async function snapOnce() {
  if (snapBusy.value) return
  if (isDemoSession.value) {
    fetchDemoFrame()
    return
  }
  snapBusy.value = true
  try {
    const q = store.deviceSerial ? `?serial=${encodeURIComponent(store.deviceSerial)}` : ''
    const resp = await fetch(`/api/screen/snapshot${q}?t=${Date.now()}`)
    if (!resp.ok) throw new Error('未检测到设备或截图失败')
    const blob = await resp.blob()
    const url = URL.createObjectURL(blob)
    if (lastObjUrl) URL.revokeObjectURL(lastObjUrl)
    lastObjUrl = url
    imgUrl.value = url
    hasFrame.value = true
    screenError.value = ''
    loadScreenSize()
  } catch (err) {
    toast(`截屏失败：${err.message}`, 'error')
  } finally {
    snapBusy.value = false
  }
}

async function loadScreenSize() {
  try {
    const q = store.deviceSerial ? `?serial=${encodeURIComponent(store.deviceSerial)}` : ''
    const data = await get(`/api/screen/size${q}`)
    if (data && Number(data.width) > 0 && Number(data.height) > 0) {
      screenSize.value = { width: Number(data.width), height: Number(data.height) }
    }
  } catch {
    // 使用默认分辨率或图片 naturalWidth/naturalHeight 兜底
  }
}

function onResize() {
  viewportH.value = window.innerHeight
}

function onVisibilityChange() {
  if (!screenSocket || !screenSocket.send) return
  screenSocket.send(document.hidden ? 'pause' : 'resume')
}

onMounted(() => {
  connectScreen()
  loadScreenSize()
  window.addEventListener('resize', onResize)
  document.addEventListener('visibilitychange', onVisibilityChange)
  clockTimer = setInterval(() => {
    nowTick.value = Date.now()
    const cutoff = Date.now() - 2000
    frameTimes = frameTimes.filter((t) => t >= cutoff)
    if (!frameTimes.length) fps.value = 0
  }, 1000)
  demoFrameTimer = setInterval(fetchDemoFrame, 1200)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', onResize)
  document.removeEventListener('visibilitychange', onVisibilityChange)
  if (screenSocket) {
    screenSocket.close()
    screenSocket = null
  }
  if (reconnectTimer) clearTimeout(reconnectTimer)
  if (clockTimer) clearInterval(clockTimer)
  if (demoFrameTimer) clearInterval(demoFrameTimer)
  if (lastObjUrl) URL.revokeObjectURL(lastObjUrl)
  if (demoObjUrl) URL.revokeObjectURL(demoObjUrl)
})

const screenStatusTag = computed(() => {
  if (isDemoSession.value && demoImgUrl.value) {
    return { text: '模拟画面 · 演示', cls: 'chip-low' }
  }
  if (!liveCapture.value) {
    return hasDisplayFrame.value
      ? { text: '静态定格画面（实时捕捉已关）', cls: 'chip-none' }
      : { text: '实时捕捉已关闭', cls: 'chip-none' }
  }
  if (hasFrame.value && !screenError.value && fps.value > 0) {
    return { text: `实时捕捉中 · ${fps.value}fps`, cls: 'chip-low' }
  }
  if (screenError.value) return { text: '等待设备画面', cls: 'chip-medium' }
  return { text: wsOpen.value ? '等待设备画面' : '投屏连接中', cls: 'chip-none' }
})

const maxScreenH = computed(() => {
  // 为顶栏、状态行、三键导航与下方时间轴预留空间，保证中栏完整可见
  return Math.max(170, Math.min(352, viewportH.value - 505))
})

const phoneFrameStyle = computed(() => {
  const ratio = screenSize.value.width / (screenSize.value.height || 1) || 9 / 19.5
  const h = maxScreenH.value
  const w = Math.round(Math.min(252, h * ratio))
  return { width: `${w}px`, '--screen-max-h': `${h}px` }
})

function addRipple(xPct, yPct) {
  const id = rippleSeq++
  ripples.value.push({ id, xPct, yPct })
  setTimeout(() => {
    ripples.value = ripples.value.filter((r) => r.id !== id)
  }, 650)
}

async function onScreenClick(e) {
  if (!hasDisplayFrame.value || !screenBoxRef.value || tapBusy.value) {
    toast('当前无画面，可在演示模式下体验点击弹窗记 T0 与报告导出', 'info')
    return
  }
  const boxRect = screenBoxRef.value.getBoundingClientRect()
  const xPct = ((e.clientX - boxRect.left) / boxRect.width) * 100
  const yPct = ((e.clientY - boxRect.top) / boxRect.height) * 100
  addRipple(xPct, yPct)

  const imgEl = screenBoxRef.value.querySelector('img')
  const targetRect = imgEl ? imgEl.getBoundingClientRect() : boxRect
  const rx = Math.min(1, Math.max(0, (e.clientX - targetRect.left) / targetRect.width))
  const ry = Math.min(1, Math.max(0, (e.clientY - targetRect.top) / targetRect.height))

  if (isDemoSession.value) {
    if (!state.value?.agreed && (ry >= 0.55 || tapAgreeNext.value)) {
      tapAgreeNext.value = false
      const ok = await markAgreed(true, 'screen_tap')
      if (ok) toast('已模拟点击「同意」按钮，T0 时间点已记录', 'success')
    } else if (!state.value?.agreed) {
      toast('演示模式：点击屏幕底部按钮区域（下方 40% 区域）即可模拟同意并记录 T0', 'info')
    }
    return
  }

  let w = screenSize.value.width
  let h = screenSize.value.height
  try {
    const q = store.deviceSerial ? `?serial=${encodeURIComponent(store.deviceSerial)}` : ''
    const data = await get(`/api/screen/size${q}`)
    if (data && data.width > 0 && data.height > 0) {
      w = Number(data.width)
      h = Number(data.height)
      screenSize.value = { width: w, height: h }
    }
  } catch {
    const img = screenBoxRef.value.querySelector('img')
    if (img && img.naturalWidth) {
      w = img.naturalWidth
      h = img.naturalHeight
    }
  }
  const x = Math.round(rx * w)
  const y = Math.round(ry * h)
  tapBusy.value = true
  try {
    await post('/api/screen/tap', { x, y, serial: store.deviceSerial || '' })
    if (tapAgreeNext.value) {
      const ok = await markAgreed(true, 'screen_tap')
      if (ok) tapAgreeNext.value = false
    }
  } catch (err) {
    toast(`点击下发失败：${err.message}`, 'error')
  } finally {
    tapBusy.value = false
  }
}

async function sendKey(keycode) {
  try {
    await post('/api/screen/key', { keycode, serial: store.deviceSerial || '' })
  } catch (err) {
    toast(`按键执行失败：${err.message}`, 'error')
  }
}

// ---------------- 时间轴计算 ----------------
const state = computed(() => store.sessionState)

const startTs = computed(() => {
  const s = state.value
  if (s?.created_at) return Number(s.created_at)
  const startMarker = store.markers.find((m) => m.kind === 'start')
  if (startMarker?.ts_ms) return Number(startMarker.ts_ms)
  if (store.markers.length && store.markers[0].ts_ms) return Number(store.markers[0].ts_ms)
  return null
})

const endTs = computed(() => {
  const s = startTs.value
  if (!s) return null
  if (s && state.value && isLiveStatus(state.value.status)) {
    return Math.max(s + 1000, nowTick.value)
  }
  let last = s + 1000
  for (const m of store.markers) if (m.ts_ms && m.ts_ms > last) last = m.ts_ms
  if (state.value?.t0_ts_ms && state.value.t0_ts_ms > last) last = state.value.t0_ts_ms
  if (store.events.length) {
    const lastEvTs = store.events[store.events.length - 1]?.ts_ms
    if (lastEvTs && lastEvTs > last) last = lastEvTs
  }
  return last
})

const t0Ts = computed(() => state.value?.t0_ts_ms || null)

const t0Pct = computed(() => {
  const s = startTs.value
  const e = endTs.value
  if (!s || !e || !t0Ts.value) return 0
  const pct = ((t0Ts.value - s) / Math.max(1, e - s)) * 100
  return Math.min(100, Math.max(0, pct))
})

const durationText = computed(() => {
  if (!startTs.value || !endTs.value) return '--'
  const sec = Math.max(0, Math.round((endTs.value - startTs.value) / 1000))
  return `${sec}s`
})

const recentMarkers = computed(() => store.markers.slice(-4).reverse())

function markerColor(kind) {
  return MARKER_COLORS[kind] || '#94a3b8'
}

function markerLeft(m) {
  if (!startTs.value || !endTs.value || !m.ts_ms) return 0
  const pct = ((m.ts_ms - startTs.value) / Math.max(1, endTs.value - startTs.value)) * 100
  return Math.min(99.5, Math.max(0, pct))
}
</script>

<template>
  <section class="phone-stage">
    <!-- 投屏卡片 -->
    <div class="panel stage-panel">
      <div class="panel-header stage-head">
        <span class="panel-title">实时投屏取证</span>
        <button
          class="btn btn-xs cap-btn"
          :class="{ 'cap-on': liveCapture }"
          :title="liveCapture ? '点击关闭实时抓屏拉流（彻底停止后台 screencap）' : '开启实时抓屏投屏（默认关闭以节省模拟器资源）'"
          @click="liveCapture = !liveCapture"
        >
          <span class="cap-dot"></span>
          实时捕捉截图：{{ liveCapture ? '开' : '关' }}
        </button>
      </div>
      <div class="stage-subbar">
        <span class="chip" :class="screenStatusTag.cls">{{ screenStatusTag.text }}</span>
        <button class="btn btn-xs snap-btn" :disabled="snapBusy || isDemoSession" title="仅手动抓取一张当前屏幕静态画面，不开启持续拉流" @click="snapOnce">
          {{ snapBusy ? '截取中…' : '截一帧' }}
        </button>
      </div>

      <div class="stage-body">
        <div class="phone-frame" :style="phoneFrameStyle">
          <div class="phone-notch">
            <span class="earpiece"></span>
            <span class="camera-dot"></span>
          </div>
          <div class="screen-area">
            <div ref="screenBoxRef" class="screen-box" :class="{ clickable: hasDisplayFrame }" @click="onScreenClick">
              <img
                v-if="displayImgUrl"
                :src="displayImgUrl"
                class="screen-img"
                alt="设备投屏画面"
                draggable="false"
              />
              <div v-else class="screen-placeholder">
                <div class="placeholder-icon">📱</div>
                <div class="placeholder-title">{{ screenError ? '未检测到设备画面' : (liveCapture ? '正在等待投屏画面' : '实时捕捉截图未开启') }}</div>
                <div class="placeholder-desc">
                  {{ screenError || (liveCapture ? '请连接 ADB 设备并确认屏幕常亮。' : '默认关闭不抓屏。可点上方「截一帧」看静态画面，或开启实时捕捉。') }}
                </div>
                <button v-if="!screenError" class="btn btn-accent btn-sm demo-btn" @click.stop="liveCapture = true">
                  ▶ 开启实时捕捉
                </button>
                <button class="btn btn-sm demo-btn" :disabled="store.starting" @click.stop="startDemoSession">
                  启动演示会话
                </button>
              </div>

              <!-- 点击涟漪 -->
              <span
                v-for="r in ripples"
                :key="r.id"
                class="tap-ripple"
                :style="{ left: r.xPct + '%', top: r.yPct + '%' }"
              ></span>
            </div>
          </div>
          <div class="phone-home-bar"><span></span></div>
        </div>

        <!-- 三键导航 -->
        <div class="nav-keys">
          <button class="btn nav-btn" title="KEYCODE_BACK" @click="sendKey('KEYCODE_BACK')">◀ 返回</button>
          <button class="btn nav-btn" title="KEYCODE_HOME" @click="sendKey('KEYCODE_HOME')">● 桌面</button>
          <button class="btn nav-btn" title="KEYCODE_APP_SWITCH" @click="sendKey('KEYCODE_APP_SWITCH')">▢ 多任务</button>
        </div>

        <!-- T0 联动勾选 -->
        <div class="tap-tools">
          <label class="t0-check" :title="state?.status === 'running' ? '勾选后下一次成功点击画面将自动记录隐私政策同意 T0' : '仅运行中的会话可记录 T0'">
            <input type="checkbox" v-model="tapAgreeNext" :disabled="state?.status !== 'running'" />
            <span>下次点击画面视为同意隐私政策（记 T0）</span>
          </label>
          <button class="btn btn-sm link-agree-btn" :disabled="!store.currentSid || state?.status !== 'running'" @click="markAgreed(true, 'manual')">
            无弹窗？直接标记已同意
          </button>
        </div>
      </div>
    </div>

    <!-- 会话时间轴卡片 -->
    <div class="panel timeline-panel">
      <div class="panel-header tl-head">
        <span class="panel-title">会话时间轴</span>
        <div class="tl-meta mono">
          <span>开始 {{ formatHMS(startTs) }}</span>
          <span class="sep">·</span>
          <span>跨度 {{ durationText }}</span>
        </div>
      </div>

      <div class="tl-body">
        <div v-if="!startTs" class="tl-empty muted">启动会话后展示开始时间与同意 T0 分界线</div>
        <template v-else>
          <div class="tl-track-wrap">
            <div class="tl-track">
              <!-- 未触发 T0 时整条为同意前淡红，触发后 T0 左侧淡红、右侧淡绿 -->
              <div class="tl-seg-before" :style="{ width: (t0Ts ? t0Pct : 100) + '%' }"></div>
              <div v-if="t0Ts" class="tl-seg-after" :style="{ left: t0Pct + '%' }"></div>

              <!-- 标记刻度 -->
              <span
                v-for="(m, i) in store.markers"
                :key="m.id || i"
                class="tl-tick"
                :style="{ left: markerLeft(m) + '%', background: markerColor(m.kind) }"
                :title="`${formatHMS(m.ts_ms)} ${m.label}`"
              ></span>

              <!-- T0 竖线 -->
              <div v-if="t0Ts" class="tl-t0-line" :style="{ left: t0Pct + '%' }">
                <span class="tl-t0-flag mono">T0</span>
              </div>
            </div>
            <div class="tl-scale mono">
              <span class="scale-start">0s</span>
              <span
                v-if="!t0Ts || t0Pct >= 24"
                class="before-label"
                :style="{ left: (t0Ts ? t0Pct / 2 : 50) + '%' }"
              >同意前</span>
              <span
                v-if="t0Ts && 100 - t0Pct >= 24"
                class="after-label"
                :style="{ left: ((100 + t0Pct) / 2) + '%' }"
              >同意后</span>
              <span class="scale-end">{{ durationText }}</span>
            </div>
          </div>

          <div class="marker-list">
            <div v-if="!recentMarkers.length" class="muted no-marker">暂无标记</div>
            <div v-for="(m, i) in recentMarkers" :key="m.id || i" class="marker-row">
              <span class="marker-dot" :style="{ background: markerColor(m.kind) }"></span>
              <span class="mono marker-time">{{ formatHMS(m.ts_ms) }}</span>
              <span class="marker-label" :title="m.label">{{ m.label }}</span>
            </div>
          </div>
        </template>
      </div>
    </div>
  </section>
</template>

<style scoped>
.phone-stage {
  display: flex;
  flex-direction: column;
  gap: 10px;
  min-height: 0;
  min-width: 0;
  height: 100%;
  overflow-y: auto;
  overflow-x: hidden;
}

.stage-panel {
  flex-shrink: 0;
}

.stage-head {
  padding: 9px 12px 6px;
}

.stage-subbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  padding: 0 12px 6px;
}

.btn-xs {
  font-size: 11px;
  padding: 3px 8px;
  border-radius: 6px;
}

.cap-btn {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  color: #94a3b8;
  border-color: #2b3a52;
}

.cap-btn .cap-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #475569;
}

.cap-btn.cap-on {
  color: #38bdf8;
  border-color: rgba(56, 189, 248, 0.5);
  background: rgba(56, 189, 248, 0.1);
}

.cap-btn.cap-on .cap-dot {
  background: #38bdf8;
}

.stage-body {
  padding: 10px 10px 11px;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.phone-frame {
  background: #0a0e16;
  border: 2px solid #26344a;
  border-radius: 28px;
  padding: 6px 6px 5px;
  box-shadow: 0 14px 34px rgba(0, 0, 0, 0.45), inset 0 0 0 1px rgba(56, 189, 248, 0.08);
  transition: width 0.25s ease;
}

.phone-notch {
  height: 15px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
}

.earpiece {
  width: 38px;
  height: 4px;
  border-radius: 3px;
  background: #223047;
}

.camera-dot {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: #1d2b40;
}

.screen-area {
  border-radius: 20px;
  overflow: hidden;
  background: #080c13;
  border: 1px solid rgba(34, 48, 71, 0.7);
}

.screen-box {
  position: relative;
  width: 100%;
  aspect-ratio: 9 / 19.5;
  max-height: var(--screen-max-h, 352px);
  overflow: hidden;
  user-select: none;
  background: radial-gradient(circle at 50% 30%, #142033 0%, #0a101b 75%);
  display: flex;
  align-items: stretch;
  justify-content: center;
}

.screen-box.clickable {
  cursor: crosshair;
}

.screen-img {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
  pointer-events: none;
}

.screen-placeholder {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 16px 14px;
  gap: 8px;
}

.placeholder-icon {
  font-size: 30px;
  filter: grayscale(0.3);
  opacity: 0.75;
}

.placeholder-title {
  font-size: 12px;
  font-weight: 600;
  color: #cbd5e1;
  white-space: nowrap;
}

.placeholder-desc {
  font-size: 11px;
  line-height: 1.6;
  color: var(--muted);
  word-break: break-all;
  max-height: 110px;
  overflow: hidden;
}

.demo-btn {
  margin-top: 4px;
}

.tap-ripple {
  position: absolute;
  width: 18px;
  height: 18px;
  margin-left: -9px;
  margin-top: -9px;
  border-radius: 50%;
  border: 2px solid rgba(56, 189, 248, 0.95);
  background: rgba(56, 189, 248, 0.3);
  pointer-events: none;
  animation: ripple-expand 0.6s ease-out forwards;
}

@keyframes ripple-expand {
  0% {
    transform: scale(0.5);
    opacity: 1;
  }
  100% {
    transform: scale(3.4);
    opacity: 0;
  }
}

.phone-home-bar {
  height: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.phone-home-bar span {
  width: 62px;
  height: 3px;
  border-radius: 3px;
  background: #2b3b55;
}

.nav-keys {
  display: flex;
  gap: 7px;
  margin-top: 10px;
  width: 100%;
}

.nav-btn {
  flex: 1;
  font-size: 12px;
  padding: 5px 6px;
}

.tap-tools {
  width: 100%;
  margin-top: 9px;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 6px;
}

.t0-check {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 11.5px;
  color: #cbd5e1;
  cursor: pointer;
  line-height: 1.4;
}

.t0-check input {
  accent-color: var(--accent);
  margin: 0;
}

.link-agree-btn {
  color: var(--accent);
  background: transparent;
  border-color: rgba(56, 189, 248, 0.25);
  font-size: 11px;
}

.timeline-panel {
  flex: 1 0 auto;
  min-height: 138px;
}

.tl-head {
  padding: 8px 12px;
  font-size: 12.5px;
}

.tl-meta {
  font-size: 10.5px;
  color: var(--muted);
  font-weight: 400;
  display: flex;
  gap: 6px;
}

.tl-body {
  padding: 12px;
  overflow-y: auto;
  flex: 1;
}

.tl-empty {
  font-size: 11.5px;
  text-align: center;
  padding: 12px 0;
}

.tl-track {
  position: relative;
  height: 12px;
  border-radius: 6px;
  background: #0b121d;
  border: 1px solid var(--border);
  overflow: visible;
}

.tl-seg-before {
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  background: linear-gradient(90deg, rgba(244, 63, 94, 0.32), rgba(244, 63, 94, 0.16));
  border-radius: 6px 0 0 6px;
  transition: width 0.4s ease;
}

.tl-seg-after {
  position: absolute;
  right: 0;
  top: 0;
  bottom: 0;
  background: linear-gradient(90deg, rgba(16, 185, 129, 0.2), rgba(16, 185, 129, 0.32));
  border-radius: 0 6px 6px 0;
  transition: left 0.4s ease;
}

.tl-tick {
  position: absolute;
  top: 2px;
  width: 3px;
  height: 6px;
  border-radius: 1px;
  opacity: 0.7;
  transform: translateX(-50%);
}

.tl-t0-line {
  position: absolute;
  top: -6px;
  bottom: -6px;
  width: 2px;
  background: var(--low);
  transform: translateX(-50%);
  box-shadow: 0 0 10px rgba(16, 185, 129, 0.75);
  z-index: 2;
}

.tl-t0-flag {
  position: absolute;
  top: -13px;
  left: 50%;
  transform: translateX(-50%);
  font-size: 9px;
  font-weight: 700;
  color: #052e22;
  background: #10b981;
  border-radius: 3px;
  padding: 0 3px;
  line-height: 13px;
}

.tl-scale {
  position: relative;
  height: 15px;
  font-size: 10px;
  color: #64748b;
  margin-top: 8px;
}

.tl-scale > span {
  position: absolute;
  top: 0;
  transform: translateX(-50%);
  white-space: nowrap;
}

.tl-scale .scale-start {
  left: 0;
  transform: none;
}

.tl-scale .scale-end {
  right: 0;
  left: auto;
  transform: none;
}

.before-label {
  color: #fb7185;
}

.after-label {
  color: #34d399;
}

.marker-list {
  margin-top: 11px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  border-top: 1px solid rgba(34, 48, 71, 0.6);
  padding-top: 8px;
}

.no-marker {
  font-size: 11px;
  text-align: center;
}

.marker-row {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 11px;
  min-width: 0;
}

.marker-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  flex-shrink: 0;
}

.marker-time {
  color: var(--muted);
  flex-shrink: 0;
}

.marker-label {
  color: #cbd5e1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
