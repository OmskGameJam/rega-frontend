<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'
import {
  Button,
  CursorContext,
  EmojiPickerWindow,
  loadSchemeIndex,
  Typography,
  Window,
  cursorDirective as vCursor,
  customEmojiDirective as vEmoji,
} from 'win-55-ui-vue'
import type { CursorsManifest } from 'win-55-ui-vue'
import { useResponsiveBreakpoint } from './composable/useResponsiveBreakpoint'
import Snowfall from './components/Snowfall.vue'
import Mode7 from './components/Mode7.vue'
import LogoBoxOLD from './components/LogoBoxOLD.vue'
import ScreensaverHelpDialog from './components/ScreensaverHelpDialog.vue'
import { pickCursorScheme } from './helpers/cursorScheme'

const { breakpoint } = useResponsiveBreakpoint(16, [640, 1000, 1200])
const mobile = matchMedia('(max-width: 720px), (pointer: coarse) and (max-width: 1024px)')
const staticBackground = ref(mobile.matches)
function updateBackground() {
  staticBackground.value = mobile.matches
}
mobile.addEventListener('change', updateBackground)
onUnmounted(() => mobile.removeEventListener('change', updateBackground))

// Change this value to choose which screensaver is built into the banner.
const screensaver = ref<'pipes' | 'life' | 'pipes3d' | 'none'>('pipes3d')
const paused = ref(false)
function restart() {
  if (screensaver.value === 'pipes3d') paused.value = false
  logoBox.value?.refresh()
}
const logoBox = ref<InstanceType<typeof LogoBoxOLD> | null>(null)
const helpDialog = ref<InstanceType<typeof ScreensaverHelpDialog> | null>(null)
const cursorScheme = ref<string>()

onMounted(async () => {
  const schemes = await loadSchemeIndex()
  let manifest: CursorsManifest = {}
  try {
    const response = await fetch('/win-55-ui/cursors/manifest.json')
    if (response.ok) manifest = await response.json()
  } catch {
    // Keep uniform selection available if animation metadata cannot be fetched.
  }
  cursorScheme.value = pickCursorScheme(schemes, manifest)
})
</script>

<template>
  <CursorContext root :scheme="cursorScheme">
    <Mode7 v-if="!staticBackground" />
    <div v-else class="winter-background" aria-hidden="true" />
    <Snowfall v-if="$route.path === '/'" />
    <div v-emoji>
      <Window v-if="$route.path !== '/registration'" icon="/icons/pipes.png" faux title="Welcome!" style="margin: 32px">
        <template v-if="screensaver === 'life' || screensaver === 'pipes3d'" #titlebar-buttons>
          <Button
            v-cursor="'link'"
            extra-class="titlebar-button"
            base-type="panel-d-2"
            :aria-pressed="paused"
            :aria-label="paused ? 'Продолжить симуляцию' : 'Приостановить симуляцию'"
            :title="paused ? 'Продолжить симуляцию' : 'Приостановить симуляцию'"
            @click="paused = !paused"
          >
            <img draggable="false" :src="paused ? '/x-buttons/play.png' : '/x-buttons/pause.png'" alt="" />
          </Button>
          <Button
            v-cursor="'link'"
            extra-class="titlebar-button"
            base-type="panel-d-2"
            aria-label="Начать заново"
            title="Начать заново"
            @click="restart()"
          >
            <img draggable="false" src="/x-buttons/refresh.png" alt="" />
          </Button>
          <Button
            v-if="screensaver === 'life'"
            v-cursor="'link'"
            extra-class="titlebar-button"
            base-type="panel-d-2"
            aria-label="Очистить"
            title="Очистить"
            @click="logoBox?.clear()"
          >
            <img draggable="false" :src="'/win-55-ui/window/x.png'" alt="" />
          </Button>
          <Button
            v-cursor="'help'"
            extra-class="titlebar-button"
            base-type="panel-d-2"
            aria-label="Справка"
            title="Справка"
            @click="helpDialog?.open()"
          >
            <img draggable="false" src="/x-buttons/help.png" alt="" />
          </Button>
        </template>
        <LogoBoxOLD ref="logoBox" :breakpoint="breakpoint" :screensaver="screensaver" :paused="paused" />
      </Window>
    </div>
    <Typography>
      <router-view />
    </Typography>
    <EmojiPickerWindow />
    <ScreensaverHelpDialog
      v-if="$route.path !== '/registration' && (screensaver === 'life' || screensaver === 'pipes3d')"
      ref="helpDialog"
      :screensaver="screensaver"
    />
  </CursorContext>
</template>

<style scoped>
.winter-background {
  position: fixed;
  inset: 0;
  background: url('/winter-extended.png') center / cover;
  image-rendering: pixelated;
}
</style>
