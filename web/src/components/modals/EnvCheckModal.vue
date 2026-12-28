<script setup>
import ModalShell from '../ModalShell.vue'

defineProps({
  report: { type: Object, default: null },
  loading: { type: Boolean, default: false },
  launching: { type: Boolean, default: false },
})
const emit = defineEmits(['close', 'recheck', 'launch'])

function iconOf(status) {
  if (status === 'pass') return '✓'
  if (status === 'warn') return '!'
  return '✕'
}
function labelOf(status) {
  if (status === 'pass') return '通过'
  if (status === 'warn') return '提醒'
  return '不通过'
}
</script>

<template>
  <ModalShell title="设备环境预检报告（拉起 server 前检查）" width="640px" @close="emit('close')">
    <div v-if="loading" class="env-loading muted">正在进行环境体检（ADB / Root / CPU 架构 / SELinux / frida-server）…</div>
    <template v-else-if="report">
      <div class="env-banner" :class="report.ready ? 'banner-ok' : 'banner-fail'">
        <div class="banner-title">
          {{ report.ready ? '✓ 环境预检通过，可以部署 / 拉起 frida-server' : '✕ 环境预检未通过，已拦截下载与拉起操作' }}
        </div>
        <div class="banner-sub">
          {{ report.ready ? '环境具备全局 frida-server 运行条件' : '请先根据下方红色项目的建议处理环境后重试' }}
        </div>
      </div>

      <div v-if="report.summary" class="summary-grid">
        <div class="sg-item"><span class="sg-k">CPU 架构</span><span class="mono">{{ report.summary.abi || '--' }}</span></div>
        <div class="sg-item"><span class="sg-k">系统版本</span><span class="mono">{{ report.summary.android || '--' }}</span></div>
        <div class="sg-item"><span class="sg-k">Root 状态</span><span :class="report.summary.root ? 'txt-green' : 'txt-red'">{{ report.summary.root ? '已获取 Root' : '未获取 Root' }}</span></div>
        <div class="sg-item"><span class="sg-k">SELinux</span><span class="mono">{{ report.summary.selinux || '--' }}</span></div>
        <div class="sg-item"><span class="sg-k">设备 server</span><span class="mono">{{ report.summary.server_installed ? (report.summary.server_version || '已安装') : '未安装' }}</span></div>
        <div class="sg-item"><span class="sg-k">本机 Frida</span><span class="mono">{{ report.summary.local_frida_version }}</span></div>
      </div>

      <div class="check-list">
        <div v-for="(c, i) in report.checks" :key="i" class="check-row" :class="'st-' + c.status">
          <div class="ck-icon">{{ iconOf(c.status) }}</div>
          <div class="ck-main">
            <div class="ck-head">
              <span class="ck-name">{{ c.name }}</span>
              <span class="ck-badge" :class="'badge-' + c.status">{{ labelOf(c.status) }}</span>
            </div>
            <div class="ck-detail">{{ c.detail }}</div>
            <div v-if="c.advice" class="ck-advice">处理建议：{{ c.advice }}</div>
          </div>
        </div>
      </div>
    </template>
    <div v-else class="muted env-loading">暂无体检数据</div>

    <template #footer>
      <button class="btn" :disabled="loading || launching" @click="emit('recheck')">重新体检</button>
      <button v-if="report && report.ready" class="btn btn-accent" :disabled="launching" @click="emit('launch')">
        {{ launching ? '正在部署/启动…' : '环境通过 · 继续拉起 server' }}
      </button>
      <button class="btn btn-ghost" @click="emit('close')">关闭</button>
    </template>
  </ModalShell>
</template>

<style scoped>
.env-loading {
  padding: 32px 12px;
  text-align: center;
  font-size: 13px;
}
.env-banner {
  border-radius: 8px;
  padding: 10px 14px;
  margin-bottom: 12px;
  border: 1px solid transparent;
}
.banner-ok {
  background: rgba(16, 185, 129, 0.12);
  border-color: rgba(16, 185, 129, 0.4);
  color: #34d399;
}
.banner-fail {
  background: rgba(244, 63, 94, 0.12);
  border-color: rgba(244, 63, 94, 0.4);
  color: #fb7185;
}
.banner-title {
  font-weight: 600;
  font-size: 13.5px;
}
.banner-sub {
  font-size: 12px;
  opacity: 0.85;
  margin-top: 2px;
}
.summary-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
  margin-bottom: 14px;
}
.sg-item {
  background: #0f1622;
  border: 1px solid rgba(34, 48, 71, 0.8);
  border-radius: 6px;
  padding: 6px 9px;
  font-size: 12px;
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}
.sg-k {
  color: #94a3b8;
  font-size: 11px;
}
.check-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: 46vh;
  overflow-y: auto;
  padding-right: 2px;
}
.check-row {
  display: flex;
  gap: 10px;
  padding: 9px 11px;
  border-radius: 8px;
  background: #131a26;
  border: 1px solid #223047;
  border-left-width: 3px;
}
.check-row.st-pass { border-left-color: #10b981; }
.check-row.st-warn { border-left-color: #f59e0b; }
.check-row.st-fail { border-left-color: #f43f5e; background: rgba(244, 63, 94, 0.05); }
.ck-icon {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 13px;
  flex-shrink: 0;
}
.st-pass .ck-icon { background: rgba(16, 185, 129, 0.15); color: #34d399; }
.st-warn .ck-icon { background: rgba(245, 158, 11, 0.15); color: #fbbf24; }
.st-fail .ck-icon { background: rgba(244, 63, 94, 0.15); color: #fb7185; }
.ck-main { flex: 1; min-width: 0; }
.ck-head { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.ck-name { font-weight: 500; font-size: 13px; color: #e2e8f0; }
.ck-badge { font-size: 11px; padding: 0 6px; border-radius: 4px; }
.badge-pass { color: #34d399; background: rgba(16, 185, 129, 0.12); }
.badge-warn { color: #fbbf24; background: rgba(245, 158, 11, 0.12); }
.badge-fail { color: #fb7185; background: rgba(244, 63, 94, 0.12); }
.ck-detail { font-size: 12px; color: #cbd5e1; margin-top: 3px; word-break: break-all; }
.ck-advice { font-size: 12px; color: #fca5a5; margin-top: 5px; line-height: 1.55; background: rgba(244, 63, 94, 0.07); padding: 6px 8px; border-radius: 5px; }
.st-warn .ck-advice { color: #fcd34d; background: rgba(245, 158, 11, 0.08); }
.txt-green { color: #34d399; }
.txt-red { color: #fb7185; }
</style>
