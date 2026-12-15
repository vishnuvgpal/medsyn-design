<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import type { DeviceOption, FlatState, Theme } from '../types'

const props = defineProps<{ states: FlatState[]; index: number; devices: DeviceOption[]; base: string }>()
const emit = defineEmits<{ (event: 'update:index', value: number): void; (event: 'close'): void }>()

const device = ref<string>(props.devices[0].id)
const theme = ref<Theme>('light')
const loaded = ref<boolean>(false)
const failed = ref<boolean>(false)
const panel = ref<HTMLElement | null>(null)

const state = computed<FlatState>(() => props.states[props.index])
// A state that exists at one size only is shown at that size, whatever the switch says.
const shown = computed<DeviceOption>(() => {
  const id = state.value.views.includes(device.value) ? device.value : state.value.views[0]
  return props.devices.find((option) => option.id === id) ?? props.devices[0]
})
// The image address is only built for the state on screen, so nothing loads until it is opened.
const src = computed<string>(() => `${props.base}/${shown.value.id}-${theme.value}/${state.value.id}.webp`)

watch(src, () => { loaded.value = false; failed.value = false })

function step(delta: number): void {
  const next = props.index + delta
  if (next >= 0 && next < props.states.length) emit('update:index', next)
}
function onKey(event: KeyboardEvent): void {
  if (event.key === 'Escape') emit('close')
  else if (event.key === 'ArrowRight') step(1)
  else if (event.key === 'ArrowLeft') step(-1)
}
onMounted(() => {
  window.addEventListener('keydown', onKey)
  document.body.style.overflow = 'hidden'
  panel.value?.focus()
})
onBeforeUnmount(() => {
  window.removeEventListener('keydown', onKey)
  document.body.style.overflow = ''
})
</script>

<template>
  <div class="scrim" @click.self="emit('close')">
    <aside ref="panel" class="panel" role="dialog" aria-modal="true" :aria-label="`${state.screenId} ${state.screenName}`" tabindex="-1">
      <header class="panel-head">
        <div class="panel-title">
          <p class="panel-screen"><span class="panel-id">{{ state.screenId }}</span>{{ state.screenName }}</p>
          <h2>{{ state.label }}</h2>
        </div>
        <button class="icon-btn" aria-label="Close" @click="emit('close')">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18" /></svg>
        </button>
      </header>

      <div class="panel-bar">
        <div class="seg" role="group" aria-label="Size">
          <button v-for="option in devices" :key="option.id" :aria-pressed="shown.id === option.id" :disabled="!state.views.includes(option.id)" @click="device = option.id">
            {{ option.label }}
          </button>
        </div>
        <div class="seg" role="group" aria-label="Appearance">
          <button :aria-pressed="theme === 'light'" @click="theme = 'light'">Light</button>
          <button :aria-pressed="theme === 'dark'" @click="theme = 'dark'">Dark</button>
        </div>
        <span v-if="state.tag" class="tag">{{ state.tag }}</span>
        <div class="panel-step">
          <button class="icon-btn" aria-label="Previous state" :disabled="index === 0" @click="step(-1)">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 6l-6 6 6 6" /></svg>
          </button>
          <span>{{ index + 1 }} of {{ states.length }}</span>
          <button class="icon-btn" aria-label="Next state" :disabled="index === states.length - 1" @click="step(1)">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 6l6 6-6 6" /></svg>
          </button>
        </div>
      </div>

      <div class="panel-body" :class="theme">
        <div class="frame" :class="shown.kind" :style="{ aspectRatio: String(shown.ratio) }">
          <div v-if="!loaded && !failed" class="skeleton" />
          <p v-if="failed" class="missing">This view could not be loaded.</p>
          <img v-show="loaded" :key="src" :src="src" :alt="`${state.screenId} ${state.screenName}: ${state.label}, ${shown.label}, ${theme}`" @load="loaded = true" @error="failed = true" />
        </div>
      </div>
    </aside>
  </div>
</template>

<style scoped>
.scrim { position: fixed; inset: 0; z-index: 50; background: rgba(11, 22, 34, 0.45); display: flex; justify-content: flex-end; animation: fade 0.15s ease-out; }
.panel { width: min(1180px, 94vw); height: 100%; background: #fff; display: flex; flex-direction: column; box-shadow: var(--shadow-xl); animation: slide 0.2s ease-out; outline: none; }
@keyframes fade { from { opacity: 0; } }
@keyframes slide { from { transform: translateX(32px); opacity: 0.6; } }
@media (prefers-reduced-motion: reduce) { .scrim, .panel { animation: none; } }
.panel-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 16px; padding: 16px 20px 12px; }
.panel-screen { color: var(--n-600); font-weight: 500; }
.panel-id { margin-right: 8px; font-weight: 600; color: var(--teal-700); }
.panel-title h2 { margin-top: 2px; font-size: 20px; line-height: 30px; font-weight: 600; }
.panel-bar { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; padding: 0 20px 12px; border-bottom: 1px solid var(--n-200); }
.panel-step { margin-left: auto; display: flex; align-items: center; gap: 6px; color: var(--n-600); font-variant-numeric: tabular-nums; }
.icon-btn { flex: none; display: inline-flex; align-items: center; justify-content: center; width: 34px; height: 34px; border: 1px solid var(--n-200); background: #fff; border-radius: 8px; color: var(--n-700); }
.icon-btn:hover:not(:disabled) { background: var(--n-50); color: var(--n-900); }
.icon-btn:disabled { opacity: 0.4; cursor: not-allowed; }
.panel-body { flex: 1; min-height: 0; overflow: auto; padding: 20px; background: var(--n-100); display: flex; justify-content: center; align-items: flex-start; }
.panel-body.dark { background: var(--n-950); }
.frame { position: relative; width: 100%; border-radius: 10px; overflow: hidden; background: #fff; border: 1px solid var(--n-200); box-shadow: var(--shadow-sm); }
.panel-body.dark .frame { border-color: #232E3B; background: var(--n-950); }
.frame.phone { width: 390px; max-width: 100%; border-radius: 24px; }
.frame img { display: block; width: 100%; height: 100%; }
.skeleton { position: absolute; inset: 0; background: linear-gradient(100deg, transparent 30%, rgba(152, 164, 179, 0.18) 50%, transparent 70%) var(--n-100); background-size: 200% 100%; animation: shimmer 1.2s linear infinite; }
.panel-body.dark .skeleton { background-color: #141D28; }
@keyframes shimmer { to { background-position: -200% 0; } }
.missing { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; color: var(--n-500); }
@media (max-width: 640px) {
  .panel { width: 100vw; }
  .panel-body { padding: 12px; }
  .panel-step { margin-left: 0; width: 100%; justify-content: space-between; }
}
</style>
