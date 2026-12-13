<script setup lang="ts">
import { Box, cursorDirective as vCursor } from 'win-55-ui-vue'
import Pipes from './Pipes.vue'
import GameOfLife from './GameOfLife.vue'
import { defineAsyncComponent, ref } from 'vue'

const Pipes3D = defineAsyncComponent(() => import('./Pipes3D.vue'))
const pipesRef = ref<InstanceType<typeof Pipes3D> | null>(null)
const logoRef = ref<HTMLImageElement | null>(null)
const gameRef = ref<InstanceType<typeof GameOfLife> | null>(null)

defineExpose({
  clear: () => gameRef.value?.clear(),
  refresh: () => {
    pipesRef.value?.restart()
    gameRef.value?.refresh()
  },
})

defineProps<{
  breakpoint: number
  screensaver: 'pipes' | 'life' | 'pipes3d' | 'none'
  paused: boolean
}>()
</script>

<template>
  <Box type="indent-dark" extra-class="logo-container" :extra-styles="{width: breakpoint}">
    <router-link to="/" :class="{ passthrough: screensaver === 'pipes3d' }">
      <img ref="logoRef" v-cursor="'link'" class="logo" src="/jar.png" alt="Игровое Варенье" />
    </router-link>
    <Pipes v-if="screensaver === 'pipes'" />
    <Pipes3D v-else-if="screensaver === 'pipes3d'" ref="pipesRef" :paused="paused" />
    <GameOfLife v-else-if="screensaver === 'life'" ref="gameRef" :paused="paused" :logo-image="logoRef" />
    <div v-if="screensaver === 'life'" class="life-intro" aria-hidden="true" />
  </Box>
</template>

<style scoped lang="css">
  .logo-container {
    position: relative;
    min-height: 512px;
    background-color: black;
  }

  .passthrough { pointer-events: none; }

  .logo {
    max-width: 90%;
    image-rendering: pixelated;
    filter: drop-shadow(0 3px 4px #000);
    position: absolute;
    z-index: 1;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%)
  }

  .life-intro {
    position: absolute;
    inset: 0;
    z-index: 1;
    background: black;
    pointer-events: none;
    animation: life-fade-in 2s linear forwards;
  }

  @keyframes life-fade-in {
    from {
      opacity: 1;
    }
    to {
      opacity: 0;
      visibility: hidden;
    }
  }
</style>
