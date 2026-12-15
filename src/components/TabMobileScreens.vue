<script setup lang="ts">
import groups from '../data/mobile-screens.json'
import ScreenBrowser from './ScreenBrowser.vue'
import type { DeviceOption, ScreenGroup } from '../types'

const devices: DeviceOption[] = [
  { id: 'android', label: 'Android', kind: 'phone', ratio: 412 / 915 },
  { id: 'ios', label: 'iOS', kind: 'phone', ratio: 393 / 852 },
]
</script>

<template>
  <ScreenBrowser
    title="Mobile screens"
    hint="This is the MedSyn mobile app. Select a screen or a state to view it on Android or iOS, in light or dark."
    :groups="groups as ScreenGroup[]"
    :devices="devices"
    base="/mobile"
  />
</template>
