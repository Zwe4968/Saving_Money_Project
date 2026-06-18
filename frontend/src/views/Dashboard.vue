<template>
  <div class="container-fluid animate-fade-in">
    <!-- Header -->
    <div class="d-flex flex-wrap justify-content-between align-items-center mb-4 gap-3">
      <div>
        <h1 class="h2 mb-1">{{ t('dashboard.title') }}</h1>
        <p class="text-secondary mb-0">{{ t('dashboard.subtitle') }}</p>
      </div>
      <div class="d-flex gap-2">
        <button @click="fetchData" class="btn btn-glass btn-sm" :title="t('dashboard.refresh')">
          <i class="fa-solid fa-rotate"></i> {{ t('dashboard.refresh') }}
        </button>
      </div>
    </div>

    <!-- Empty State Alert -->
    <div v-if="isEmpty" class="alert glass-card border-warning border-opacity-25 p-4 mb-4 text-center">
      <i class="fa-solid fa-triangle-exclamation fa-2x text-warning mb-3"></i>
      <h4>{{ t('dashboard.noDataTitle') }}</h4>
      <p class="text-secondary max-width-500 mx-auto mb-0">
        {{ t('dashboard.noDataMessage') }}
      </p>
    </div>

    <!-- 1. Summary Cards Grid -->
    <div class="row g-3 mb-4">
      <!-- Capital Money -->
      <div class="col-6 col-md-4 col-xl-2.4">
        <div class="glass-card p-3 h-100">
          <div class="text-secondary small fw-medium mb-2">{{ t('dashboard.capitalMoney') }}</div>
          <div class="h4 mb-0 text-white fw-bold outfit-font text-truncate">
            {{ formatCurrency(metrics.capital) }}
          </div>
          <div class="text-secondary small fw-semibold mt-1">{{ t('dashboard.startingPool') }}</div>
        </div>
      </div>

      <!-- Total Remaining -->
      <div class="col-6 col-md-4 col-xl-2.4">
        <div class="glass-card p-3 h-100 border-start border-success border-3">
          <div class="text-secondary small fw-medium mb-2">{{ t('dashboard.totalRemaining') }}</div>
          <div class="h4 mb-0 text-success fw-bold outfit-font text-truncate">
            {{ formatCurrency(metrics.total_remaining) }}
          </div>
          <div class="text-secondary small fw-semibold mt-1">{{ t('dashboard.sumOfAccounts') }}</div>
        </div>
      </div>

      <!-- Total Usage -->
      <div class="col-6 col-md-4 col-xl-2.4">
        <div class="glass-card p-3 h-100 border-start border-warning border-3">
          <div class="text-secondary small fw-medium mb-2">{{ t('dashboard.totalUsage') }}</div>
          <div class="h4 mb-0 text-warning fw-bold outfit-font text-truncate">
            {{ formatCurrency(metrics.total_usage) }}
          </div>
          <div class="text-secondary small fw-semibold mt-1">{{ t('dashboard.capitalMinusRemaining') }}</div>
        </div>
      </div>

      <!-- Total Debt -->
      <div class="col-6 col-md-6 col-xl-2.4">
        <div class="glass-card p-3 h-100 border-start border-danger border-3">
          <div class="text-secondary small fw-medium mb-2">{{ t('dashboard.totalDebt') }}</div>
          <div class="h4 mb-0 text-danger fw-bold outfit-font text-truncate">
            {{ formatCurrency(metrics.total_debt) }}
          </div>
          <div class="text-secondary small fw-semibold mt-1">{{ t('dashboard.sumOfLiabilities') }}</div>
        </div>
      </div>

      <!-- Net Worth -->
      <div class="col-12 col-md-6 col-xl-2.4">
        <div class="glass-card p-3 h-100" style="background: var(--grad-card)">
          <div class="text-secondary small fw-medium mb-2">{{ t('dashboard.netWorth') }}</div>
          <div class="h4 mb-0 text-white fw-bold outfit-font text-truncate">
            {{ formatCurrency(metrics.net_worth) }}
          </div>
          <div class="text-secondary small fw-semibold mt-1">{{ t('dashboard.remainingMinusDebt') }}</div>
        </div>
      </div>
    </div>

    <!-- 2. Mid Section: Credit Card Representation & Donut Chart -->
    <div class="row g-4 mb-4">

      <!-- Left: Wallet Card Visualizer -->
      <div class="col-12 col-lg-6">
        <div class="glass-card p-4 h-100 d-flex flex-column justify-content-between">
          <h5 class="mb-3 text-secondary">{{ t('dashboard.activeWalletCard') }}</h5>

          <!-- Debit Card representation -->
          <div class="gradient-card p-4 text-white d-flex flex-column justify-content-between mb-3" style="aspect-ratio: 1.6; max-height: 250px;">
            <div class="d-flex justify-content-between align-items-start">
              <div>
                <i class="fa-solid fa-cube fa-xl me-2 text-white"></i>
                <span class="fw-bold tracking-wide outfit-font">VOL {{ t('dashboard.premium') }}</span>
              </div>
              <i class="fa-solid fa-wifi fa-rotate-90"></i>
            </div>

            <div class="my-3">
              <span class="text-white text-opacity-75 small">{{ t('dashboard.totalBalance') }}</span>
              <div class="h2 outfit-font fw-bold mb-0">{{ formatCurrency(metrics.total_remaining) }}</div>
            </div>

            <div class="d-flex justify-content-between align-items-end mt-2">
              <div>
                <div class="text-white text-opacity-50" style="font-size: 9px; text-transform: uppercase;">{{ t('dashboard.cardHolder') }}</div>
                <div class="small fw-semibold outfit-font">{{ username }}</div>
              </div>
              <div class="d-flex gap-1">
                <div class="rounded-circle bg-white bg-opacity-25" style="width: 28px; height: 28px; margin-right: -10px;"></div>
                <div class="rounded-circle bg-white bg-opacity-40" style="width: 28px; height: 28px;"></div>
              </div>
            </div>
          </div>

          <!-- Quick Actions Grid -->
          <div class="row g-2">
            <div class="col-4">
              <router-link to="/transactions" class="btn btn-glass w-100 py-2 text-center small text-decoration-none">
                <i class="fa-solid fa-plus d-block mb-1 text-success"></i> {{ t('dashboard.addIncome') }}
              </router-link>
            </div>
            <div class="col-4">
              <router-link to="/transactions" class="btn btn-glass w-100 py-2 text-center small text-decoration-none">
                <i class="fa-solid fa-minus d-block mb-1 text-danger"></i> {{ t('dashboard.addExpense') }}
              </router-link>
            </div>
            <div class="col-4">
              <router-link to="/transactions" class="btn btn-glass w-100 py-2 text-center small text-decoration-none">
                <i class="fa-solid fa-shuffle d-block mb-1 text-warning"></i> {{ t('dashboard.transfer') }}
              </router-link>
            </div>
          </div>
        </div>
      </div>

      <!-- Right: Asset Distribution Ring (Chart.js) -->
      <div class="col-12 col-lg-6">
        <div class="glass-card p-4 h-100">
          <h5 class="mb-3 text-secondary">{{ t('dashboard.assetDistribution') }}</h5>

          <div class="row align-items-center">
            <!-- Donut canvas wrapper -->
            <div class="col-12 col-sm-6 mb-3 mb-sm-0">
              <div class="chart-container-relative">
                <canvas ref="donutCanvas" id="donutChart"></canvas>
                <!-- Text inside the donut -->
                <div class="chart-center-text">
                  <div class="label">{{ t('dashboard.totalBalance') }}</div>
                  <div class="value outfit-font">{{ formatShortCurrency(metrics.total_remaining) }}</div>
                  <div class="subtext">{{ t('dashboard.allAccounts') }}</div>
                </div>
              </div>
            </div>

            <!-- List of accounts with color indicators -->
            <div class="col-12 col-sm-6">
              <div class="d-flex flex-column gap-3">
                <div v-for="acc in accountsList" :key="acc.id" class="d-flex align-items-center justify-content-between p-2 rounded bg-white bg-opacity-5">
                  <div class="d-flex align-items-center gap-2">
                    <span class="d-inline-block rounded-circle" :style="{ width: '12px', height: '12px', backgroundColor: getAccountColor(acc.name, acc.type) }"></span>
                    <span class="small fw-medium text-truncate" style="max-width: 110px;">{{ acc.name }}</span>
                  </div>
                  <div class="text-end">
                    <div class="small fw-bold">{{ formatCurrency(acc.balance) }}</div>
                    <div class="text-secondary" style="font-size: 10px;">{{ getAccountPercentage(acc.balance) }}%</div>
                  </div>
                </div>
                <div v-if="accountsList.length === 0" class="text-center text-muted small py-4">
                  {{ t('dashboard.noAccountsRegistered') }}
                </div>
              </div>
            </div>
          </div>

        </div>
      </div>

    </div>

    <!-- 3. Bottom Section: Recent Transactions & Due Liabilities -->
    <div class="row g-4">
      <!-- Left: Recent Transactions (History) -->
      <div class="col-12 col-lg-8">
        <div class="glass-card p-4 h-100">
          <div class="d-flex justify-content-between align-items-center mb-3">
            <h5 class="mb-0 text-secondary">{{ t('dashboard.transactionHistory') }}</h5>
            <router-link to="/transactions" class="btn btn-link text-white text-decoration-none small p-0">{{ t('dashboard.seeAll') }}</router-link>
          </div>

          <div class="table-responsive">
            <table class="table table-borderless text-white mb-0 align-middle">
              <tbody>
                <tr v-for="tx in recentTransactions" :key="tx.id" class="border-bottom border-white border-opacity-5">
                  <!-- Icon -->
                  <td style="width: 45px; padding-left: 0;">
                    <div class="rounded-circle d-flex align-items-center justify-content-center text-white"
                         :style="{ width: '36px', height: '36px', backgroundColor: tx.type === 'transfer' ? '#f39c12' : (tx.category_color || '#95a5a6') }">
                      <i class="fa-solid" :class="tx.type === 'transfer' ? 'fa-arrow-right-arrow-left' : (tx.category_icon || 'fa-question')"></i>
                    </div>
                  </td>

                  <!-- Title & Description -->
                  <td>
                    <div class="fw-bold">{{ tx.type === 'transfer' ? t('dashboard.transfer') : (tx.category_name || t('dashboard.uncategorized')) }}</div>
                    <div class="text-secondary small text-truncate" style="max-width: 250px;">{{ tx.description || t('dashboard.noDescription') }}</div>
                  </td>

                  <!-- Accounts details -->
                  <td class="d-none d-sm-table-cell">
                    <span v-if="tx.type === 'income'" class="badge badge-kplus">{{ t('dashboard.to') }}: {{ tx.account_name }}</span>
                    <span v-else-if="tx.type === 'expense'" class="badge badge-other">{{ t('dashboard.from') }}: {{ tx.account_name }}</span>
                    <span v-else class="badge badge-scb">{{ tx.account_name }} <i class="fa-solid fa-arrow-right px-1"></i> {{ tx.to_account_name }}</span>
                  </td>

                  <!-- Date -->
                  <td class="text-secondary small text-end">{{ formatDate(tx.date) }}</td>

                  <!-- Amount -->
                  <td class="text-end fw-bold" :class="tx.type === 'income' ? 'text-success' : (tx.type === 'expense' ? 'text-danger' : 'text-warning')">
                    {{ tx.type === 'income' ? '+' : (tx.type === 'expense' ? '-' : '') }} {{ formatCurrency(tx.amount) }}
                  </td>
                </tr>
                <tr v-if="recentTransactions.length === 0">
                  <td colspan="5" class="text-center text-muted py-5">{{ t('dashboard.noTransactionsRecorded') }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- Right: Upcoming Liabilities (Due List) -->
      <div class="col-12 col-lg-4">
        <div class="glass-card p-4 h-100">
          <div class="d-flex justify-content-between align-items-center mb-3">
            <h5 class="mb-0 text-secondary">{{ t('dashboard.dueLiabilities') }}</h5>
            <router-link to="/liabilities" class="btn btn-link text-white text-decoration-none small p-0">{{ t('dashboard.manage') }}</router-link>
          </div>

          <div class="d-flex flex-column gap-3">
            <div v-for="lia in liabilitiesList" :key="lia.id" class="p-3 rounded border-start border-danger border-3 bg-white bg-opacity-5">
              <div class="d-flex justify-content-between align-items-start mb-2">
                <div class="fw-bold">{{ lia.name }}</div>
                <div class="text-danger fw-bold outfit-font">{{ formatCurrency(lia.amount) }}</div>
              </div>
              <div class="d-flex justify-content-between text-secondary small">
                <span>{{ t('dashboard.dueDate') }}: {{ formatDate(lia.due_date) }}</span>
                <span class="text-truncate" style="max-width: 140px;" :title="lia.notes">{{ lia.notes || t('dashboard.noNotes') }}</span>
              </div>
            </div>

            <div v-if="liabilitiesList.length === 0" class="text-center text-muted py-5">
              <i class="fa-solid fa-circle-check fa-2x text-success mb-2"></i>
              <p class="small mb-0">{{ t('dashboard.allDebtsClear') }}</p>
            </div>
          </div>
        </div>
      </div>

    </div>

  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { useI18n } from 'vue-i18n'
import Chart from 'chart.js/auto'
import store from '../store.js'
import { formatCurrency, formatShortCurrency } from '../currency.js'

export default {
  name: 'Dashboard',
  setup() {
    const { t } = useI18n()
    const metrics = ref({
      capital: 0,
      total_remaining: 0,
      total_usage: 0,
      total_debt: 0,
      net_worth: 0
    })

    const accountsList = ref([])
    const liabilitiesList = ref([])
    const recentTransactions = ref([])

    let chartInstance = null
    const donutCanvas = ref(null)

    const username = computed(() => store.state.user ? store.state.user.username : 'Guest')

    const isEmpty = computed(() => {
      return accountsList.value.length === 0 &&
             liabilitiesList.value.length === 0 &&
             recentTransactions.value.length === 0
    })

    const formatDate = (dateStr) => {
      if (!dateStr) return ''
      const options = { month: 'short', day: 'numeric', year: 'numeric' }
      return new Date(dateStr).toLocaleDateString('en-US', options)
    }

    const getAccountColor = (name, type) => {
      const lowerName = name.toLowerCase()
      if (lowerName.includes('k plus') || lowerName.includes('kbank')) return '#2ecc71'
      if (lowerName.includes('scb')) return '#9b59b6'
      if (lowerName.includes('bangkok') || lowerName.includes('bbl')) return '#1e3799'
      if (lowerName.includes('cash')) return '#f1c40f'

      // Fallback by type
      if (type.toLowerCase() === 'cash') return '#f1c40f'
      return '#7f8c8d'
    }

    const getAccountPercentage = (balance) => {
      if (metrics.value.total_remaining === 0) return 0
      return Math.round((balance / metrics.value.total_remaining) * 100)
    }

    const fetchData = async () => {
      try {
        const data = await store.apiRequest('/api/dashboard')
        metrics.value = data.metrics
        accountsList.value = data.accounts
        liabilitiesList.value = data.liabilities
        recentTransactions.value = data.recent_transactions

        // Render chart on next DOM cycle
        nextTick(() => {
          renderDonutChart()
        })
      } catch (err) {
        console.error('Failed to fetch dashboard data:', err)
      }
    }

    const renderDonutChart = () => {
      if (chartInstance) {
        chartInstance.destroy()
      }

      if (!donutCanvas.value) return

      const ctx = donutCanvas.value.getContext('2d')

      // Calculate labels, values, and colors from active accounts
      const labels = accountsList.value.map(a => a.name)
      const data = accountsList.value.map(a => a.balance)
      const colors = accountsList.value.map(a => getAccountColor(a.name, a.type))

      // If empty, display a placeholder ring
      const finalLabels = labels.length > 0 ? labels : ['No Accounts']
      const finalData = data.length > 0 ? data : [1]
      const finalColors = colors.length > 0 ? colors : ['rgba(255, 255, 255, 0.15)']

      chartInstance = new Chart(ctx, {
        type: 'doughnut',
        data: {
          labels: finalLabels,
          datasets: [{
            data: finalData,
            backgroundColor: finalColors,
            borderColor: 'rgba(0, 0, 0, 0.1)',
            borderWidth: 2,
            cutout: '72%',
            hoverOffset: 4
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: {
              display: false // We use our custom list HTML legend instead
            },
            tooltip: {
              enabled: data.length > 0, // Disable tooltip if placeholder
              callbacks: {
                label: function(context) {
                  return ` ${context.label}: ${formatCurrency(context.raw)}`
                }
              }
            }
          }
        }
      })
    }

    onMounted(() => {
      fetchData()
    })

    onUnmounted(() => {
      if (chartInstance) {
        chartInstance.destroy()
      }
    })

    return {
      t,
      metrics,
      accountsList,
      liabilitiesList,
      recentTransactions,
      donutCanvas,
      username,
      isEmpty,
      formatCurrency,
      formatShortCurrency,
      formatDate,
      getAccountColor,
      getAccountPercentage,
      fetchData
    }
  }
}
</script>
