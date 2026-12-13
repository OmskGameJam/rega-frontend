<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'
import {
  AmbientLight, Color, CylinderGeometry, DirectionalLight, InstancedMesh,
  MeshPhongMaterial, Object3D, PerspectiveCamera, Scene, SphereGeometry,
  Vector3, WebGLRenderer,
} from 'three'

import { OrbitControls } from 'three/addons/controls/OrbitControls.js'

const props = defineProps<{ paused: boolean }>()
let restart: (() => void) | undefined
defineExpose({ restart: () => restart?.() })

const canvas = ref<HTMLCanvasElement>()
let cleanup: (() => void) | undefined

const directions = [
  new Vector3(1, 0, 0), new Vector3(-1, 0, 0),
  new Vector3(0, 1, 0), new Vector3(0, -1, 0),
  new Vector3(0, 0, 1), new Vector3(0, 0, -1),
]
const colors = [0xff3434, 0x31ff66, 0x398aff, 0xffc928, 0xdf44ff, 0x28ebff, 0xff7629, 0xff51a7, 0xaaff32, 0x846aff]
const capacity = 1900
const up = new Vector3(0, 1, 0)

onMounted(() => {
  const el = canvas.value!
  const context = el.getContext('webgl2')
  if (!context) return

  const renderer = new WebGLRenderer({ canvas: el, context })
  const camera = new PerspectiveCamera(38, 1, 1, 90)
  camera.position.z = 32
  const controls = new OrbitControls(camera, el)
  controls.enablePan = false
  controls.enableZoom = false
  controls.rotateSpeed = 0.65
  let manual = false
  controls.addEventListener('start', () => { manual = true })
  const scene = new Scene()
  controls.addEventListener('change', () => renderer.render(scene, camera))
  const light = new DirectionalLight(0xffffff, 3)
  light.position.set(-4, 6, 5)
  const rim = new DirectionalLight(0xaccaff, 1.8)
  rim.position.set(5, -2, -3)
  scene.add(light, rim, new AmbientLight(0xffffff, 0.45))

  // Share two draw calls across all pipes, including the moving tips.
  const material = new MeshPhongMaterial({ specular: 0xffffff, shininess: 42 })
  const tubes = new InstancedMesh(new CylinderGeometry(0.29, 0.29, 1, 16), material, capacity)
  // Even a single-segment pipe can have a sphere at both ends.
  const joints = new InstancedMesh(new SphereGeometry(0.35, 16, 12), material, capacity * 2)
  tubes.frustumCulled = joints.frustumCulled = false
  scene.add(tubes, joints)
  const part = new Object3D()
  let limit = 0
  const occupied = new Set<string>()
  const key = (v: Vector3) => v.toArray().join(',')
  const paths = colors.map(color => ({
    color: new Color(color), point: new Vector3(), direction: up, index: -1, remaining: 0,
  }))

  function spawn(path: typeof paths[number]) {
    path.index = -1
    path.remaining = 0
    for (let attempt = 0; attempt < 50; attempt++) {
      const x = Math.floor(Math.random() * (2 * limit + 1)) - limit
      const y = Math.floor(Math.random() * 17) - 8
      const z = Math.floor(Math.random() * 11) - 5
      if (Math.abs(y) < 3 && Math.abs(x) < limit / 2) continue
      const start = new Vector3(x, y, z)
      if (occupied.has(key(start))) continue
      path.remaining = 12 + Math.floor(Math.random() * 36)
      path.point.copy(start)
      path.direction = directions[Math.floor(Math.random() * 4)]
      occupied.add(key(start))
      return
    }
  }

  function reset() {
    tubes.count = joints.count = 0
    occupied.clear()
    paths.forEach(spawn)
  }

  function addJoint({ point, color }: typeof paths[number]) {
    part.position.copy(point)
    part.scale.setScalar(1)
    part.updateMatrix()
    joints.setMatrixAt(joints.count, part.matrix)
    joints.setColorAt(joints.count++, color)
  }

  function finishAndRespawn(path: typeof paths[number]) {
    if (path.index >= 0) addJoint(path)
    spawn(path)
  }

  function advance() {
    if (tubes.count + paths.length > Math.min(capacity, Math.max(950, limit * 95))) reset()
    let active = 0
    for (const path of paths) {
      if (!path.remaining) finishAndRespawn(path)
      if (!path.remaining) continue
      const { point, color } = path
      const options = directions.filter(dir => {
        const next = point.clone().add(dir)
        return Math.abs(next.x) <= limit && Math.abs(next.y) <= 9 &&
          Math.abs(next.z) <= 6 && !occupied.has(key(next))
      })
      if (!options.length) {
        finishAndRespawn(path)
        continue
      }
      active++
      const previous = path.direction
      if (!options.includes(path.direction) || Math.random() < 0.42) {
        path.direction = options[Math.floor(Math.random() * options.length)]
      }
      if (path.index < 0 || previous !== path.direction) addJoint(path)
      path.index = tubes.count++
      tubes.setColorAt(path.index, color)
      path.remaining--
      point.add(path.direction)
      occupied.add(key(point))
    }
    if (!active) reset()
    if (tubes.instanceColor) tubes.instanceColor.needsUpdate = true
    if (joints.instanceColor) joints.instanceColor.needsUpdate = true
  }

  function updateTubes(progress: number) {
    for (const { index, point, direction } of paths) {
      if (index < 0) continue
      part.position.copy(point).addScaledVector(direction, progress / 2 - 1)
      part.quaternion.setFromUnitVectors(up, direction)
      part.scale.set(1, progress, 1)
      part.updateMatrix()
      tubes.setMatrixAt(index, part.matrix)
    }
    tubes.instanceMatrix.needsUpdate = joints.instanceMatrix.needsUpdate = true
  }

  let progress = 0
  restart = () => {
    reset()
    advance()
    updateTubes(1)
    renderer.render(scene, camera)
    progress = 1
  }
  const observer = new ResizeObserver(() => {
    camera.aspect = el.clientWidth / el.clientHeight
    camera.updateProjectionMatrix()
    renderer.setSize(Math.ceil(el.clientWidth / 2), Math.ceil(el.clientHeight / 2), false)
    limit = Math.max(4, Math.floor(9 * camera.aspect))
    restart?.()
  })
  observer.observe(el)
  let last = performance.now()
  const reduced = matchMedia('(prefers-reduced-motion: reduce)')
  let elapsed = 0
  renderer.setAnimationLoop(now => {
    if (!limit || now - last < 16) return
    const delta = Math.min(now - last, 100)
    last = now
    if (props.paused) return
    if (!manual && !reduced.matches) {
      elapsed += delta
      scene.rotation.y = Math.sin(elapsed / 3400) * 0.26
      scene.rotation.x = Math.cos(elapsed / 2700) * 0.16
    }
    progress += delta / (reduced.matches ? 320 : 165)
    if (progress >= 1) {
      updateTubes(1)
      advance()
      progress -= 1
    }
    updateTubes(progress)
    renderer.render(scene, camera)
  })
  cleanup = () => {
    controls.dispose()
    observer.disconnect()
    renderer.setAnimationLoop(null)
    for (const mesh of [tubes, joints]) {
      mesh.geometry.dispose()
      mesh.dispose()
    }
    material.dispose()
    renderer.dispose()
  }
})
onUnmounted(() => cleanup?.())
</script>

<template>
  <canvas ref="canvas" aria-hidden="true" />
</template>

<style scoped>
canvas {
  cursor: grab;
  display: block;
  width: 100%;
  height: 512px;
  background: black;
  image-rendering: pixelated;
}
canvas:active { cursor: grabbing; }
</style>
