import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { viteSingleFile } from 'vite-plugin-singlefile'

// The app is compiled into one HTML file so the whole page can be encrypted
// (scripts/encrypt.mjs). Screenshots and fonts stay as separate static files.
export default defineConfig({
  plugins: [vue(), viteSingleFile()],
  build: { assetsInlineLimit: 0, chunkSizeWarningLimit: 4000 },
})
