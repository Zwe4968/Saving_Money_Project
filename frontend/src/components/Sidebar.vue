<template>
  <aside class="sidebar">
    <div class="sidebar-logo">
      <i class="fa-solid fa-wallet"></i>
      <span>VOL</span>
    </div>

    <ul class="nav-links">
      <li>
        <router-link to="/dashboard" class="nav-item-link" active-class="active">
          <i class="fa-solid fa-chart-pie"></i>
          <span>{{ t('sidebar.dashboard') }}</span>
        </router-link>
      </li>
      <li>
        <router-link to="/accounts" class="nav-item-link" active-class="active">
          <i class="fa-solid fa-building-columns"></i>
          <span>{{ t('sidebar.accounts') }}</span>
        </router-link>
      </li>
      <li>
        <router-link to="/liabilities" class="nav-item-link" active-class="active">
          <i class="fa-solid fa-hand-holding-dollar"></i>
          <span>{{ t('sidebar.liabilities') }}</span>
        </router-link>
      </li>
      <li>
        <router-link to="/transactions" class="nav-item-link" active-class="active">
          <i class="fa-solid fa-money-bill-transfer"></i>
          <span>{{ t('sidebar.transactions') }}</span>
        </router-link>
      </li>
      <li>
        <router-link to="/reports" class="nav-item-link" active-class="active">
          <i class="fa-solid fa-chart-line"></i>
          <span>{{ t('sidebar.reports') }}</span>
        </router-link>
      </li>
      <li>
        <router-link to="/settings" class="nav-item-link" active-class="active">
          <i class="fa-solid fa-gear"></i>
          <span>{{ t('sidebar.settings') }}</span>
        </router-link>
      </li>
    </ul>

    <div class="sidebar-footer" v-if="user">
      <div class="d-flex align-items-center justify-content-between mb-3 px-2">
        <div class="d-flex align-items-center gap-2">
          <img v-if="avatarUrl" :src="avatarUrl" class="rounded-circle" style="width: 38px; height: 38px; object-fit: cover;" alt="" />
          <div v-else class="rounded-circle bg-secondary d-flex align-items-center justify-content-center text-white" style="width: 38px; height: 38px;">
            <i class="fa-solid fa-user"></i>
          </div>
          <div>
            <div class="fw-bold text-truncate" style="max-width: 130px; font-size: 14px;">{{ user.username }}</div>
            <div class="text-secondary fw-semibold text-truncate" style="max-width: 130px; font-size: 11px;">{{ user.email }}</div>
          </div>
        </div>
      </div>
      <button @click="handleLogout" class="btn btn-glass w-100 d-flex align-items-center justify-content-center gap-2 py-2">
        <i class="fa-solid fa-arrow-right-from-bracket"></i>
        <span>{{ t('sidebar.logout') }}</span>
      </button>
    </div>
  </aside>
</template>

<script>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import store, { API_BASE_URL } from '../store.js'

export default {
  name: 'Sidebar',
  setup() {
    const router = useRouter()
    const { t } = useI18n()
    const user = computed(() => store.state.user)
    const avatarUrl = computed(() => user.value && user.value.avatar_url ? `${API_BASE_URL}${user.value.avatar_url}` : null)

    const handleLogout = () => {
      store.logout()
      router.push('/login')
    }

    return {
      t,
      user,
      avatarUrl,
      handleLogout
    }
  }
}
</script>
