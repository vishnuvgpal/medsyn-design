<script setup lang="ts">
import { ref } from 'vue'
import sampleSite from '../embedded/marketing.html?raw'
import plan from '../data/marketing-pages.json'

interface Page { page: string; when: string; purpose: string; contains: string[]; pending: string[] }
interface Group { name: string; intro: string; pages: Page[] }
const groups = plan.groups as Group[]
const landing = plan.landing as string[][]
const pageCount = groups.reduce((total, group) => total + group.pages.length, 0)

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

      <p class="lead2">
        A site for a clinical evidence product has to do more than describe the product. Doctors, hospitals and
        sponsors each look for different proof before they trust it. The plan below lists {{ pageCount }} page types
        in six groups, drawing on how comparable clinical AI products such as OpenEvidence and Heidi structure their
        sites. Timing is a recommendation.
      </p>

      <h2 class="h2">Landing page: section plan</h2>
      <p class="sub2">Not built. This is the recommended order of sections, top to bottom.</p>
      <ol class="landing">
        <li v-for="(section, index) in landing" :key="section[0]">
          <span class="num">{{ index + 1 }}</span>
          <div><h3>{{ section[0] }}</h3><p>{{ section[1] }}</p></div>
        </li>
      </ol>

      <template v-for="group in groups" :key="group.name">
        <h2 class="h2">{{ group.name }}</h2>
        <p class="sub2">{{ group.intro }}</p>
        <div class="cards">
          <article v-for="page in group.pages" :key="page.page" class="card">
            <header>
              <h3>{{ page.page }}</h3>
              <span class="when" :class="{ launch: page.when === 'Launch' }">{{ page.when }}</span>
            </header>
            <p class="purpose">{{ page.purpose }}</p>
            <div class="cols">
              <div>
                <h4>What it holds</h4>
                <ul><li v-for="item in page.contains" :key="item">{{ item }}</li></ul>
              </div>
              <div>
                <h4>Pending work</h4>
                <span v-for="item in page.pending" :key="item" class="chip">{{ item }}</span>
              </div>
            </div>
          </article>
        </div>
      </template>

      <h2 class="h2">Also needed across the site</h2>
      <ul class="notes"><li v-for="item in plan.alsoNeeded" :key="item">{{ item }}</li></ul>

      <h2 class="h2">Notes</h2>
      <ul class="notes">
        <li>These pages need content. They will be scoped and implemented separately.</li>
        <li>We recommend a WordPress or other CMS based blog. It needs a CMS integration.</li>
        <li>Forms need a form integration and an email integration.</li>
        <li>Compliance and legal pages need text approved by a regulatory or legal adviser. No certification or regulatory status should be shown until it is held.</li>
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
.lead2 { margin-top: 20px; max-width: 860px; font-size: 16px; line-height: 24px; color: var(--n-700); }
.sub2 { margin: -6px 0 14px; max-width: 860px; color: var(--n-600); }
.landing { margin: 0; padding: 0; list-style: none; background: #fff; border: 1px solid var(--n-200); border-radius: 12px; overflow: hidden; }
.landing li { display: flex; gap: 14px; padding: 14px 18px; border-top: 1px solid var(--n-100); }
.landing li:first-child { border-top: 0; }
.num { flex: none; width: 26px; height: 26px; border-radius: 999px; background: var(--blue-50); color: var(--blue-700); font-size: 12px; font-weight: 600; display: flex; align-items: center; justify-content: center; }
.landing h3 { font-size: 14px; line-height: 20px; font-weight: 600; }
.landing p { margin-top: 2px; color: var(--n-700); max-width: 860px; }
.cards { display: grid; gap: 12px; }
.card { background: #fff; border: 1px solid var(--n-200); border-radius: 12px; padding: 18px 20px; }
.card header { display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
.card h3 { font-size: 16px; line-height: 24px; font-weight: 600; }
.when { padding: 2px 8px; border-radius: 6px; font-size: 12px; line-height: 18px; font-weight: 500; background: var(--n-100); color: var(--n-700); white-space: nowrap; }
.when.launch { background: var(--teal-50); color: var(--teal-700); }
.purpose { margin-top: 6px; color: var(--n-700); max-width: 900px; }
.cols { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 14px; padding-top: 14px; border-top: 1px solid var(--n-100); }
.cols h4 { margin: 0 0 6px; font-size: 12px; line-height: 18px; font-weight: 600; color: var(--n-600); }
.cols ul { margin: 0; padding-left: 18px; color: var(--n-700); }
.cols li + li { margin-top: 2px; }
.chip { display: inline-block; margin: 0 6px 6px 0; padding: 2px 8px; border-radius: 6px; font-size: 12px; line-height: 18px; font-weight: 500; background: var(--n-100); color: var(--n-700); }
.notes { margin: 0; padding: 16px 20px 16px 36px; background: #fff; border: 1px solid var(--n-200); border-radius: 12px; color: var(--n-700); }
.notes li + li { margin-top: 6px; }
@media (max-width: 640px) { .stage { padding: 10px; width: calc(100vw - 32px); } .banner { padding: 18px; } .cols { grid-template-columns: 1fr; gap: 12px; } }
</style>
