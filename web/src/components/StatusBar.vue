<script setup>
import { computed } from 'vue'
import { store, markAgreed, isLiveStatus } from '../store'
import { STATUS_LABELS } from '../constants'
import { formatHMS, shortSid } from '../utils'

const state = computed(() => store.sessionState)
const stats = computed(() => state.value?.stats || { total: 0, risk: 0, high: 0, medium: 0, sdk_count: 0 })
const agreed = computed(() => !!state.value?.agreed)

const statusChipClass = computed(() => {
  const s = state.value?.status
  if (s === 'running') return 'chip-low'
  if (s === 'starting') return 'chip-info'
  if (s === 'error') return 'chip-high'
  return 'chip-none'
})
</script>

<template>
  <section class="status-row">
    <!-- 隐私政策 T0 控制卡 -->
    <div class="t0-card" :class="{ agreed }">
      <div class="t0-main">
        <div class="t0-state">
          <span v-if="agreed" class="dot dot-green"></span>
          <span v-else class="dot dot-amber dot-breathe"></span>
          <span class="t0-label" :class="agreed ? 'agreed-text' : 'before-text'">
            {{ agreed ? '同意隐私政策后' : '同意隐私政策前' }}
          </span>
          <span class="chip mono" :class="agreed ? 'chip-low' : 'chip-medium'">
            {{ agreed ? `T0 ${formatHMS(state?.t0_ts_ms)}` : 'T0 未触发' }}
          </span>
        </div>
        <div class="session-meta">
          <template v-if="state">
            <span class="chip" :class="statusChipClass">{{ STATUS_LABELS[state.status] || state.status }}</span>
            <span class="chip chip-none">{{ state.mode === 'demo' ? '演示模式' : '真实设备' }}</span>
            <span class="mono pkg-name" :title="state.package">{{ state.package }}</span>
            <span class="mono sid muted" title="会话 ID">#{{ shortSid(state.session_id || store.currentSid) }}</span>
          </template>
          <span v-else class="muted">未选择会话 · 可启动新检测或从右上角历史会话回放</span>
        </div>
        <div v-if="state?.error" class="session-error" :title="state.error">错误：{{ state.error }}</div>
      </div>

      <div class="t0-actions">
        <button
          class="btn btn-agree"
          :disabled="!store.currentSid || agreed || state?.status !== 'running'"
          :title="state?.status !== 'running' ? '仅运行中的会话可记录 T0（当前为历史或未运行会话）' : '记录用户同意隐私政策的时间点 T0'"
          @click="markAgreed(true, 'manual')"
        >
          ✓ 标记已同意 · 记 T0
        </button>
        <button
          class="btn btn-reset"
          :disabled="!store.currentSid || !agreed || state?.status !== 'running'"
          title="仅运行中的会话可重置同意状态"
          @click="markAgreed(false, 'manual')"
        >
          重置为同意前
        </button>
      </div>
    </div>

    <!-- 4 个指标卡 -->
    <div class="stat-card total">
      <div class="stat-label">事件总数</div>
      <div class="stat-value mono">{{ stats.total || 0 }}</div>
      <div class="stat-foot">
        <span class="ws-indicator">
          <span class="dot" :class="store.wsConnected ? 'dot-green' : 'dot-amber'"></span>
          {{ store.wsConnected ? '实时推送已连接' : 'WS 未连接/重连中' }}
        </span>
      </div>
    </div>

    <div class="stat-card risk">
      <div class="stat-label">违规事件</div>
      <div class="stat-value mono">{{ stats.risk || 0 }}</div>
      <div class="stat-foot">含中危 {{ stats.medium || 0 }} 条</div>
    </div>

    <div class="stat-card high">
      <div class="stat-label">高危事件</div>
      <div class="stat-value mono">{{ stats.high || 0 }}</div>
      <div class="stat-foot">命中高危规则 (R1 等)</div>
    </div>

    <div class="stat-card sdk">
      <div class="stat-label">第三方 SDK 涉及数</div>
      <div class="stat-value mono">{{ stats.sdk_count || 0 }}</div>
      <div class="stat-foot">去重第三方主体统计</div>
    </div>
  </section>
</template>

<style scoped>
.status-row {
  display: grid;
  grid-template-columns: minmax(0, 2.3fr) repeat(4, minmax(0, 1fr));
  gap: 10px;
  padding: 10px 12px 0;
  flex-shrink: 0;
}

.stat-card {
  min-width: 0;
  overflow: hidden;
}

.t0-card {
  background: linear-gradient(135deg, rgba(245, 158, 11, 0.07), var(--panel) 55%);
  border: 1px solid rgba(245, 158, 11, 0.32);
  border-radius: var(--radius);
  padding: 10px 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  transition: all 0.3s ease;
  min-width: 0;
}

.t0-card.agreed {
  background: linear-gradient(135deg, rgba(16, 185, 129, 0.08), var(--panel) 55%);
  border-color: rgba(16, 185, 129, 0.35);
}

.t0-main {
  min-width: 0;
  flex: 1;
}

.t0-state {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.t0-label {
  font-size: 14px;
  font-weight: 700;
}

.before-text {
  color: #fbbf24;
}

.agreed-text {
  color: #34d399;
}

.session-meta {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 7px;
  flex-wrap: wrap;
  font-size: 11.5px;
}

.pkg-name {
  color: var(--text);
  max-width: 190px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.sid {
  font-size: 11px;
}

.session-error {
  margin-top: 5px;
  color: #fb7185;
  font-size: 11px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 100%;
  display: block;
}

.t0-actions {
  display: flex;
  flex-direction: column;
  gap: 6px;
  flex-shrink: 0;
}

.btn-agree {
  color: #34d399;
  border-color: rgba(16, 185, 129, 0.4);
  background: rgba(16, 185, 129, 0.12);
  font-weight: 600;
}

.btn-agree:hover:not(:disabled) {
  background: rgba(16, 185, 129, 0.22);
  border-color: #10b981;
  color: #6ee7b7;
}

.btn-reset {
  font-size: 11.5px;
  color: var(--muted);
}

.stat-card {
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 10px 13px 9px;
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  transition: border-color 0.2s ease, transform 0.2s ease;
}

.stat-card::after {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 3px;
  background: var(--card-color, var(--accent));
  opacity: 0.85;
}

.stat-card:hover {
  border-color: rgba(56, 189, 248, 0.3);
  transform: translateY(-1px);
}

.stat-card.total {
  --card-color: #38bdf8;
}

.stat-card.risk {
  --card-color: #f59e0b;
}

.stat-card.high {
  --card-color: #f43f5e;
}

.stat-card.sdk {
  --card-color: #a78bfa;
}

.stat-label {
  color: var(--muted);
  font-size: 11.5px;
}

.stat-value {
  font-size: 25px;
  font-weight: 700;
  line-height: 1.2;
  margin: 4px 0 3px;
  color: var(--card-color);
  font-variant-numeric: tabular-nums;
}

.stat-foot {
  font-size: 10.5px;
  color: #64748b;
  display: flex;
  align-items: center;
  white-space: nowrap;
  overflow: hidden;
}

.ws-indicator {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}

.ws-indicator .dot {
  width: 6px;
  height: 6px;
}

@media (max-width: 1320px) {
  .status-row {
    grid-template-columns: repeat(4, 1fr);
  }
  .t0-card {
    grid-column: 1 / -1;
  }
}
</style>
