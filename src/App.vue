<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import TabDesignSystem from './components/TabDesignSystem.vue'
import TabMarketing from './components/TabMarketing.vue'
import TabMobileScreens from './components/TabMobileScreens.vue'
import TabWebScreens from './components/TabWebScreens.vue'

const TABS = [
  { id: 'design-system', label: 'Design system' },
  { id: 'web-screens', label: 'Web screens' },
  { id: 'mobile-screens', label: 'Mobile screens' },
  { id: 'marketing', label: 'Marketing' },
] as const
type TabId = (typeof TABS)[number]['id']

function tabFromHash(): TabId {
  const id = window.location.hash.replace(/^#\/?/, '').split('/')[0]
  return TABS.some((tab) => tab.id === id) ? (id as TabId) : 'design-system'
}
const active = ref<TabId>(tabFromHash())
function onHash(): void { active.value = tabFromHash() }
function open(id: TabId): void { window.location.hash = `/${id}` }
onMounted(() => window.addEventListener('hashchange', onHash))
onBeforeUnmount(() => window.removeEventListener('hashchange', onHash))
</script>

<template>
  <div class="hub">
    <header class="hub-header">
      <div class="hub-brand">
        <img src="/favicon.svg" alt="" width="26" height="26" />
        <span class="hub-word">Med<b>Syn</b></span>
        <span class="hub-sub">Design Hub</span>
      </div>
      <nav class="hub-tabs" aria-label="Sections">
        <button v-for="tab in TABS" :key="tab.id" :aria-current="active === tab.id ? 'page' : undefined" @click="open(tab.id)">
          {{ tab.label }}
        </button>
      </nav>
    </header>
    <main class="hub-main">
      <TabDesignSystem v-if="active === 'design-system'" />
      <TabWebScreens v-else-if="active === 'web-screens'" />
      <TabMobileScreens v-else-if="active === 'mobile-screens'" />
      <TabMarketing v-else />
    </main>
  </div>
</template>

<style scoped>
.hub { display: flex; flex-direction: column; min-height: 100%; }
.hub-header { position: sticky; top: 0; z-index: 20; height: var(--header-h); display: flex; align-items: center; gap: 32px; padding: 0 24px; background: #fff; border-bottom: 1px solid var(--n-200); }
.hub-brand { display: flex; align-items: center; gap: 8px; flex: none; }
.hub-word { font-family: "Poppins", sans-serif; font-weight: 300; font-size: 20px; color: var(--blue-600); letter-spacing: -0.01em; }
.hub-word b { font-weight: 600; color: var(--teal-500); }
.hub-sub { margin-left: 4px; padding-left: 12px; border-left: 1px solid var(--n-200); color: var(--n-600); font-weight: 500; }
.hub-tabs { display: flex; gap: 4px; height: 100%; overflow-x: auto; scrollbar-width: none; }
.hub-tabs::-webkit-scrollbar { display: none; }
.hub-tabs button { border: 0; background: transparent; padding: 0 12px; height: 100%; font-weight: 500; color: var(--n-600); border-bottom: 2px solid transparent; white-space: nowrap; }
.hub-tabs button:hover { color: var(--n-900); }
.hub-tabs button[aria-current="page"] { color: var(--blue-600); border-bottom-color: var(--blue-600); }
.hub-main { flex: 1; min-height: 0; }
@media (max-width: 760px) {
  .hub-header { height: auto; flex-direction: column; align-items: stretch; gap: 0; padding: 10px 16px 0; }
  .hub-tabs { height: 40px; margin: 6px -4px 0; }
  .hub-tabs button { padding: 0 10px; }
}
</style>
