<script setup>
defineProps({
  title: { type: String, required: true },
  width: { type: String, default: '560px' },
})
const emit = defineEmits(['close'])
</script>

<template>
  <Teleport to="body">
    <Transition name="modal">
      <div class="modal-mask" @mousedown.self="emit('close')">
        <div class="modal-box" :style="{ width }">
          <div class="modal-head">
            <span>{{ title }}</span>
            <button class="btn btn-ghost btn-sm close-btn" title="关闭" @click="emit('close')">✕</button>
          </div>
          <div class="modal-body">
            <slot />
          </div>
          <div v-if="$slots.footer" class="modal-foot">
            <slot name="footer" />
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.close-btn {
  font-size: 13px;
  padding: 2px 7px;
}
</style>
