<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { Box, RichText, Typography, Window } from 'win-55-ui-vue'
import { globalAxios } from '../net/axios'
import { useCursorActivity } from '../composable/useCursorActivity'
import { YM_COUNTER } from '../helpers/constants'
import IntGrid from '../components/IntGrid.vue'
import { customEmojiDirective as vEmoji } from 'win-55-ui-vue';

interface ITeamData {
  id: number
  name: string
  exp: string
  contact: string
  where: string
  category: string
  members: string
  advice: string
  prepare: string
  tech: string
}

const loading = ref(true)
useCursorActivity(loading, 'progress')
const teams = ref<ITeamData[]>([])
const activeTeam = ref(0)
const animate = ref(false)

const N = 700 // animation duration
const M = 150 // delay step

onMounted(() => {
  ym(YM_COUNTER, 'reachGoal', 'view-teams')

  globalAxios.get('/rega')
    .then((d) => {
      teams.value = d.data
      activeTeam.value = parseInt(window.localStorage.getItem('my-team') ?? '') || 0

      requestAnimationFrame(() => {
        animate.value = true
      })
    })
    .catch(() => {
      alert('Не удалось загрузить команды :(')
    })
    .finally(() => {
      loading.value = false
    })
})

function trimTeamName(n: string) {
  if (n.length > 28) {
    return n.trim().slice(0,28) + '...'
  }
  return n
}
</script>

<template>
  <Box v-if="loading" type="panel-d-2" extra-class="d-box-black" role="status" aria-live="polite" :aria-busy="loading">
    Загружаем команды...
  </Box>

  <IntGrid v-else
           v-emoji
           mode="auto-column"
           :element-width="512"
           align="center"
  >
    <Window
      v-for="(t, idx) in teams"
      :key="t.id"
      faux
      class="team-window"
      :class="{ 'animate-in': animate }"
      :style="{
        animationDuration: N + 'ms',
        animationDelay: (idx * M) + 'ms'
      }"
      :type="(activeTeam === t.id ? 'notification' : 'panel-d-2')"
      :title="`№ ${idx + 1} ${trimTeamName(t.name)}`"
    >
      <Box type="textarea">
        <div class="team-text" style="padding: 6px">
          <div>
            <Typography shorthand="Bold12">
              Название:
            </Typography> <RichText>{{ t.name }}</RichText>
          </div>
          <br />
          <div>
            <Typography shorthand="Bold12">
              Опыт:
            </Typography> <RichText>{{ t.exp }}</RichText>
          </div>
          <div>
            <Typography shorthand="Bold12">
              Класс:
            </Typography> <RichText>{{ t.tech }}</RichText>
          </div>
          <div>
            <Typography shorthand="Bold12">
              Контакты:
            </Typography> <RichText>{{ t.contact }}</RichText>
          </div>
          <div>
            <Typography shorthand="Bold12">
              Где хакатонит:
            </Typography> <RichText>{{ t.where }}</RichText>
          </div>
          <br />
          <div>
            <Typography shorthand="Bold12">
              Участники:
            </Typography>
            <RichText allow-sizes>
              {{ t.members }}
            </RichText>
          </div>
          <br />
          <div>
            <Typography shorthand="Bold12">
              Как готовится:
            </Typography> <RichText>{{ t.prepare }}</RichText>
          </div>
          <div>
            <Typography shorthand="Bold12">
              Полезный совет:
            </Typography> <RichText>
              {{ t.advice }}
            </RichText>
          </div>
        </div>
      </Box>
    </Window>
  </IntGrid>
</template>

<style scoped>
.team-window {
  opacity: 0;
  transform: translateY(0px);
}

.animate-in {
  animation-name: flyIn;
  animation-fill-mode: forwards;
  animation-timing-function: cubic-bezier(0.34, 1.56, 0.64, 1);
}

.team-window {
  word-break: break-all;
}

@keyframes flyIn {
  from {
    opacity: 0;
    transform: down, translateY(-480px)
  }

  to {
    opacity: 1;
  }
}
</style>
