<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount, watch } from 'vue'
import { useRouter } from 'vue-router'
import { Box, Button, Typography, RadioButton, Checkbox, HDivider, Window, RichText, RichInput, cursorDirective as vCursor, useCursorContext } from 'win-55-ui-vue'
import FileCopyWindow from '../components/FileCopyWindow.vue'
import { globalAxios } from '../net/axios'
import { YM_COUNTER } from '../helpers/constants'
import { useResponsiveBreakpoint } from '../composable/useResponsiveBreakpoint'
import { useCursorActivity } from '../composable/useCursorActivity'
import AudioButton from '../components/AudioButton.vue'
import { EVENT_NOW } from '../constants'
import { customEmojiDirective as vEmoji } from 'win-55-ui-vue'

type RegaFormData = {
  name: string
  exp: string
  contact: string
  members: string
  where: string
  tech: string
  prepare: string
  advice: string
  joined: boolean
  public: boolean
  hideteam: boolean
}

const router = useRouter()

const { width: viewportWidth, height: viewportHeight } = useResponsiveBreakpoint(0, [640, 1000])
const isMobile = computed(() => viewportWidth.value < 760)

const TOTAL_STEPS = 10

const currentStep = ref(0)
const fadeDuration = window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 1500
const openingPhase = ref<'fade' | 'waiting' | 'ready'>('fade')
const isOpening = computed(() => openingPhase.value !== 'ready')
useCursorActivity(computed(() => openingPhase.value === 'waiting'), 'busy')
let openingTimer: ReturnType<typeof setTimeout> | undefined
const showProgressWindow = ref(false)
let progressWindowTimer: ReturnType<typeof setTimeout> | undefined

onMounted(() => {
  // The UI grid debugger can replace the fade, so animationend isn't guaranteed.
  openingTimer = setTimeout(() => {
    openingPhase.value = 'waiting'
    openingTimer = setTimeout(() => {
      openingPhase.value = 'ready'
      progressWindowTimer = setTimeout(() => {
        showProgressWindow.value = true
      }, 300 + Math.floor(Math.random() * 701))
    }, 1000 + Math.floor(Math.random() * 2001))
  }, fadeDuration)
})

onBeforeUnmount(() => {
  clearTimeout(openingTimer)
  clearTimeout(progressWindowTimer)
})

const isSubmitting = ref(false)
useCursorActivity(isSubmitting, 'busy')
const cursor = useCursorContext()
const titleCursor = computed(() => cursor?.resolveRoleCss(isSubmitting.value ? 'wait' : 'move'))
const submitError = ref('')
const submitSuccess = ref(false)
const inputRef = ref<InstanceType<typeof RichInput> | null>(null)

watch(inputRef, input => input?.el?.focus(), { flush: 'post' })

function onInputKeydown(event: KeyboardEvent) {
  if (event.target !== inputRef.value?.el || event.isComposing || currentStep.value === 4) return

  event.preventDefault()
  event.stopPropagation()
  goNext()
}

const windowX = ref(100)
const windowY = ref(50)

const windowWidth = computed(() => isMobile.value ? viewportWidth.value : 760)
const windowHeight = computed(() => isMobile.value ? viewportHeight.value : 660)

onMounted(() => {
  windowX.value = Math.max(0, Math.round((window.innerWidth - 760) / 2))
  windowY.value = Math.max(20, Math.round((window.innerHeight - 660) / 2))
})

const formData = ref<RegaFormData>({
  name: '',
  exp: '',
  contact: '',
  members: '',
  where: '',
  tech: '',
  prepare: '',
  advice: '',
  joined: false,
  public: true,
  hideteam: false,
})

onMounted(() => {
  const dataRaw = localStorage.getItem('rega-form-state')
  if (!dataRaw) return

  try {
    const data = JSON.parse(dataRaw) as Partial<FormData>

    for (const key of Object.keys(data) as (keyof FormData)[]) {
      if (key in formData.value) {
        // @ts-expect-error cba
        formData.value[key] = data[key] as FormData[keyof FormData]
      }
    }
  } catch {
    // ignore invalid JSON
  }
})

const canGoNext = computed(() => {
  switch (currentStep.value) {
    case 0: return true
    case 1: return formData.value.name.trim() !== ''
    case 2: return formData.value.exp.trim() !== ''
    case 3: return formData.value.contact.trim() !== ''
    case 4: return formData.value.members.trim() !== ''
    case 5: return formData.value.where !== ''
    case 6: return formData.value.tech.trim() !== ''
    case 7: return formData.value.prepare.trim() !== ''
    case 8: return formData.value.advice.trim() !== ''
    case 9: return formData.value.joined
    default: return true
  }
})

function goNext() {
  if (currentStep.value < TOTAL_STEPS && canGoNext.value) {
    currentStep.value++
  }
  localStorage.setItem('rega-form-state', JSON.stringify(formData.value))
}

function goBack() {
  if (currentStep.value > 0) {
    currentStep.value--
  }
}

function goHome() {
  router.push('/')
}

const SIDEBAR_IMAGES: Record<number, string> = {
  0: '/1-welcome.png',
  1: '/2-identity.png',
  2: '/3-experience.png',
  3: '/4-contact.png',
  4: '/5-team.png',
  5: '/6-location.png',
  6: '/7-tech.png',
  7: '/8-prepare.png',
  8: '/9-advice.png',
  9: '/10-legal.png',
  10: '/11-final.png',
}

const sidebarImage = computed(() => SIDEBAR_IMAGES[currentStep.value] ?? SIDEBAR_IMAGES[0])

const venue = 'IT Парк, пр-т Комарова 21 к1'
const locationSummary = computed(() => {
  if (formData.value.where === 'Из ИТ-парка') return venue
  if (formData.value.where === 'И там, и там') return `Из дома, затем на ярмарку — ${venue}`
  return formData.value.where
})

const summaryText = computed(() =>
  `Команда: ${formData.value.name}[br]` +
  `Опыт: ${formData.value.exp}[br]` +
  `Контакты: ${formData.value.contact}[br]` +
  `О команде: ${formData.value.members}[br]` +
  `Где: ${locationSummary.value}[br]` +
  `Движок: ${formData.value.tech}[br]` +
  `Подготовка: ${formData.value.prepare}[br]` +
  `Совет: ${formData.value.advice}[br]` +
  `Публичная команда: ${formData.value.public ? 'Да' : 'Нет'}[br]` +
  `Скрывать участников: ${formData.value.hideteam ? 'Да' : 'Нет'}`
)

async function submit() {
  if (isSubmitting.value) return
  isSubmitting.value = true
  submitError.value = ''

  try {
    const res = await globalAxios.post('/rega', {
      name: formData.value.name,
      exp: formData.value.exp,
      contact: formData.value.contact,
      where: formData.value.where,
      category: 'Jam',
      members: formData.value.members,
      advice: formData.value.advice,
      prepare: formData.value.prepare,
      tech: formData.value.tech,
      public: formData.value.public,
      hideteam: formData.value.hideteam,
    })

    ym(YM_COUNTER, 'reachGoal', 'rega')
    window.localStorage.setItem('my-team', res.data.id)
    window.localStorage.setItem('edition', EVENT_NOW)
    submitSuccess.value = true
  } catch (e) {
    submitError.value = e instanceof Error ? e.message : 'Неизвестная ошибка'
  } finally {
    isSubmitting.value = false
  }
}

function goToTeams() {
  router.push('/teams')
}
</script>

<template>
  <div class="rega-bg" :style="{ animationDuration: fadeDuration + 'ms' }" />
  <!-- Lay out the installer and load its images and fonts during the opening delay. -->
  <div v-emoji class="wizard-overlay" :inert="isOpening" :class="{ 'wizard-opening': isOpening }">
    <Typography font-color="black">
      <FileCopyWindow v-if="showProgressWindow" :current-step="currentStep" :total-steps="TOTAL_STEPS" />
      <Window
        v-model:x="windowX"
        v-model:y="windowY"
        :width="windowWidth"
        :height="windowHeight"
        :faux="isMobile"
        :class="{ 'wizard-draggable': !isMobile }"
        :style="{ '--wizard-title-cursor': titleCursor }"
        icon="/icons/rega.png"
        title="Регистрация"
        :extra-styles="{ overflow: 'hidden', display: 'flex', flexDirection: 'column', ...(isMobile ? { left: '0px', top: '0px' } : {}) }"
      >
        <template #titlebar-buttons>
          <AudioButton src="/rega.mid.mp3" />
        </template>
        <div class="wizard-body">
          <div class="wizard-sidebar">
            <img :src="sidebarImage" class="wizard-sidebar-image" draggable="false" />
          </div>

          <div class="wizard-main" :aria-busy="isSubmitting" @keydown.enter="onInputKeydown">
            <div v-if="isMobile" class="wizard-mobile-image-wrap">
              <img :src="sidebarImage" class="wizard-mobile-image" draggable="false">
            </div>
            <!-- Шаг 0: Приветствие -->
            <template v-if="currentStep === 0">
              <Typography shorthand="Bold12" font-color="black">
                Добро пожаловать в мастер регистрации на Игровой Джем
              </Typography>
              <p class="wizard-text">
                Этот мастер поможет вам зарегистрировать команду
                для участия в Игровом Джеме.
              </p>
              <p class="wizard-text">
                Вам предстоит ответить на несколько вопросов
                о вашей команде, опыте и планах.
              </p>
              <p class="wizard-text">
                Нажмите &laquo;Далее&raquo; для продолжения.
              </p>
            </template>

            <!-- Шаг 1: Название команды -->
            <template v-if="currentStep === 1">
              <Typography shorthand="Bold12" font-color="black">
                Название команды
              </Typography>
              <p class="wizard-hint">
                Например, &laquo;Зайчики-попрыгайчики&raquo; или &laquo;Новая команда (1)&raquo;
              </p>
              <RichInput
                ref="inputRef"
                v-model="formData.name"
                show-emoji-button
                placeholder="Новая команда (2)"
                :extra-styles="{ width: '100%', marginTop: '12px' }"
              />
            </template>

            <!-- Шаг 2: Опыт -->
            <template v-if="currentStep === 2">
              <Typography shorthand="Bold12" font-color="black">
                Какой у вас опыт в написании игр?
              </Typography>
              <p class="wizard-hint">
                Не важно, много его у вас или мало, нам просто интересно :)
              </p>
              <RichInput
                ref="inputRef"
                v-model="formData.exp"
                show-emoji-button
                placeholder="0-3 года"
                :extra-styles="{ width: '100%', marginTop: '12px' }"
              />
            </template>

            <!-- Шаг 3: Контакты -->
            <template v-if="currentStep === 3">
              <Typography shorthand="Bold12" font-color="black">
                Оставьте ваши контакты
              </Typography>
              <p class="wizard-hint">
                ВКонтакте, Телеграм, Мой Мир Mail.RU, в какое окно кидать камень
              </p>
              <RichInput
                ref="inputRef"
                v-model="formData.contact"
                show-emoji-button
                placeholder="телеграм: @oleg_gaming"
                :extra-styles="{ width: '100%', marginTop: '12px' }"
              />
            </template>

            <!-- Шаг 4: О команде -->
            <template v-if="currentStep === 4">
              <Typography shorthand="Bold12" font-color="black">
                Расскажите о своей команде!
              </Typography>
              <p class="wizard-hint">
                Кто вы, что вы делаете, всё что угодно
              </p>
              <RichInput
                ref="inputRef"
                v-model="formData.members"
                multiline
                show-emoji-button
                placeholder="Мы - Новая Команда, с нами: Олег - разработчик, Олег (1) - дизайнер"
                :max-length="400"
                :extra-styles="{ width: '100%', marginTop: '12px', height: '160px' }"
              />
            </template>

            <!-- Шаг 5: Где хакатонить -->
            <template v-if="currentStep === 5">
              <Typography shorthand="Bold12" font-color="black">
                Где планируете хакатонить?
              </Typography>
              <p class="wizard-hint">
                Можно откуда угодно, но с нами — веселее
              </p>
              <Box type="border-groove" :extra-styles="{ padding: '12px', marginTop: '12px' }">
                <RadioButton
                  v-model="formData.where"
                  value="Из ИТ-парка"
                  :label="`С нами — ${venue}`"
                />
                <RadioButton
                  v-model="formData.where"
                  value="Из дома"
                  label="Из дома"
                />
                <RadioButton
                  v-model="formData.where"
                  value="И там, и там"
                  label="Из дома, а потом приду в IT Парк на ярмарку"
                />
              </Box>
            </template>

            <!-- Шаг 6: На чём делать игру -->
            <template v-if="currentStep === 6">
              <Typography shorthand="Bold12" font-color="black">
                На чём планируете делать игру?
              </Typography>
              <p class="wizard-hint">
                Unity? Godot? Свой движок, или что-то совсем серьёзное?
              </p>
              <RichInput
                ref="inputRef"
                v-model="formData.tech"
                show-emoji-button
                placeholder="Unreal Bomjine 2"
                :extra-styles="{ width: '100%', marginTop: '12px' }"
              />
            </template>

            <!-- Шаг 7: Подготовка -->
            <template v-if="currentStep === 7">
              <Typography shorthand="Bold12" font-color="black">
                Как будете готовиться?
              </Typography>
              <p class="wizard-hint">
                Читать литературу? Разминаться? Спать?
              </p>
              <RichInput
                ref="inputRef"
                v-model="formData.prepare"
                show-emoji-button
                placeholder="Прочитаю мангу про бетон и лягу спать в 7 утра"
                :max-length="128"
                :extra-styles="{ width: '100%', marginTop: '12px' }"
              />
            </template>

            <!-- Шаг 8: Совет -->
            <template v-if="currentStep === 8">
              <Typography shorthand="Bold12" font-color="black">
                Дайте совет остальным участникам
              </Typography>
              <p class="wizard-hint">
                Пейте водичку и ложитесь спать вовремя!
              </p>
              <RichInput
                ref="inputRef"
                v-model="formData.advice"
                show-emoji-button
                placeholder="Да"
                :max-length="128"
                :extra-styles="{ width: '100%', marginTop: '12px' }"
              />
            </template>

            <!-- Шаг 9: Чат + Приватность -->
            <template v-if="currentStep === 9">
              <Typography shorthand="Bold12" font-color="black">
                Почти готово!
              </Typography>
              <p class="wizard-label">
                Пожалуйста, подтвердите:
              </p>
              <div style="margin-top: 12px">
                <Checkbox
                  v-model="formData.joined"
                  label="Я зашёл в чат @omsky_gamedev и прочитал о формате Игрового Джема"
                />
              </div>

              <p class="wizard-label" style="margin-top: 30px">
                Приватность команды:
              </p>
              <div style="margin-top: 12px">
                <Checkbox
                  :model-value="!formData.public"
                  label="Не анонсировать регистрацию в чат и скрыть команду из списка участников"
                  @update:model-value="formData.public = !$event"
                />
                <Checkbox
                  v-model="formData.hideteam"
                  label="Скрывать участников команды"
                />
              </div>

              <div class="wizard-privacy-note" style="margin-top: 28px;">
                <div class="mini-br">
                  О формате Игрового Джема можно почитать
                  <a href="https://vk.com/@-41503523-chto-za-ludum-dare-aka-old48" target="_blank">
                    по ссылке.
                  </a>
                </div>

                <div class="mini-br">
                  Чат Омского Геймдева: <a href="https://t.me/omsky_gamedev">тут!</a> ВК: <a target="_blank" href="https://vk.com/old48">тут!</a>
                </div>

                <div class="mini-br">
                  Отправляя форму вы соглашаетесь с
                  <router-link to="/privacy" target="_blank">
                    политикой конфиденциальности
                  </router-link>
                </div>
              </div>
            </template>

            <!-- Шаг 10: Завершение -->
            <template v-if="currentStep === TOTAL_STEPS && !submitSuccess">
              <Typography shorthand="Bold12" font-color="black">
                Завершение регистрации
              </Typography>
              <p class="wizard-summary-note">
                Проверьте данные и нажмите &laquo;Готово&raquo;:
              </p>
              <Box
                type="textarea"
                overflow="auto"
                :extra-styles="{ width: '100%', marginTop: '12px', padding: '4px', height: 'calc(1.4em * 8)', whiteSpace: 'pre-wrap' }"
              >
                <RichText allow-links allow-sizes>
                  {{ summaryText }}
                </RichText>
              </Box>
              <p v-if="submitError" class="wizard-error" role="alert">
                {{ submitError }}
              </p>
            </template>

            <!-- После успешной регистрации -->
            <template v-if="submitSuccess">
              <Typography shorthand="Bold12" font-color="black">
                Регистрация завершена!
              </Typography>
              <p class="wizard-text">
                Ваша команда &laquo;{{ formData.name }}&raquo; успешно
                зарегистрирована на Игровой Джем.
              </p>
              <p class="wizard-text" style="margin-top: 30px">
                Нажмите &laquo;Готово&raquo; чтобы перейти к списку команд.
              </p>
            </template>
          </div>
        </div>

        <HDivider />

        <div class="wizard-footer">
          <template v-if="submitSuccess">
            <Button @click="goToTeams">
              Готово
            </Button>
          </template>
          <template v-else>
            <Button v-if="isMobile" @click="goHome">
              Отмена
            </Button>

            <div class="wizard-footer-nav">
              <Button :disabled="currentStep === 0 || isSubmitting" @click="goBack">
                &lt; Назад
              </Button>

              <Button v-if="currentStep < TOTAL_STEPS" :disabled="!canGoNext" @click="goNext">
                Далее &gt;
              </Button>
              <Button v-else v-cursor="isSubmitting ? 'wait' : 'link'" :disabled="isSubmitting" @click="submit">
                {{ isSubmitting ? 'Отправка...' : 'Готово' }}
              </Button>

              <template v-if="!isMobile">
                <div style="width: 24px" />
                <Button @click="goHome">
                  Отмена
                </Button>
              </template>
            </div>
          </template>
        </div>
      </Window>
    </Typography>
  </div>
</template>

<style scoped>
.wizard-draggable :deep(.titlebar-text) {
  --win55-cursor-native: var(--wizard-title-cursor);
}

.wizard-overlay {
  position: fixed;
  inset: 0;
  z-index: 100;
}

.wizard-opening {
  opacity: 0;
  pointer-events: none;
}

.wizard-body {
  display: flex;
  min-height: 510px;
}

.wizard-sidebar {
  width: 246px;
  flex-shrink: 0;
  background: linear-gradient(180deg, #5555ff 0%, #0000aa 100%);
  display: flex;
  align-items: center;
  justify-content: center;
}

.wizard-sidebar-image {
  image-rendering: pixelated;
  border: 2px solid black;
  position: relative;
  left: 2px;
}

.wizard-main {
  flex: 1;
  padding: 24px 30px;
}

.wizard-text {
  margin-top: 24px;
  line-height: 1.4;
}

.wizard-label {
  margin-top: 18px;
}

.wizard-hint {
  margin-top: 12px;
  opacity: 0.6;
  line-height: 1.3;
}

.wizard-error {
  margin-top: 18px;
  color: red;
}

.wizard-privacy-note {
  margin-top: 30px;
  opacity: 0.6;
  line-height: 1.3;
}

.wizard-privacy-note a {
  color: inherit;
  text-decoration: underline;
}

.wizard-summary-note {
  margin-top: 12px;
  opacity: 0.6;
}

.wizard-footer {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  padding: 12px 18px;
}

.rega-bg {
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  right: 0;
  background-image: url('/installer-bg.png');
  background-position: top right;
  background-repeat: no-repeat;
  background-size: 100% 100%; /* Width auto, height 100% - stretches vertically */
  animation-name: fade;
}

@media (max-width: 1499px) {
  .rega-bg {
    background-size: auto 100%;
  }
}

@keyframes fade {
  0% {
    opacity: 0;
  }
  100% {
    opacity: 1;
  }
}

.wizard-mobile-image-wrap {
  display: none;
}

.wizard-footer-nav {
  display: flex;
  align-items: center;
}

@media (max-width: 760px) {
  .wizard-overlay {
    position: initial;
  }

  .wizard-sidebar {
    display: none;
  }

  .wizard-body {
    flex-direction: column;
    min-height: 0;
    flex: 1;
  }

  .wizard-main {
    padding: 16px;
    flex: 1;
    overflow-y: auto;
    min-height: 0;
  }

  .wizard-mobile-image-wrap {
    display: block;
    overflow: hidden;
    margin-bottom: 8px;
  }

  .wizard-mobile-image {
    /* Image is 246x510. Rotated 90deg → visually 510x246.
       CSS height (original 510 side) becomes visual width after rotation.
       Set it to fill container width. */
    display: block;
    image-rendering: pixelated;
    border: 2px solid black;
    transform: rotate(90deg);
    height: calc(100vw - 32px);
    width: auto;
    /* Layout box stays 246xH unrotated. Excess vertical space = H*(1 - 246/510) = H*264/510.
       Collapse it equally top/bottom with negative margins. */
    margin: calc((100vw - 32px) * -132 / 510) auto;
  }

  .wizard-footer {
    justify-content: space-between;
  }

}

  .mini-br:not(:last-child) {
    margin-bottom: 8px;
  }
</style>
