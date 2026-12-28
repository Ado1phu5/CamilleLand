<script setup>
import { onBeforeUnmount, onMounted } from 'vue'
import TopBar from './components/TopBar.vue'
import StatusBar from './components/StatusBar.vue'
import LeftPanel from './components/LeftPanel.vue'
import PhoneStage from './components/PhoneStage.vue'
import EventStream from './components/EventStream.vue'
import RulesConfigModal from './components/modals/RulesConfigModal.vue'
import CustomHookModal from './components/modals/CustomHookModal.vue'
import SdkRulesModal from './components/modals/SdkRulesModal.vue'
import ToastHost from './components/ToastHost.vue'
import {
  store,
  fetchHealth,
  fetchModules,
  fetchDevices,
  fetchCustomHooks,
  fetchSessions,
  selectSession,
} from './store'

let healthTimer = null

onMounted(async () => {
  fetchHealth()
  healthTimer = setInterval(fetchHealth, 5000)
  fetchModules()
  fetchDevices()
  fetchCustomHooks()
  await fetchSessions()
  // 若服务端存在正在运行的会话，进入页面时自动接管实时流
  const first = store.sessions[0]
  const firstStatus = first && (first.live_state?.status || first.status)
  if (first && (firstStatus === 'running' || firstStatus === 'starting')) {
    selectSession(first.session_id || first.id)
  }
})

onBeforeUnmount(() => {
  if (healthTimer) clearInterval(healthTimer)
})
</script>

<template>
  <div class="app-shell">
    <TopBar />
    <StatusBar />
    <main class="workbench-grid">
      <LeftPanel />
      <PhoneStage />
      <EventStream />
    </main>

    <RulesConfigModal v-if="store.ui.showRules" />
    <CustomHookModal v-if="store.ui.customHookModal" />
    <SdkRulesModal v-if="store.ui.showSdkRules" />
    <ToastHost />
  </div>
</template>

<style>
.workbench-grid {
  flex: 1;
  min-height: 0;
  display: grid;
  grid-template-columns: 270px 330px minmax(0, 1fr);
  gap: 10px;
  padding: 10px 12px 12px;
}

.app-shell {
  display: flex;
  flex-direction: column;
  height: 100vh;
  width: 100%;
  min-width: 0;
  overflow: hidden;
}

@media (max-width: 1280px) {
  .workbench-grid {
    grid-template-columns: 244px 304px minmax(0, 1fr);
  }
}

@media (max-width: 1024px) {
  body {
    overflow: auto;
  }
  .app-shell {
    height: auto;
    overflow: visible;
  }
  .workbench-grid {
    grid-template-columns: 250px minmax(0, 1fr);
    grid-auto-rows: minmax(620px, auto);
  }
  .workbench-grid > :last-child {
    grid-column: 1 / -1;
    height: 660px;
  }
}
</style>
