<template>
  <nav class="mobile-navbar">
    <router-link to="/dashboard" class="mobile-nav-link" active-class="active">
      <i class="fa-solid fa-chart-pie"></i>
      <span>{{ t('mobileNav.home') }}</span>
    </router-link>

    <router-link to="/accounts" class="mobile-nav-link" active-class="active">
      <i class="fa-solid fa-building-columns"></i>
      <span>{{ t('mobileNav.wallet') }}</span>
    </router-link>

    <!-- Floating Hexagon Button -->
    <div class="mobile-fab-container">
      <button @click="navigateToTransaction" class="hex-btn" :title="t('mobileNav.addTransaction')">
        <i class="fa-solid fa-money-bill-transfer"></i>
      </button>
    </div>

    <router-link to="/liabilities" class="mobile-nav-link" active-class="active">
      <i class="fa-solid fa-hand-holding-dollar"></i>
      <span>{{ t('mobileNav.liabilities') }}</span>
    </router-link>

    <router-link to="/reports" class="mobile-nav-link" active-class="active">
      <i class="fa-solid fa-chart-line"></i>
      <span>{{ t('mobileNav.reports') }}</span>
    </router-link>
  </nav>
</template>

<script>
import { useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'

export default {
  name: 'MobileNav',
  setup() {
    const router = useRouter()
    const { t } = useI18n()

    const navigateToTransaction = () => {
      router.push('/transactions')
    }

    return {
      t,
      navigateToTransaction
    }
  }
}
</script>
