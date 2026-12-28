<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { store, openCustomHookModal } from '../store'
import { MODULE_LABELS, LEVEL_LABELS } from '../constants'
import { formatDateTime, parseStackHook } from '../utils'

const emit = defineEmits([])
const expanded = ref(true)
const lightboxOpen = ref(false)

const ev = computed(() => {
  const id = store.selectedEventId
  if (id === null || id === undefined) return null
  return store.events.find((e) => e.id === id) || null
})

const stackLines = computed(() => {
  const s = ev.value?.stacks
  if (!s) return []
  return String(s)
    .split(/\r?\n/)
    .filter((l) => l.trim().length > 0)
    .map((line) => ({ line, hook: parseStackHook(line) }))
})

const screenshotUrl = computed(() =>
  ev.value?.screenshot ? `/api/evidence/${ev.value.screenshot}?v=${ev.value.id || ''}` : ''
)
const shotTimeText = computed(() => {
  const s = ev.value?.screenshot || ''
  const m = s.match(/ev_(\d+)\.png/)
  if (!m) return ''
  const ts = Number(m[1])
  const d = new Date(ts)
  const hms = d.toLocaleTimeString('zh-CN', { hour12: false })
  return `${hms}.${String(ts % 1000).padStart(3, '0')}`
})

function levelChipClass(level) {
  if (level === 'high') return 'chip-high'
  if (level === 'medium') return 'chip-medium'
  if (level === 'low') return 'chip-low'
  return 'chip-none'
}

function hookFromLine(h) {
  openCustomHookModal({
    class_name: h.class_name,
    method_name: h.method_name,
    args: [],
    action: `自定义-${h.method_name}`,
    messages: `从堆栈解析：${h.class_name}.${h.method_name}`,
    enabled: true,
  })
}

function onKeydown(e) {
  if (e.key === 'Escape') lightboxOpen.value = false
}

onMounted(() => window.addEventListener('keydown', onKeydown))
onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown))
</script>

<template>
  <div class="detail-panel" :class="{ collapsed: !expanded }">
    <div class="detail-head" @click="expanded = !expanded">
      <div class="detail-title">
        <span class="title-bar"></span>
        <span>事件详情</span>
        <span v-if="ev" class="mono detail-head-sub">{{ ev.action }}</span>
      </div>
      <div class="detail-head-right">
        <span class="muted toggle-text">{{ expanded ? '收起 ▾' : '展开 ▴' }}</span>
      </div>
    </div>

    <div v-if="expanded" class="detail-body">
      <div v-if="!ev" class="detail-empty">
        点击上方事件查看参数、调用栈与截图证据；悬停堆栈行可点「+ Hook」快速生成自定义规则。
      </div>

      <template v-else>
        <!-- 元信息行 -->
        <div class="meta-row">
          <span class="chip" :class="ev.is_third_party ? 'chip-sdk' : 'chip-app'">
            {{ ev.subject || 'APP本身' }}
          </span>
          <span class="chip chip-module">{{ MODULE_LABELS[ev.module] || ev.module }}</span>
          <span class="chip" :class="levelChipClass(ev.verdict_level)">
            {{ LEVEL_LABELS[ev.verdict_level] || '常规' }}
          </span>
          <span class="chip" :class="ev.agreed ? 'chip-low' : 'chip-medium'">
            {{ ev.agreed ? '同意后' : '同意前' }}
          </span>
          <span class="mono meta-time muted">{{ formatDateTime(ev.ts_ms) }}</span>
        </div>

        <div v-if="ev.rules && ev.rules.length" class="rules-line">
          <span
            v-for="(r, i) in ev.rules"
            :key="i"
            class="chip rule-tag"
            :class="levelChipClass(r.level)"
            :title="r.rule_id"
          >
            {{ r.rule_id }} · {{ r.name }}
          </span>
        </div>

        <!-- 参数 -->
        <div class="sec-label">行为主体与参数 <span class="muted mono">subject={{ ev.subject || 'APP本身' }} · is_third_party={{ !!ev.is_third_party }}</span></div>
        <pre class="code-block arg-block">{{ ev.arg || '无参数' }}</pre>

        <!-- 堆栈 -->
        <div class="sec-label">调用堆栈（{{ stackLines.length }} 行）</div>
        <div class="stack-box">
          <div v-if="!stackLines.length" class="stack-empty muted">无堆栈信息</div>
          <div v-for="(item, idx) in stackLines" :key="idx" class="stack-line">
            <span class="stack-text">{{ item.line }}</span>
            <button
              v-if="item.hook"
              class="hook-btn"
              :title="`以此方法创建自定义 Hook：${item.hook.class_name}.${item.hook.method_name}`"
              @click.stop="hookFromLine(item.hook)"
            >
              + Hook
            </button>
          </div>
        </div>

        <!-- 证据截图 -->
        <template v-if="ev.screenshot">
          <div class="sec-label">
            屏幕快照证据
            <span v-if="shotTimeText" class="muted mono">拍摄于 {{ shotTimeText }}</span>
            <span class="muted">（点击放大）</span>
          </div>
          <div class="evidence-wrap">
            <img
              :src="screenshotUrl"
              class="ev-thumb"
              alt="违规现场证据截图"
              loading="lazy"
              @click="lightboxOpen = true"
            />
          </div>
        </template>
      </template>
    </div>

    <!-- 全屏灯箱 -->
    <Teleport to="body">
      <Transition name="fade">
        <div v-if="lightboxOpen" class="lightbox" @click.self="lightboxOpen = false">
          <button class="btn lightbox-close" @click="lightboxOpen = false">✕ 关闭</button>
          <img :src="screenshotUrl" class="lightbox-img" alt="证据大图" />
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<style scoped>
.detail-panel {
  flex: 0 0 45%;
  max-height: 46%;
  min-height: 175px;
  border-top: 1px solid var(--border);
  background: #101722;
  display: flex;
  flex-direction: column;
  min-width: 0;
  overflow: hidden;
  transition: flex-basis 0.2s ease;
}

.detail-panel.collapsed {
  flex: 0 0 34px;
  min-height: 34px;
  max-height: 34px;
}

.detail-head {
  height: 34px;
  padding: 0 12px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  cursor: pointer;
  user-select: none;
  flex-shrink: 0;
  border-bottom: 1px solid rgba(34, 48, 71, 0.5);
  font-size: 12px;
  font-weight: 600;
}

.detail-title {
  display: flex;
  align-items: center;
  gap: 7px;
  min-width: 0;
  overflow: hidden;
}

.title-bar {
  width: 3px;
  height: 12px;
  background: var(--accent);
  border-radius: 2px;
}

.detail-head-sub {
  font-weight: 400;
  color: var(--muted);
  font-size: 11px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 260px;
}

.toggle-text {
  font-size: 11px;
  font-weight: 400;
}

.detail-body {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 9px 12px 12px;
  min-width: 0;
}

.detail-empty {
  font-size: 11.5px;
  color: var(--muted);
  line-height: 1.65;
  padding: 6px 2px;
}

.meta-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 5px;
}

.meta-time {
  font-size: 10.5px;
  margin-left: auto;
}

.rules-line {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-top: 6px;
}

.rule-tag {
  font-size: 10.5px;
}

.sec-label {
  font-size: 11px;
  color: #cbd5e1;
  font-weight: 600;
  margin: 9px 0 5px;
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 8px;
  flex-wrap: wrap;
}

.sec-label .mono {
  font-weight: 400;
  font-size: 10px;
}

.arg-block {
  max-height: 74px;
  overflow-y: auto;
  font-size: 11px;
  padding: 7px 9px;
}

.stack-box {
  max-height: 148px;
  overflow-y: auto;
  overflow-x: hidden;
  background: #0a101a;
  border: 1px solid rgba(34, 48, 71, 0.85);
  border-radius: 8px;
  padding: 5px 0;
  font-family: var(--mono);
  font-size: 11px;
  line-height: 1.55;
}

.stack-empty {
  padding: 6px 10px;
}

.stack-line {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 1px 8px 1px 10px;
  transition: background 0.12s ease;
}

.stack-line:hover {
  background: rgba(56, 189, 248, 0.07);
}

.stack-text {
  flex: 1;
  min-width: 0;
  white-space: pre-wrap;
  word-break: break-all;
  color: #b6c2d4;
}

.hook-btn {
  flex-shrink: 0;
  font-family: var(--sans);
  font-size: 10px;
  padding: 0 6px;
  line-height: 17px;
  border-radius: 4px;
  border: 1px solid rgba(56, 189, 248, 0.3);
  background: rgba(56, 189, 248, 0.1);
  color: var(--accent);
  cursor: pointer;
  opacity: 0.45;
  transition: opacity 0.15s ease, background 0.15s ease;
}

.stack-line:hover .hook-btn,
.hook-btn:focus {
  opacity: 1;
}

.hook-btn:hover {
  background: rgba(56, 189, 248, 0.25);
}

.evidence-wrap {
  display: flex;
  gap: 10px;
}

.ev-thumb {
  height: 96px;
  max-width: 100%;
  border-radius: 7px;
  border: 1px solid rgba(56, 189, 248, 0.25);
  cursor: zoom-in;
  background: #0b121d;
  object-fit: contain;
  transition: transform 0.18s ease, border-color 0.18s ease;
}

.ev-thumb:hover {
  transform: scale(1.03);
  border-color: var(--accent);
}

.lightbox {
  position: fixed;
  inset: 0;
  background: rgba(3, 6, 12, 0.9);
  backdrop-filter: blur(6px);
  z-index: 600;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 44px 24px 24px;
}

.lightbox-close {
  position: absolute;
  top: 16px;
  right: 20px;
  z-index: 2;
}

.lightbox-img {
  max-width: 96vw;
  max-height: 88vh;
  border-radius: 10px;
  border: 1px solid var(--border);
  box-shadow: 0 30px 80px rgba(0, 0, 0, 0.7);
  object-fit: contain;
}
</style>
