<script setup lang="ts">
import groups from '../data/screens.json'
import ScreenBrowser from './ScreenBrowser.vue'
import type { DeviceOption, ScreenGroup } from '../types'

const devices: DeviceOption[] = [
  { id: 'web', label: 'Web', kind: 'wide', ratio: 1440 / 900 },
  { id: 'mobile', label: 'Mobile', kind: 'phone', ratio: 390 / 844 },
]
</script>

<template>
  <ScreenBrowser
    title="Web screens"
    hint="This is the MedSyn web app. Select a screen or a state to view it on web or at phone width, in light or dark."
    :groups="groups as ScreenGroup[]"
    :devices="devices"
    base="/screens"
  />
</template>
