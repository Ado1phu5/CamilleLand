<script setup>
import { ref } from 'vue'
import DeviceToolboxModal from './modals/DeviceToolboxModal.vue'
import {
  store,
  isSessionLive,
  setModuleEnabled,
  fetchCustomHooks,
  openCustomHookModal,
  toggleCustomHook,
  deleteCustomHook,
  pushCustomHookToSession,
} from '../store'
import { abbrClass } from '../utils'

async function setAllModules(val) {
  for (const m of store.modules) {
    if (store.moduleEnabled[m.name] !== val) {
      await setModuleEnabled(m.name, val)
    }
  }
}

function editHook(h) {
  openCustomHookModal({ ...h })
}

const showToolbox = ref(false)
const toolboxTab = ref('gadget')
function openToolbox(tab) {
  toolboxTab.value = tab
  showToolbox.value = true
}
</script>

<template>
  <aside class="left-col">
    <!-- Hook 模块热开关 -->
    <div class="panel modules-panel">
      <div class="panel-header">
        <span class="panel-title">Hook 模块</span>
        <div class="module-head-right">
          <span class="mode-hint" :class="{ live: isSessionLive() }">
            {{ isSessionLive() ? '运行中热切换' : '启动预选' }}
          </span>
          <button class="btn btn-ghost btn-sm mini-link" @click="setAllModules(true)">全选</button>
        </div>
      </div>
      <div class="module-list">
        <div v-for="m in store.modules" :key="m.name" class="module-item">
          <div class="module-text">
            <div class="module-label">{{ m.label }}</div>
            <div class="module-en mono">{{ m.name }}</div>
          </div>
          <label class="switch">
            <input
              type="checkbox"
              :checked="store.moduleEnabled[m.name] !== false"
              @change="setModuleEnabled(m.name, $event.target.checked)"
            />
            <span class="slider"></span>
          </label>
        </div>
      </div>
    </div>

    <!-- 规则与自定义 Hook -->
    <div class="panel tools-panel">
      <div class="quick-actions">
        <button class="btn btn-accent" @click="store.ui.showRules = true">
          ⚙ 合规规则配置
        </button>
        <button class="btn" @click="store.ui.showSdkRules = true">
          ◈ 第三方 SDK 库
        </button>
        <button class="btn gadget-btn" @click="openToolbox('gadget')">
          🧬 Gadget 注入（免 Root）
        </button>
        <div class="mini-2col">
          <button class="btn btn-sm" @click="openToolbox('perms')">🔑 权限预授权</button>
          <button class="btn btn-sm" @click="openToolbox('wireless')">📶 无线/Shizuku</button>
        </div>
      </div>

      <div class="hook-section-head">
        <span class="hook-title">自定义 Hook <span class="mono muted count">{{ store.customHooks.length }}</span></span>
        <div class="hook-head-btns">
          <button class="btn btn-ghost btn-sm" title="刷新规则" @click="fetchCustomHooks">↻</button>
          <button class="btn btn-accent btn-sm" @click="openCustomHookModal()">+ 新建规则</button>
        </div>
      </div>

      <div class="hook-list">
        <div v-if="store.customHooksLoading && !store.customHooks.length" class="empty-hint">加载中…</div>
        <div v-else-if="!store.customHooks.length" class="empty-hint">
          暂无自定义 Hook 规则<br />
          <span class="sub-hint">可在右侧调用栈行尾点「+ Hook」快速生成</span>
        </div>
        <div v-for="h in store.customHooks" :key="h.id" class="hook-card">
          <div class="hook-top">
            <label class="switch small-switch" title="启用/停用">
              <input
                type="checkbox"
                :checked="h.enabled !== false"
                @change="toggleCustomHook(h, $event.target.checked)"
              />
              <span class="slider"></span>
            </label>
            <div class="hook-name mono" :title="`${h.class_name}.${h.method_name}`" @click="editHook(h)">
              <span class="cls">{{ abbrClass(h.class_name) }}</span><span class="dot-sep">.</span><span class="mth">{{ h.method_name }}</span>
            </div>
            <button class="btn btn-ghost btn-sm edit-btn" title="编辑" @click="editHook(h)">✎</button>
            <button class="btn btn-danger-ghost btn-sm edit-btn" title="删除" @click="deleteCustomHook(h)">✕</button>
          </div>
          <div class="hook-bottom">
            <span class="hook-action" :title="h.messages">{{ h.action || h.method_name }}</span>
            <button
              v-if="isSessionLive()"
              class="btn btn-accent btn-sm push-btn"
              title="实时下发到当前运行会话"
              @click="pushCustomHookToSession(h)"
            >
              下发
            </button>
          </div>
        </div>
      </div>
    </div>

    <DeviceToolboxModal v-if="showToolbox" :initial-tab="toolboxTab" @close="showToolbox = false" />
  </aside>
</template>

<style scoped>
.left-col {
  display: flex;
  flex-direction: column;
  gap: 10px;
  min-height: 0;
  min-width: 0;
  height: 100%;
}

.modules-panel {
  flex: 1.15 1 60%;
}

.tools-panel {
  flex: 1 1 40%;
  padding: 10px;
  gap: 10px;
}

.module-head-right {
  display: flex;
  align-items: center;
  gap: 4px;
}

.mode-hint {
  font-size: 10.5px;
  font-weight: 400;
  color: var(--muted);
}

.mode-hint.live {
  color: #34d399;
}

.mini-link {
  padding: 2px 5px;
  font-size: 11px;
}

.module-list {
  flex: 1;
  overflow-y: auto;
  padding: 5px 8px 7px;
}

.module-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  padding: 5px 6px;
  border-radius: 7px;
  transition: background 0.15s ease;
}

.module-item:hover {
  background: var(--panel-2);
}

.module-text {
  display: flex;
  align-items: baseline;
  gap: 6px;
  min-width: 0;
  flex: 1;
}

.module-label {
  font-size: 12px;
  color: var(--text);
  white-space: nowrap;
  flex-shrink: 0;
}

.module-en {
  font-size: 10px;
  color: #64748b;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.quick-actions {
  display: flex;
  flex-direction: column;
  gap: 6px;
  flex-shrink: 0;
}

.quick-actions .btn {
  width: 100%;
}

.gadget-btn {
  border-color: rgba(167, 139, 250, 0.5);
  color: #c4b5fd;
  background: rgba(167, 139, 250, 0.08);
}
.gadget-btn:hover {
  background: rgba(167, 139, 250, 0.16);
  border-color: rgba(167, 139, 250, 0.8);
}
.mini-2col {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px;
}

.hook-section-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 9px;
  border-top: 1px solid rgba(34, 48, 71, 0.75);
  flex-shrink: 0;
}

.hook-title {
  font-size: 12.5px;
  font-weight: 600;
}

.count {
  font-size: 11px;
  font-weight: 400;
  margin-left: 3px;
}

.hook-head-btns {
  display: flex;
  align-items: center;
  gap: 3px;
}

.hook-list {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-height: 40px;
}

.empty-hint {
  text-align: center;
  color: var(--muted);
  font-size: 11.5px;
  padding: 14px 6px;
  line-height: 1.7;
}

.sub-hint {
  font-size: 10.5px;
  color: #64748b;
}

.hook-card {
  background: var(--panel-2);
  border: 1px solid rgba(34, 48, 71, 0.85);
  border-radius: 8px;
  padding: 6px 8px;
  transition: border-color 0.15s ease;
}

.hook-card:hover {
  border-color: rgba(56, 189, 248, 0.3);
}

.hook-top {
  display: flex;
  align-items: center;
  gap: 6px;
}

.small-switch {
  width: 26px;
  height: 15px;
}

.small-switch .slider::before {
  width: 9px;
  height: 9px;
  left: 3px;
  top: 3px;
}

.small-switch input:checked + .slider::before {
  transform: translateX(11px);
}

.hook-name {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 11px;
  cursor: pointer;
}

.hook-name .cls {
  color: #cbd5e1;
}

.hook-name .mth {
  color: var(--accent);
}

.dot-sep {
  color: #64748b;
}

.edit-btn {
  padding: 1px 4px;
  font-size: 11px;
}

.hook-bottom {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  margin-top: 5px;
  padding-left: 32px;
}

.hook-action {
  font-size: 11px;
  color: var(--muted);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.push-btn {
  flex-shrink: 0;
}
</style>
