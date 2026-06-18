<template>
  <div class="col-11 col-sm-8 col-md-6 col-lg-4 animate-fade-in">
    <div class="glass-card p-4 p-sm-5">
      <div class="text-center mb-4">
        <div class="d-inline-flex align-items-center justify-content-center rounded-4 bg-glass p-3 mb-3" style="width: 60px; height: 60px;">
          <i class="fa-solid fa-wallet fa-2x" style="background: var(--grad-pink); -webkit-background-clip: text; -webkit-text-fill-color: transparent;"></i>
        </div>
        <h2 class="mb-1">{{ t('register.createAccount') }}</h2>
        <p class="text-secondary small">{{ t('register.subtitle') }}</p>
      </div>

      <form @submit.prevent="handleSubmit">
        <!-- Error Alert -->
        <div v-if="error" class="alert alert-danger border-0 bg-danger bg-opacity-25 text-white d-flex align-items-center gap-2 mb-4" style="border-radius: 12px;">
          <i class="fa-solid fa-circle-exclamation"></i>
          <span class="small">{{ error }}</span>
        </div>

        <div class="mb-3">
          <label class="form-label">{{ t('register.username') }}</label>
          <input
            v-model="form.username"
            type="text"
            class="form-control"
            :placeholder="t('register.usernamePlaceholder')"
            required
          />
        </div>

        <div class="mb-3">
          <label class="form-label">{{ t('register.email') }}</label>
          <input
            v-model="form.email"
            type="email"
            class="form-control"
            :placeholder="t('register.emailPlaceholder')"
            required
          />
        </div>

        <div class="mb-3">
          <label class="form-label">{{ t('register.password') }}</label>
          <input
            v-model="form.password"
            type="password"
            class="form-control"
            :placeholder="t('register.passwordPlaceholder')"
            required
          />
        </div>

        <div class="mb-4">
          <label class="form-label">{{ t('register.confirmPassword') }}</label>
          <input
            v-model="form.confirmPassword"
            type="password"
            class="form-control"
            :placeholder="t('register.confirmPasswordPlaceholder')"
            required
          />
        </div>

        <button
          type="submit"
          class="btn btn-premium-grad w-100 mb-3"
          :disabled="loading"
        >
          <span v-if="loading" class="spinner-border spinner-border-sm me-2" role="status"></span>
          <span>{{ t('register.signUp') }}</span>
        </button>

        <p class="text-center text-secondary small mb-0">
          {{ t('register.haveAccount') }}
          <router-link to="/login" class="text-decoration-none text-white fw-bold">{{ t('register.signIn') }}</router-link>
        </p>
      </form>
    </div>
  </div>
</template>

<script>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import store from '../store.js'

export default {
  name: 'Register',
  setup() {
    const router = useRouter()
    const { t } = useI18n()
    const error = ref('')
    const loading = ref(false)

    const form = reactive({
      username: '',
      email: '',
      password: '',
      confirmPassword: ''
    })

    const handleSubmit = async () => {
      error.value = ''

      // Basic validations
      if (form.password.length < 6) {
        error.value = t('register.errorPasswordLength')
        return
      }

      if (form.password !== form.confirmPassword) {
        error.value = t('register.errorPasswordMismatch')
        return
      }

      loading.value = true
      try {
        const response = await store.apiRequest('/api/auth/register', {
          method: 'POST',
          body: JSON.stringify({
            username: form.username,
            email: form.email,
            password: form.password
          })
        })

        // Log user in automatically on successful registration
        store.login(response.access_token, response.user)

        // Redirect to dashboard
        router.push('/dashboard')
      } catch (err) {
        error.value = err.message || t('register.errorRegistrationFailed')
      } finally {
        loading.value = false
      }
    }

    return {
      t,
      form,
      error,
      loading,
      handleSubmit
    }
  }
}
</script>
