<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { store, startDemoSession, exportReport } from '../store'
import { MODULE_LABELS, RULE_SHORT_NAMES } from '../constants'
import { formatHMSms } from '../utils'
import EventDetail from './EventDetail.vue'

const keyword = ref('')
const levelFilter = ref('all') // all | risk | high | medium
const moduleFilter = ref('')
const listRef = ref(null)
const exportMenuOpen = ref(false)
const exportRef = ref(null)

const filteredEvents = computed(() => {
  const kw = keyword.value.trim().toLowerCase()
  return store.events.filter((ev) => {
    if (levelFilter.value === 'risk' && (!ev.verdict_level || ev.verdict_level === 'none')) return false
    if (levelFilter.value === 'high' && ev.verdict_level !== 'high') return false
    if (levelFilter.value === 'medium' && ev.verdict_level !== 'medium') return false
    if (moduleFilter.value && ev.module !== moduleFilter.value) return false
    if (kw) {
      const hay = `${ev.action || ''} ${ev.messages || ''} ${ev.arg || ''} ${ev.subject || ''} ${ev.stacks || ''}`.toLowerCase()
      if (!hay.includes(kw)) return false
    }
    return true
  })
})

const chips = [
  { key: 'all', label: '全部' },
  { key: 'risk', label: '仅违规' },
  { key: 'high', label: '高危' },
  { key: 'medium', label: '中危' },
]

function ruleChipClass(level) {
  if (level === 'high') return 'chip-high'
  if (level === 'medium') return 'chip-medium'
  if (level === 'low') return 'chip-low'
  return 'chip-none'
}

function ruleShort(r) {
  return RULE_SHORT_NAMES[r.rule_id] || r.name || r.rule_id
}

function selectEvent(ev) {
  store.selectedEventId = ev.id
}

function scrollToBottom() {
  nextTick(() => {
    if (listRef.value && store.autoScroll) {
      listRef.value.scrollTop = listRef.value.scrollHeight
    }
  })
}

watch(
  () => store.events.length,
  () => scrollToBottom()
)
watch([keyword, levelFilter, moduleFilter], () => scrollToBottom())
watch(
  () => store.currentSid,
  () => {
    keyword.value = ''
    levelFilter.value = 'all'
    moduleFilter.value = ''
  }
)

function onDocClick(e) {
  if (exportMenuOpen.value && exportRef.value && !exportRef.value.contains(e.target)) {
    exportMenuOpen.value = false
  }
}
onMounted(() => document.addEventListener('mousedown', onDocClick))
onBeforeUnmount(() => document.removeEventListener('mousedown', onDocClick))
</script>

<template>
  <section class="panel stream-panel">
    <!-- 筛选工具条 -->
    <div class="filter-bar">
      <div class="filter-line1">
        <input
          v-model="keyword"
          class="input kw-input"
          placeholder="搜索 action / 描述 / 参数 / 主体 / 堆栈…"
        />
        <label class="auto-scroll" title="新事件自动滚动到底部">
          <span class="switch">
            <input type="checkbox" v-model="store.autoScroll" />
            <span class="slider"></span>
          </span>
          <span>自动滚动</span>
        </label>
      </div>

      <div class="filter-line2">
        <div class="level-chips">
          <button
            v-for="c in chips"
            :key="c.key"
            class="f-chip"
            :class="{ active: levelFilter === c.key, ['f-' + c.key]: true }"
            @click="levelFilter = c.key"
          >
            {{ c.label }}
          </button>
        </div>

        <select v-model="moduleFilter" class="select mod-select">
          <option value="">全部模块</option>
          <option v-for="m in store.modules" :key="m.name" :value="m.name">{{ m.label }}</option>
        </select>

        <span class="ev-count mono" title="当前筛选显示条数 / 会话已加载总条数">
          {{ filteredEvents.length }}/{{ store.events.length }}
        </span>

        <div class="export-wrap" ref="exportRef">
          <button class="btn btn-sm export-btn" :disabled="!store.currentSid" title="导出当前会话报告" @click="exportMenuOpen = !exportMenuOpen">
            导出 ▾
          </button>
          <Transition name="pop">
            <div v-if="exportMenuOpen" class="export-menu">
              <div class="export-item" @click="exportMenuOpen = false; exportReport('excel')">导出 Excel 报告</div>
              <div class="export-item" @click="exportMenuOpen = false; exportReport('word')">导出 Word 报告</div>
            </div>
          </Transition>
        </div>
      </div>
    </div>

    <!-- 事件列表 -->
    <div ref="listRef" class="ev-list-scroll">
      <!-- 未选择会话的欢迎面板 -->
      <div v-if="!store.currentSid" class="welcome-box">
        <div class="welcome-badge mono">CAMILLE ISLAND</div>
        <h2 class="welcome-title">Android 隐私合规检测工作台</h2>
        <p class="welcome-sub">
          围绕隐私政策同意时点（T0）动态取证，实时识别违规收集、第三方 SDK 私自采集与高频读取。
        </p>
        <ul class="welcome-features">
          <li><span class="f-dot cyan"></span>12 大 Hook 模块热开关 + 自定义 Java 方法动态插桩</li>
          <li><span class="f-dot purple"></span>第三方 SDK 堆栈归因 + R1~R5 规则自动判定</li>
          <li><span class="f-dot green"></span>屏幕快照证据留存 + 一键导出 Excel / Word 报告</li>
        </ul>
        <button class="btn btn-start demo-main-btn" :disabled="store.starting" @click="startDemoSession">
          {{ store.starting ? '正在启动…' : '▶ 一键启动演示会话（无需真机）' }}
        </button>
        <div class="welcome-tip muted">或在顶栏输入真实 App 包名 / PID，点击「启动检测」</div>
      </div>

      <!-- 已选会话但暂无事件 -->
      <div v-else-if="!filteredEvents.length" class="no-ev-box muted">
        <template v-if="store.sessionLoading">正在加载会话事件…</template>
        <template v-else-if="store.events.length">没有符合筛选条件的事件</template>
        <template v-else>等待事件推送…（切换模块热开关或在手机上操作以触发行为）</template>
      </div>

      <!-- 事件流 -->
      <TransitionGroup v-else name="ev" tag="div" class="ev-list">
        <div
          v-for="ev in filteredEvents"
          :key="ev.id"
          class="ev-card"
          :class="[
            'lv-' + (ev.verdict_level || 'none'),
            { selected: store.selectedEventId === ev.id },
          ]"
          @click="selectEvent(ev)"
        >
          <div class="ev-row1">
            <span class="mono ev-time">{{ formatHMSms(ev.ts_ms) }}</span>
            <span class="chip chip-module">{{ MODULE_LABELS[ev.module] || ev.module }}</span>
            <div class="ev-title" :title="`${ev.action} - ${ev.messages || ''}`">
              <span class="ev-action">{{ ev.action }}</span>
              <span v-if="ev.messages" class="ev-msg"> · {{ ev.messages }}</span>
            </div>
            <span v-if="ev.count > 1" class="chip count-chip mono" :title="`合并次数：${ev.count}`">×{{ ev.count }}</span>
            <span v-if="ev.screenshot" class="shot-badge" title="含屏幕快照证据">图</span>
          </div>

          <div class="ev-row2">
            <span class="chip subj-chip" :class="ev.is_third_party ? 'chip-sdk' : 'chip-app'">
              {{ ev.subject || 'APP本身' }}
            </span>
            <div class="rule-chips">
              <span
                v-for="(r, i) in ev.rules || []"
                :key="i"
                class="chip rule-chip"
                :class="ruleChipClass(r.level)"
                :title="`${r.rule_id} ${r.name}`"
              >
                {{ ruleShort(r) }}
              </span>
            </div>
            <span v-if="ev.agreed === false" class="pre-t0-tag" title="隐私政策同意前触发">T0前</span>
          </div>
        </div>
      </TransitionGroup>
    </div>

    <!-- 详情面板 -->
    <EventDetail />
  </section>
</template>

<style scoped>
.stream-panel {
  height: 100%;
  min-height: 0;
  min-width: 0;
  overflow: hidden;
  position: relative;
}

.filter-bar {
  padding: 9px 10px 8px;
  border-bottom: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  gap: 8px;
  flex-shrink: 0;
  background: var(--panel);
  z-index: 5;
}

.filter-line1 {
  display: flex;
  align-items: center;
  gap: 8px;
}

.kw-input {
  flex: 1;
  min-width: 0;
  padding: 5px 10px;
  font-size: 12px;
}

.auto-scroll {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 11.5px;
  color: var(--muted);
  cursor: pointer;
  white-space: nowrap;
}

.filter-line2 {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}

.level-chips {
  display: flex;
  gap: 4px;
}

.f-chip {
  background: #0d1420;
  color: var(--muted);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 3px 9px;
  font-size: 11.5px;
  cursor: pointer;
  transition: all 0.15s ease;
}

.f-chip:hover {
  border-color: rgba(56, 189, 248, 0.4);
  color: var(--text);
}

.f-chip.active {
  color: var(--accent);
  border-color: rgba(56, 189, 248, 0.55);
  background: rgba(56, 189, 248, 0.13);
}

.f-high.active {
  color: #fb7185;
  border-color: rgba(244, 63, 94, 0.6);
  background: rgba(244, 63, 94, 0.13);
}

.f-medium.active,
.f-risk.active {
  color: #fbbf24;
  border-color: rgba(245, 158, 11, 0.6);
  background: rgba(245, 158, 11, 0.13);
}

.mod-select {
  padding: 3px 6px;
  font-size: 11.5px;
  max-width: 122px;
}

.ev-count {
  margin-left: auto;
  font-size: 11px;
  color: var(--muted);
  font-variant-numeric: tabular-nums;
}

.export-wrap {
  position: relative;
}

.export-btn {
  padding: 3px 7px;
  font-size: 11px;
}

.export-menu {
  position: absolute;
  right: 0;
  top: calc(100% + 4px);
  width: 142px;
  background: #172030;
  border: 1px solid #2b3b55;
  border-radius: 8px;
  overflow: hidden;
  z-index: 50;
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.5);
}

.export-item {
  padding: 8px 11px;
  font-size: 12px;
  cursor: pointer;
  color: #cbd5e1;
}

.export-item:hover {
  background: rgba(56, 189, 248, 0.12);
  color: var(--accent);
}

.ev-list-scroll {
  flex: 1 1 auto;
  min-height: 70px;
  overflow-y: auto;
  overflow-x: hidden;
  position: relative;
  background: #0e1520;
}

.ev-list {
  display: flex;
  flex-direction: column;
  gap: 5px;
  padding: 7px 8px 10px;
}

.ev-card {
  background: var(--panel);
  border: 1px solid rgba(34, 48, 71, 0.85);
  border-left: 3px solid #2b3b52;
  border-radius: 7px;
  padding: 6px 9px 5px;
  cursor: pointer;
  transition: background 0.15s ease, border-color 0.15s ease, transform 0.15s ease;
  min-width: 0;
  overflow: hidden;
}

.ev-card:hover {
  background: #182231;
  border-color: rgba(56, 189, 248, 0.3);
  border-left-color: #38bdf8;
}

.ev-card.selected {
  background: rgba(56, 189, 248, 0.1);
  border-color: rgba(56, 189, 248, 0.6);
  box-shadow: 0 0 0 1px rgba(56, 189, 248, 0.2);
}

.ev-card.lv-high {
  border-left-color: #f43f5e;
}

.ev-card.lv-medium {
  border-left-color: #f59e0b;
}

.ev-card.lv-low {
  border-left-color: #38bdf8;
}

.ev-card.lv-none {
  border-left-color: #2e3e56;
}

.ev-row1 {
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 0;
}

.ev-time {
  font-size: 10.5px;
  color: #8fa1b9;
  flex-shrink: 0;
  font-variant-numeric: tabular-nums;
}

.ev-title {
  flex: 1;
  min-width: 0;
  font-size: 12px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.ev-action {
  font-weight: 600;
  color: var(--text);
}

.ev-msg {
  color: var(--muted);
  font-weight: 400;
}

.count-chip {
  color: #e2e8f0;
  background: rgba(56, 189, 248, 0.16);
  border-color: rgba(56, 189, 248, 0.35);
  font-weight: 700;
  padding: 0 5px;
}

.shot-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 18px;
  height: 18px;
  border-radius: 4px;
  font-size: 10px;
  color: var(--accent);
  background: rgba(56, 189, 248, 0.13);
  border: 1px solid rgba(56, 189, 248, 0.3);
  flex-shrink: 0;
}

.ev-row2 {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 5px;
  min-width: 0;
  overflow: hidden;
}

.subj-chip {
  flex-shrink: 0;
  max-width: 45%;
  overflow: hidden;
  text-overflow: ellipsis;
}

.rule-chips {
  display: flex;
  gap: 4px;
  flex-wrap: nowrap;
  overflow: hidden;
  flex: 1;
  min-width: 0;
}

.rule-chip {
  font-size: 10px;
  padding: 0 5px;
  flex-shrink: 0;
}

.pre-t0-tag {
  font-size: 10px;
  color: #fbbf24;
  opacity: 0.85;
  flex-shrink: 0;
}

/* 欢迎空状态 */
.welcome-box {
  max-width: 520px;
  margin: 0 auto;
  padding: 32px 24px 22px;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}

.welcome-badge {
  font-size: 10.5px;
  letter-spacing: 2.5px;
  color: var(--accent);
  padding: 4px 12px;
  border: 1px solid rgba(56, 189, 248, 0.35);
  border-radius: 999px;
  background: rgba(56, 189, 248, 0.08);
}

.welcome-title {
  margin: 14px 0 8px;
  font-size: 20px;
  font-weight: 700;
  background: linear-gradient(90deg, #e2e8f0, #7dd3fc);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.welcome-sub {
  color: var(--muted);
  font-size: 12.5px;
  line-height: 1.7;
  margin: 0 0 16px;
}

.welcome-features {
  list-style: none;
  padding: 0;
  margin: 0 0 22px;
  text-align: left;
  display: flex;
  flex-direction: column;
  gap: 9px;
  font-size: 12px;
  color: #cbd5e1;
}

.welcome-features li {
  display: flex;
  align-items: center;
  gap: 8px;
}

.f-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  display: inline-block;
}

.f-dot.cyan {
  background: var(--accent);
}

.f-dot.purple {
  background: var(--sdk);
}

.f-dot.green {
  background: var(--low);
}

.demo-main-btn {
  padding: 11px 26px;
  font-size: 14px;
  border-radius: 10px;
}

.welcome-tip {
  margin-top: 13px;
  font-size: 11.5px;
}

.no-ev-box {
  padding: 40px 16px;
  text-align: center;
  font-size: 12px;
}
</style>
