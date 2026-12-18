<script setup lang="ts">
import { computed, nextTick, ref } from 'vue'
import { Button, Typography, Window, cursorDirective as vCursor } from 'win-55-ui-vue'

const props = defineProps<{ screensaver: 'life' | 'pipes3d' }>()
const pipes = computed(() => props.screensaver === 'pipes3d')
const icon = computed(() => pipes.value ? '/winter-pipes.png' : '/logo-sand.png')

const helpWindow = ref<InstanceType<typeof Window> | null>(null)
const isOpen = ref(false)
const windowX = ref(0)
const windowY = ref(12)
const windowWidth = ref(460)

async function open() {
  if (isOpen.value) return

  windowWidth.value = Math.max(1, Math.min(512, window.innerWidth - 24))
  windowX.value = Math.max(0, (window.innerWidth - windowWidth.value) / 2)
  windowY.value = 12
  isOpen.value = true
  await nextTick()
  const height = helpWindow.value?.$el.getBoundingClientRect().height ?? 0
  windowY.value = Math.max(12, (window.innerHeight - height) / 2)
}

function close() {
  isOpen.value = false
}

defineExpose({ open })
</script>

<template>
  <Window
    v-if="isOpen"
    ref="helpWindow"
    v-model:x="windowX"
    v-model:y="windowY"
    :width="windowWidth"
    :title="pipes ? 'About 3D Pipes' : 'About OgdAgar'"
    :icon="icon"
    :extra-styles="{ position: 'fixed', height: 'auto', zIndex: 2147483647 }"
  >
    <template #titlebar-buttons>
      <Button
        v-cursor="'link'"
        extra-class="titlebar-button"
        base-type="panel-d-2"
        aria-label="Close"
        title="Close"
        @click="close"
      >
        <img draggable="false" :src="'/win-55-ui/window/x.png'" alt="" />
      </Button>
    </template>
    <Typography>
      <div class="help-content">
        <div class="help-about">
          <img class="help-icon" draggable="false" :src="icon" alt="" />
          <div>
            <h1>
              {{ pipes ? '3D Pipes v1.0' : 'OgdAgar Halloween Edition v1.1' }}
            </h1>
            <p>© {{ pipes ? 2027 : 2026 }} Omsky Gamedev</p>
          </div>
        </div>
        <hr />
        <template v-if="pipes">
          <p>
            <Typography shorthand="Bold12">
              Click and drag
            </Typography> with the mouse to rotate the view, even while paused.
          </p>
          <p>
            Use <Typography shorthand="Bold12">
              Pause
            </Typography> to freeze the pipes and Play to watch them grow again.
          </p>
          <p>
            Click <Typography shorthand="Bold12">
              Restart
            </Typography> to clear the screen and grow a new set of pipes.
          </p>
        </template>
        <template v-else>
          <p>Left click and drag to draw sand.</p>
          <p>Right click and drag to draw life.</p>
          <p>Drawing replaces the other material. Start on the same material to erase it.</p>
          <p>Use the play/pause button to stop or resume the simulation.</p>
        </template>
        <div class="help-actions">
          <Button
            v-cursor="'link'"
            :extra-styles="{ minWidth: '100px', textAlign: 'center' }"
            @click="close"
          >
            OK
          </Button>
        </div>
      </div>
    </Typography>
  </Window>
</template>

<style scoped>
.help-content {
  padding: 16px;
  max-height: calc(100dvh - 112px);
  overflow: auto;
}

.help-about {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 16px;
}

.help-icon {
  image-rendering: pixelated;
  width: 60px;
  height: 60px;
  flex-shrink: 0;
}

.help-content h1 {
  margin: 0 0 8px;
  font-family: Standard-Bold-12;
  font-size: 24px;
}

.help-content p {
  margin: 0 0 8px;
}

.help-content hr {
  margin: 16px 0;
  border: 0;
  border-top: 2px solid #888;
  border-bottom: 2px solid white;
}

.help-actions {
  display: flex;
  justify-content: center;
  margin-top: 16px;
}
</style>
