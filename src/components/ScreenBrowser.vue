<script setup lang="ts">
import { computed, ref } from 'vue'
import ScreenPanel from './ScreenPanel.vue'
import type { DeviceOption, FlatState, ScreenGroup } from '../types'

const props = defineProps<{
  title: string
  /** Sentence shown after the counts. */
  hint: string
  groups: ScreenGroup[]
  devices: DeviceOption[]
  /** Folder the images are served from, for example "/screens". */
  base: string
}>()
const NOT_BUILT = 'Designed, backend not built'
const PATIENTS_NOTE = 'The patient layer is not built in the backend. This design is based on what we know of the product today and will change as it is built.'
const MENU_NOTE = 'The menu on every signed-in screen shows the Patients section and a usage card. The Patients section is not built in the backend. The usage card may need a relook once it is matched with the backend.'
// Screens that carry a note of their own, outside the Patients group.
const REVIEW: Record<string, string> = { C9: 'Usage card to be reviewed against the backend' }
function screenTag(id: string, tag?: string): string | undefined {
  return tag ?? REVIEW[id]
}

// Every state in reading order, so the panel can step through all of them.
const flat = computed<FlatState[]>(() =>
  props.groups.flatMap((group) =>
    group.screens.flatMap((screen) =>
      screen.states.map((state) => ({
        ...state,
        screenId: screen.id,
        screenName: screen.name,
        group: group.name,
        tag: group.name === 'Patients' ? NOT_BUILT : screenTag(screen.id, screen.tag),
      })),
    ),
  ),
)
const screenCount = computed<number>(() => props.groups.reduce((total, group) => total + group.screens.length, 0))
const openIndex = ref<number | null>(null)

function openState(id: string): void {
  openIndex.value = flat.value.findIndex((state) => state.id === id)
}
function slug(name: string): string {
  return 'group-' + name.toLowerCase().replace(/[^a-z]+/g, '-')
}
function jump(name: string): void {
  document.getElementById(slug(name))?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}
</script>

<template>
  <div class="page">
    <h1 class="page-title">{{ title }}</h1>
    <p class="page-lead">{{ flat.length }} states across {{ screenCount }} screens. {{ hint }}</p>
    <p class="page-note">{{ MENU_NOTE }}</p>

    <nav class="jump" aria-label="Areas">
      <button v-for="group in groups" :key="group.name" @click="jump(group.name)">{{ group.name }}</button>
    </nav>

    <section v-for="group in groups" :id="slug(group.name)" :key="group.name" class="area">
      <header class="area-head">
        <h2>{{ group.name }}</h2>
        <span v-if="group.name === 'Patients'" class="tag">{{ NOT_BUILT }}</span>
      </header>
      <p v-if="group.name === 'Patients'" class="area-note">{{ PATIENTS_NOTE }}</p>
      <div class="area-card">
        <div v-for="screen in group.screens" :key="group.name + screen.id" class="row">
          <button class="row-name" @click="openState(screen.states[0].id)">
            <span class="row-id">{{ screen.id }}</span>
            <span>{{ screen.name }}</span>
            <span v-if="screenTag(screen.id, screen.tag) && group.name !== 'Patients'" class="tag">{{ screenTag(screen.id, screen.tag) }}</span>
          </button>
          <ul class="row-states">
            <li v-for="state in screen.states" :key="state.id">
              <button @click="openState(state.id)">{{ state.label }}</button>
            </li>
          </ul>
        </div>
      </div>
    </section>

    <ScreenPanel v-if="openIndex !== null" v-model:index="openIndex" :states="flat" :devices="devices" :base="base" @close="openIndex = null" />
  </div>
</template>

<style scoped>
.jump { position: sticky; top: var(--header-h); z-index: 5; display: flex; gap: 8px; margin: 20px -24px 0; padding: 10px 24px; overflow-x: auto; background: var(--n-50); scrollbar-width: none; }
.jump::-webkit-scrollbar { display: none; }
.jump button { border: 1px solid var(--n-200); background: #fff; border-radius: 999px; padding: 6px 14px; font-weight: 500; color: var(--n-700); white-space: nowrap; }
.jump button:hover { border-color: var(--n-300); color: var(--n-900); }
.area { margin-top: 28px; scroll-margin-top: calc(var(--header-h) + 56px); }
.area-head { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; margin-bottom: 10px; }
.area-head h2 { font-size: 18px; line-height: 28px; font-weight: 600; }
.page-note { max-width: 720px; margin-top: 10px; padding: 10px 14px; border: 1px solid var(--n-200); border-left: 3px solid var(--teal-700); border-radius: 8px; background: #fff; color: var(--n-700); }
.area-note { max-width: 720px; margin: -2px 0 12px; color: var(--n-600, var(--n-700)); }
.area-card { background: #fff; border: 1px solid var(--n-200); border-radius: 12px; overflow: hidden; }
.row { display: grid; grid-template-columns: 260px 1fr; gap: 16px; padding: 14px 16px; border-top: 1px solid var(--n-100); }
.row:first-child { border-top: 0; }
.row-name { display: flex; align-items: baseline; flex-wrap: wrap; gap: 6px 10px; border: 0; background: transparent; padding: 4px 0; text-align: left; font-weight: 600; color: var(--n-900); }
.row-name:hover { color: var(--blue-600); }
.row-id { flex: none; min-width: 34px; font-size: 12px; line-height: 18px; font-weight: 600; color: var(--teal-700); font-variant-numeric: tabular-nums; }
.row-states { display: flex; flex-wrap: wrap; gap: 6px; margin: 0; padding: 0; list-style: none; }
.row-states button { border: 1px solid var(--n-200); background: var(--n-25); border-radius: 6px; padding: 4px 10px; color: var(--n-700); text-align: left; }
.row-states button:hover { border-color: var(--blue-600); color: var(--blue-600); background: var(--blue-50); }
@media (max-width: 760px) {
  .jump { top: 86px; margin: 16px -16px 0; padding: 10px 16px; }
  .area { scroll-margin-top: 150px; }
  .row { grid-template-columns: 1fr; gap: 8px; }
}
</style>
