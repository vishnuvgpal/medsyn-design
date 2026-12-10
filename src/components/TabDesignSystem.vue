<script setup lang="ts">
// The design system is a self-contained document (scripts/build_docs.py), shown in a frame.
import designSystem from '../embedded/design-system.html?raw'
</script>

<template>
  <iframe class="doc" title="MedSyn design system" :srcdoc="designSystem" />
</template>

<style scoped>
.doc { display: block; width: 100%; height: calc(100vh - var(--header-h)); height: calc(100dvh - var(--header-h)); border: 0; background: #fff; }
@media (max-width: 760px) { .doc { height: calc(100dvh - 87px); } }
</style>
