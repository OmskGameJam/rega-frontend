<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'

const canvas = ref<HTMLCanvasElement>()
let cleanup: (() => void) | undefined

onMounted(() => {
  const el = canvas.value!
  const ctx = el.getContext('2d')
  if (!ctx) return
  const reduced = matchMedia('(prefers-reduced-motion: reduce)')

  const sprites = Array.from({ length: 16 }, (_, i) => {
    const img = new Image()
    img.src = '/flakes/flake' + (i + 1) + '.png'
    return img
  })
  const flakes = Array.from({ length: 90 }, (_, i) => {
    const depth = Math.random()
    return {
      size: 18 + depth * 26,
      alpha: 0.55 + depth * 0.45,
      response: 1 / (0.18 + depth * 0.4),
      img: sprites[i % sprites.length],
      x: Math.random(), y: Math.random(), depth,
      spin: Math.random() - 0.5, phase: Math.random() * Math.PI * 2,
      frequency: 1.2 + Math.random() * 1.6,
      drift: 0, angle: Math.random() * Math.PI * 2,
    }
  })

  let width = 0
  let height = 0
  let scale = 1
  let count = 0
  const resize = () => {
    width = window.innerWidth
    height = window.innerHeight
    // Keep motion in CSS pixels and cap the backing store at roughly 2 MP.
    scale = Math.min(1, Math.sqrt(1920 * 1080 / (width * height)))
    el.width = Math.round(width * scale)
    el.height = Math.round(height * scale)
    ctx.imageSmoothingEnabled = false
    count = Math.min(flakes.length, Math.ceil(width * height / 12500))
  }
  let frame = 0
  let time = 0
  let last = performance.now()
  const draw = (now: number) => {
    frame = requestAnimationFrame(draw)
    if (now - last < 30) return
    const dt = Math.min(0.1, (now - last) / 1000)
    last = now
    const gentle = reduced.matches
    time += dt * (gentle ? 0.7 : 1)
    const wind = 26 * Math.sin(time * 0.68) + 15 * Math.sin(time * 1.31 + 1)
    ctx.clearRect(0, 0, el.width, el.height)
    for (let i = 0; i < count; i++) {
      const f = flakes[i]
      if (!f.img.naturalWidth) continue
      const { size } = f
      // Shared gusts, with individual flutter and a slower response for heavier flakes.
      const phase = time * f.frequency + f.phase
      const sway = Math.sin(phase)
      const flutter = 24 * sway + 9 * Math.sin(phase * 1.73)
      const target = (wind + flutter) * (0.65 + f.depth * 0.6) * (gentle ? 0.48 : 1)
      f.drift += (target - f.drift) * (1 - Math.exp(-dt * f.response))
      const speed = (gentle ? 22 + 24 * f.depth : 38 + 70 * f.depth)
        * (1 + 0.16 * (1 - 2 * sway * sway) - 0.1 * Math.sin(time + f.phase))
      f.x = (1 + f.x + dt * f.drift / (width + 64)) % 1
      f.y = (f.y + dt * speed / (height + 64)) % 1
      f.angle += dt * (f.spin + 0.6 * sway) * (gentle ? 0.3 : 1)
      ctx.setTransform(scale, 0, 0, scale, (f.x * (width + 64) - 32) * scale, (f.y * (height + 64) - 32) * scale)
      ctx.rotate(f.angle)
      ctx.globalAlpha = f.alpha
      ctx.drawImage(f.img, -size / 2, -size / 2, size, size)
    }
    ctx.resetTransform()
  }
  resize()
  window.addEventListener('resize', resize)
  frame = requestAnimationFrame(draw)
  cleanup = () => {
    cancelAnimationFrame(frame)
    window.removeEventListener('resize', resize)
  }
})
onUnmounted(() => cleanup?.())
</script>

<template>
  <canvas ref="canvas" aria-hidden="true" />
</template>

<style scoped>
canvas {
  position: fixed;
  z-index: 1000;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}
</style>
