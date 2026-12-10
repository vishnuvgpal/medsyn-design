<script setup lang="ts">
import { ref } from 'vue'
import sampleSite from '../embedded/marketing.html?raw'
import pages from '../data/marketing-pages.json'

const view = ref<'sample' | 'pages'>('sample')
const width = ref<'web' | 'mobile'>('web')
</script>

<template>
  <div class="page">
    <h1 class="page-title">Marketing</h1>
    <div class="seg sub" role="group" aria-label="Marketing section">
      <button :aria-pressed="view === 'sample'" @click="view = 'sample'">Sample website</button>
      <button :aria-pressed="view === 'pages'" @click="view = 'pages'">Recommended pages</button>
    </div>

    <section v-if="view === 'sample'">
      <div class="sample-head">
        <p class="page-lead">
          A sample website made with the MedSyn design system. It shows one specialty page. Text in square brackets is
          placeholder copy. Marketing is light mode only.
        </p>
        <div class="seg" role="group" aria-label="Width">
          <button :aria-pressed="width === 'web'" @click="width = 'web'">Web</button>
          <button :aria-pressed="width === 'mobile'" @click="width = 'mobile'">Mobile</button>
        </div>
      </div>
      <div class="stage">
        <div class="device" :class="width">
          <iframe title="Sample website" :srcdoc="sampleSite" />
        </div>
      </div>
    </section>

    <section v-else>
      <div class="banner" role="note">
        <h2>Not scoped</h2>
        <p>
          Marketing content has not been provided or written, and marketing pages are not part of the design scope.
          The pages below need content. They will be scoped and implemented separately.
        </p>
      </div>

      <h2 class="h2">Recommended pages</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr><th>Page</th><th>Purpose</th><th>Pending work</th></tr>
          </thead>
          <tbody>
            <tr v-for="page in pages" :key="page.page">
              <td class="name">{{ page.page }}</td>
              <td>{{ page.purpose }}</td>
              <td>
                <span v-for="item in page.pending" :key="item" class="chip">{{ item }}</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <h2 class="h2">Notes</h2>
      <ul class="notes">
        <li>These pages need content. They will be scoped and implemented separately.</li>
        <li>We recommend a WordPress or other CMS based blog. It needs a CMS integration.</li>
        <li>Forms need a form integration and an email integration.</li>
      </ul>
    </section>
  </div>
</template>

<style scoped>
.sub { margin-top: 16px; }
.sample-head { display: flex; align-items: flex-end; justify-content: space-between; gap: 16px; flex-wrap: wrap; margin-top: 20px; }
.sample-head .page-lead { margin-top: 0; font-size: 14px; line-height: 20px; }
.stage { width: min(1320px, calc(100vw - 48px)); margin-left: 50%; transform: translateX(-50%); margin-top: 16px; padding: 20px; background: var(--n-100); border: 1px solid var(--n-200); border-radius: 12px; display: flex; justify-content: center; }
.device { width: 100%; background: #fff; border: 1px solid var(--n-300); border-radius: 12px; overflow: hidden; box-shadow: var(--shadow-xl); }
.device.mobile { width: 390px; max-width: 100%; border: 7px solid var(--n-900); border-radius: 28px; }
.device iframe { display: block; width: 100%; height: min(760px, calc(100dvh - 300px)); min-height: 480px; border: 0; }
.banner { margin-top: 20px; padding: 24px 28px; background: var(--amber-50); border: 1px solid var(--amber-200); border-left: 6px solid var(--amber-700); border-radius: 12px; }
.banner h2 { font-size: 24px; line-height: 32px; font-weight: 600; color: var(--amber-700); }
.banner p { margin-top: 6px; font-size: 16px; line-height: 24px; color: var(--n-900); max-width: 820px; }
.h2 { margin: 32px 0 12px; font-size: 18px; line-height: 28px; font-weight: 600; }
.table-wrap { background: #fff; border: 1px solid var(--n-200); border-radius: 12px; overflow-x: auto; }
table { width: 100%; border-collapse: collapse; min-width: 640px; }
th { text-align: left; font-size: 12px; line-height: 18px; font-weight: 600; color: var(--n-600); background: var(--n-50); padding: 10px 16px; border-bottom: 1px solid var(--n-200); }
td { padding: 12px 16px; border-top: 1px solid var(--n-100); vertical-align: top; color: var(--n-700); }
tbody tr:first-child td { border-top: 0; }
td.name { font-weight: 600; color: var(--n-900); white-space: nowrap; }
.chip { display: inline-block; margin: 0 6px 6px 0; padding: 2px 8px; border-radius: 6px; font-size: 12px; line-height: 18px; font-weight: 500; background: var(--n-100); color: var(--n-700); }
.notes { margin: 0; padding: 16px 20px 16px 36px; background: #fff; border: 1px solid var(--n-200); border-radius: 12px; color: var(--n-700); }
.notes li + li { margin-top: 6px; }
@media (max-width: 640px) { .stage { padding: 10px; width: calc(100vw - 32px); } .banner { padding: 18px; } td.name { white-space: normal; } }
</style>
