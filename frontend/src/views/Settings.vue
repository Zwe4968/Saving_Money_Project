<template>
  <div class="container-fluid animate-fade-in">
    <!-- Header -->
    <div class="mb-4">
      <h1 class="h2 mb-1">{{ t('settings.title') }}</h1>
      <p class="text-secondary mb-0">{{ t('settings.subtitle') }}</p>
    </div>

    <div class="row g-4">
      <!-- Group: Profile Photo + Profile Info -->
      <div class="col-12 col-lg-6">
        <div class="glass-card p-4 h-100">
          <h5 class="mb-3 text-secondary">{{ t('settings.profilePhoto') }}</h5>

          <div class="d-flex align-items-center gap-4">
            <img v-if="avatarUrl" :src="avatarUrl" class="rounded-circle" style="width: 80px; height: 80px; object-fit: cover;" alt="" />
            <div v-else class="rounded-circle bg-secondary d-flex align-items-center justify-content-center text-white" style="width: 80px; height: 80px;">
              <i class="fa-solid fa-user fa-2x"></i>
            </div>

            <div>
              <input ref="fileInput" type="file" accept="image/png, image/jpeg, image/gif, image/webp" class="d-none" @change="handleAvatarSelected" />
              <button type="button" class="btn btn-glass" :disabled="photoLoading" @click="fileInput.click()">
                <span v-if="photoLoading" class="spinner-border spinner-border-sm me-2"></span>
                <i v-else class="fa-solid fa-camera me-2"></i>
                <span>{{ t('settings.changePhoto') }}</span>
              </button>
            </div>
          </div>

          <hr class="border-white border-opacity-10 my-4" />

          <h5 class="mb-3 text-secondary">{{ t('settings.profileInformation') }}</h5>

          <form @submit.prevent="handleProfileSubmit">
            <div class="mb-3">
              <label class="form-label">{{ t('settings.username') }}</label>
              <input v-model="profileForm.username" type="text" class="form-control" required minlength="3" />
            </div>

            <div class="mb-4">
              <label class="form-label">{{ t('settings.email') }}</label>
              <input v-model="profileForm.email" type="email" class="form-control" required />
            </div>

            <button type="submit" class="btn btn-premium-grad" :disabled="profileLoading">
              <span v-if="profileLoading" class="spinner-border spinner-border-sm me-2"></span>
              <span>{{ t('settings.saveProfile') }}</span>
            </button>
          </form>
        </div>
      </div>

      <!-- Group: Change Password + Language -->
      <div class="col-12 col-lg-6">
        <div class="glass-card p-4 h-100">
          <h5 class="mb-3 text-secondary">{{ t('settings.changePassword') }}</h5>

          <form @submit.prevent="handlePasswordSubmit">
            <div class="mb-3">
              <label class="form-label">{{ t('settings.currentPassword') }}</label>
              <input v-model="passwordForm.current_password" type="password" class="form-control" required />
            </div>

            <div class="mb-3">
              <label class="form-label">{{ t('settings.newPassword') }}</label>
              <input v-model="passwordForm.new_password" type="password" class="form-control" required minlength="6" />
            </div>

            <div class="mb-4">
              <label class="form-label">{{ t('settings.confirmNewPassword') }}</label>
              <input v-model="passwordForm.confirm_password" type="password" class="form-control" required minlength="6" />
            </div>

            <button type="submit" class="btn btn-premium-grad" :disabled="passwordLoading">
              <span v-if="passwordLoading" class="spinner-border spinner-border-sm me-2"></span>
              <span>{{ t('settings.updatePassword') }}</span>
            </button>
          </form>

          <hr class="border-white border-opacity-10 my-4" />

          <h5 class="mb-3 text-secondary">{{ t('settings.language') }}</h5>
          <p class="text-secondary small mb-3">{{ t('settings.languageHint') }}</p>

          <select v-model="selectedLocale" @change="handleLocaleChange" class="form-select">
            <option v-for="loc in supportedLocales" :key="loc.code" :value="loc.code">{{ loc.label }}</option>
          </select>
        </div>
      </div>

      <!-- Currency -->
      <div class="col-12 col-lg-6">
        <div class="glass-card p-4 h-100">
          <h5 class="mb-3 text-secondary">{{ t('settings.currency') }}</h5>
          <p class="text-secondary small mb-3">{{ t('settings.currencyHint') }}</p>

          <select v-model="selectedCurrency" @change="handleCurrencyChange" class="form-select">
            <option v-for="cur in supportedCurrencies" :key="cur.code" :value="cur.code">{{ cur.label }}</option>
          </select>
        </div>
      </div>

      <!-- Danger Zone -->
      <div class="col-12 col-lg-6">
        <div class="glass-card p-4 h-100 border-start border-danger border-3">
          <h5 class="mb-2 text-danger">{{ t('settings.dangerZone') }}</h5>
          <p class="text-secondary small mb-3">{{ t('settings.dangerZoneDesc') }}</p>
          <button @click="handleDeleteAccount" class="btn btn-glass text-danger" :disabled="deleting">
            <span v-if="deleting" class="spinner-border spinner-border-sm me-2"></span>
            <i v-else class="fa-solid fa-user-xmark me-2"></i>
            <span>{{ t('settings.deleteAccount') }}</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { reactive, ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import store, { API_BASE_URL } from '../store.js'
import { SUPPORTED_LOCALES } from '../i18n.js'
import { SUPPORTED_CURRENCIES, currentCurrency, setCurrency } from '../currency.js'

export default {
  name: 'Settings',
  setup() {
    const router = useRouter()
    const { t, locale } = useI18n()

    const fileInput = ref(null)
    const photoLoading = ref(false)
    const avatarUrl = computed(() => {
      const user = store.state.user
      return user && user.avatar_url ? `${API_BASE_URL}${user.avatar_url}` : null
    })

    const profileForm = reactive({ username: '', email: '' })
    const profileLoading = ref(false)

    const passwordForm = reactive({ current_password: '', new_password: '', confirm_password: '' })
    const passwordLoading = ref(false)

    const deleting = ref(false)

    const supportedLocales = SUPPORTED_LOCALES
    const selectedLocale = ref(locale.value)

    const handleLocaleChange = () => {
      locale.value = selectedLocale.value
      localStorage.setItem('locale', selectedLocale.value)
    }

    const supportedCurrencies = SUPPORTED_CURRENCIES
    const selectedCurrency = ref(currentCurrency.value)

    const handleCurrencyChange = () => {
      setCurrency(selectedCurrency.value)
    }

    const handleAvatarSelected = async (event) => {
      const file = event.target.files[0]
      if (!file) return

      photoLoading.value = true
      try {
        const formData = new FormData()
        formData.append('file', file)
        const result = await store.apiRequest('/api/auth/avatar', {
          method: 'POST',
          body: formData
        })
        store.updateUser({ ...store.state.user, avatar_url: result.avatar_url })
        alert(t('settings.photoUpdated'))
      } catch (err) {
        alert(t('settings.photoUpdateFailed') + err.message)
      } finally {
        photoLoading.value = false
        event.target.value = ''
      }
    }

    const handleProfileSubmit = async () => {
      if (!confirm(t('settings.confirmSaveProfile'))) return

      profileLoading.value = true
      try {
        const updatedUser = await store.apiRequest('/api/auth/user', {
          method: 'PUT',
          body: JSON.stringify(profileForm)
        })
        store.updateUser(updatedUser)
        alert(t('settings.profileUpdated'))
      } catch (err) {
        alert(t('settings.profileUpdateFailed') + err.message)
      } finally {
        profileLoading.value = false
      }
    }

    const handlePasswordSubmit = async () => {
      if (passwordForm.new_password !== passwordForm.confirm_password) {
        alert(t('settings.passwordMismatch'))
        return
      }

      passwordLoading.value = true
      try {
        await store.apiRequest('/api/auth/password', {
          method: 'PUT',
          body: JSON.stringify({
            current_password: passwordForm.current_password,
            new_password: passwordForm.new_password
          })
        })
        passwordForm.current_password = ''
        passwordForm.new_password = ''
        passwordForm.confirm_password = ''
        alert(t('settings.passwordUpdated'))
      } catch (err) {
        alert(t('settings.passwordUpdateFailed') + err.message)
      } finally {
        passwordLoading.value = false
      }
    }

    const handleDeleteAccount = async () => {
      if (!confirm(t('settings.confirmDeleteAccount'))) return

      deleting.value = true
      try {
        await store.apiRequest('/api/auth/user', { method: 'DELETE' })
        store.logout()
        router.push('/login')
      } catch (err) {
        alert(t('settings.deleteAccountFailed') + err.message)
      } finally {
        deleting.value = false
      }
    }

    onMounted(() => {
      if (store.state.user) {
        profileForm.username = store.state.user.username
        profileForm.email = store.state.user.email
      }
    })

    return {
      t,
      fileInput,
      photoLoading,
      avatarUrl,
      handleAvatarSelected,
      profileForm,
      profileLoading,
      passwordForm,
      passwordLoading,
      deleting,
      supportedLocales,
      selectedLocale,
      handleLocaleChange,
      supportedCurrencies,
      selectedCurrency,
      handleCurrencyChange,
      handleProfileSubmit,
      handlePasswordSubmit,
      handleDeleteAccount
    }
  }
}
</script>
