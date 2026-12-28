<script setup>
import { store } from '../store'

function colorOf(type) {
  if (type === 'success') return '#10b981'
  if (type === 'error') return '#f43f5e'
  return '#38bdf8'
}
</script>

<template>
  <Teleport to="body">
    <div class="toast-wrap">
      <TransitionGroup name="toast">
        <div
          v-for="t in store.toasts"
          :key="t.id"
          class="toast-item"
          :style="{ borderLeftColor: colorOf(t.type) }"
        >
          <span class="toast-dot" :style="{ background: colorOf(t.type) }"></span>
          <span class="toast-msg">{{ t.message }}</span>
        </div>
      </TransitionGroup>
    </div>
  </Teleport>
</template>

<style scoped>
.toast-wrap {
  position: fixed;
  top: 62px;
  right: 16px;
  z-index: 500;
  display: flex;
  flex-direction: column;
  gap: 8px;
  pointer-events: none;
  max-width: 380px;
}

.toast-item {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  background: rgba(19, 26, 38, 0.96);
  border: 1px solid #223047;
  border-left: 3px solid #38bdf8;
  border-radius: 8px;
  padding: 10px 14px;
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.45);
  font-size: 12.5px;
  line-height: 1.45;
  backdrop-filter: blur(8px);
}

.toast-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  margin-top: 6px;
  flex-shrink: 0;
}

.toast-msg {
  word-break: break-word;
}

.toast-enter-active,
.toast-leave-active {
  transition: all 0.25s ease;
}

.toast-enter-from {
  opacity: 0;
  transform: translateX(20px);
}

.toast-leave-to {
  opacity: 0;
  transform: translateX(12px);
}
</style>
