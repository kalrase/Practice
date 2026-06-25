<template>
  <div class="countdown-timer" :class="{ 'is-warning': isWarning, 'is-expired': isExpired }">
    <van-icon name="clock-o" />
    <span class="time-text">{{ displayTime }}</span>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'

const props = defineProps({
  duration: {
    type: Number,
    required: true
  },
  autoStart: {
    type: Boolean,
    default: true
  },
  warningTime: {
    type: Number,
    default: 60
  }
})

const emit = defineEmits(['timeUp', 'tick'])

const remaining = ref(props.duration)
const isRunning = ref(false)
let timer = null

const isWarning = computed(() => remaining.value <= props.warningTime && remaining.value > 0)
const isExpired = computed(() => remaining.value <= 0)

const displayTime = computed(() => {
  const total = Math.max(0, remaining.value)
  const hours = Math.floor(total / 3600)
  const minutes = Math.floor((total % 3600) / 60)
  const seconds = total % 60

  if (hours > 0) {
    return `${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
  }
  return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
})

function start() {
  if (isRunning.value) return
  isRunning.value = true
  timer = setInterval(() => {
    if (remaining.value > 0) {
      remaining.value--
      emit('tick', remaining.value)
    } else {
      stop()
      emit('timeUp')
    }
  }, 1000)
}

function stop() {
  isRunning.value = false
  if (timer) {
    clearInterval(timer)
    timer = null
  }
}

function reset() {
  stop()
  remaining.value = props.duration
}

function restart() {
  reset()
  start()
}

watch(() => props.duration, (newVal) => {
  remaining.value = newVal
})

onMounted(() => {
  if (props.autoStart) {
    start()
  }
})

onUnmounted(() => {
  stop()
})

defineExpose({ start, stop, reset, restart })
</script>

<style lang="scss" scoped>
.countdown-timer {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 12px;
  border-radius: 16px;
  background-color: rgba(0, 0, 0, 0.6);
  color: #fff;
  font-size: 14px;
  font-weight: 500;

  &.is-warning {
    background-color: rgba(255, 151, 106, 0.9);
    animation: pulse 1s infinite;
  }

  &.is-expired {
    background-color: rgba(238, 10, 36, 0.9);
  }
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.7; }
}
</style>
