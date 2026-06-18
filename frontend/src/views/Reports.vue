<template>
  <div class="container-fluid animate-fade-in">
    <!-- Header -->
    <div class="d-flex flex-wrap justify-content-between align-items-center mb-4 gap-3">
      <div>
        <h1 class="h2 mb-1">{{ t('reports.title') }}</h1>
        <p class="text-secondary mb-0">{{ t('reports.subtitle') }}</p>
      </div>

      <!-- Filters Form -->
      <form @submit.prevent="fetchReportsData" class="d-flex gap-2 align-items-center bg-white bg-opacity-5 p-2 rounded-3 border border-white border-opacity-10">
        <div>
          <select v-model="filters.month" class="form-select form-select-sm bg-dark text-white border-secondary">
            <option v-for="(name, index) in monthNames" :key="index" :value="index + 1">{{ name }}</option>
          </select>
        </div>
        <div>
          <select v-model="filters.year" class="form-select form-select-sm bg-dark text-white border-secondary">
            <option v-for="y in availableYears" :key="y" :value="y">{{ y }}</option>
          </select>
        </div>
        <button type="submit" class="btn btn-premium-grad btn-sm py-1.5 px-3">
          <i class="fa-solid fa-filter small"></i> {{ t('reports.apply') }}
        </button>
      </form>
    </div>

    <!-- Monthly Summary KPIs -->
    <div class="row g-3 mb-4">
      <div class="col-12 col-md-4">
        <div class="glass-card p-3 d-flex align-items-center gap-3">
          <div class="rounded-circle bg-success bg-opacity-10 p-3 text-success">
            <i class="fa-solid fa-arrow-trend-up fa-xl"></i>
          </div>
          <div>
            <div class="text-secondary small fw-medium">{{ t('reports.monthlyIncome') }}</div>
            <div class="h4 mb-0 text-success fw-bold outfit-font">{{ formatCurrency(summary.total_income) }}</div>
          </div>
        </div>
      </div>

      <div class="col-12 col-md-4">
        <div class="glass-card p-3 d-flex align-items-center gap-3">
          <div class="rounded-circle bg-danger bg-opacity-10 p-3 text-danger">
            <i class="fa-solid fa-arrow-trend-down fa-xl"></i>
          </div>
          <div>
            <div class="text-secondary small fw-medium">{{ t('reports.monthlyExpenses') }}</div>
            <div class="h4 mb-0 text-danger fw-bold outfit-font">{{ formatCurrency(summary.total_expense) }}</div>
          </div>
        </div>
      </div>

      <div class="col-12 col-md-4">
        <div class="glass-card p-3 d-flex align-items-center gap-3">
          <div class="rounded-circle p-3" :class="summary.net_savings >= 0 ? 'bg-success bg-opacity-10 text-success' : 'bg-danger bg-opacity-10 text-danger'">
            <i class="fa-solid fa-scale-balanced fa-xl"></i>
          </div>
          <div>
            <div class="text-secondary small fw-medium">{{ t('reports.netSavings') }}</div>
            <div class="h4 mb-0 fw-bold outfit-font" :class="summary.net_savings >= 0 ? 'text-success' : 'text-danger'">
              {{ summary.net_savings >= 0 ? '+' : '' }}{{ formatCurrency(summary.net_savings) }}
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Main Charts Section -->
    <div class="row g-4 mb-4">
      <!-- Left: Expense Category Distribution -->
      <div class="col-12 col-lg-5">
        <div class="glass-card p-4 h-100 d-flex flex-column justify-content-between">
          <h5 class="mb-3 text-secondary">{{ t('reports.expenseBreakdown') }}</h5>

          <div class="my-auto position-relative" style="height: 220px;">
            <canvas ref="categoryCanvas" id="categoryChart"></canvas>
          </div>

          <!-- Category List Legend -->
          <div class="mt-4 overflow-y-auto" style="max-height: 180px;">
            <div v-for="cat in expensesByCategory" :key="cat.name" class="d-flex align-items-center justify-content-between py-2 border-bottom border-white border-opacity-5">
              <div class="d-flex align-items-center gap-2">
                <span class="d-inline-block rounded-circle" :style="{ width: '10px', height: '10px', backgroundColor: cat.color }"></span>
                <span class="small">{{ cat.name }}</span>
              </div>
              <div class="text-end small">
                <strong class="me-2">{{ formatCurrency(cat.amount) }}</strong>
                <span class="text-secondary">{{ cat.percentage }}%</span>
              </div>
            </div>
            <div v-if="expensesByCategory.length === 0" class="text-center text-muted py-4 small">
              {{ t('reports.noExpensesThisMonth') }}
            </div>
          </div>
        </div>
      </div>

      <!-- Right: Cash Flow Bar Chart (Income vs Expense) -->
      <div class="col-12 col-lg-7">
        <div class="glass-card p-4 h-100">
          <h5 class="mb-3 text-secondary">{{ t('reports.cashFlow6Months') }}</h5>
          <div style="height: 380px;">
            <canvas ref="cashFlowCanvas" id="cashFlowChart"></canvas>
          </div>
        </div>
      </div>
    </div>

    <!-- Bottom Section: Net Worth Trend -->
    <div class="row mb-4">
      <div class="col-12">
        <div class="glass-card p-4">
          <h5 class="mb-3 text-secondary">{{ t('reports.netWorthProgress6Months') }}</h5>
          <div style="height: 300px;">
            <canvas ref="netWorthCanvas" id="netWorthChart"></canvas>
          </div>
        </div>
      </div>
    </div>

  </div>
</template>

<script>
import { ref, reactive, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { useI18n } from 'vue-i18n'
import Chart from 'chart.js/auto'
import store from '../store.js'
import { formatCurrency } from '../currency.js'

export default {
  name: 'Reports',
  setup() {
    const { t, tm } = useI18n()
    const monthNames = computed(() => tm('reports.months'))

    const currentYear = new Date().getFullYear()
    const availableYears = [currentYear - 2, currentYear - 1, currentYear, currentYear + 1]

    const filters = reactive({
      month: new Date().getMonth() + 1,
      year: currentYear
    })

    const summary = ref({
      total_income: 0.00,
      total_expense: 0.00,
      net_savings: 0.00
    })

    const expensesByCategory = ref([])

    // Canvas Refs
    const categoryCanvas = ref(null)
    const cashFlowCanvas = ref(null)
    const netWorthCanvas = ref(null)

    // Chart Instances
    let categoryChartInstance = null
    let cashFlowChartInstance = null
    let netWorthChartInstance = null

    const fetchReportsData = async () => {
      try {
        const endpoint = `/api/reports?month=${filters.month}&year=${filters.year}`
        const data = await store.apiRequest(endpoint)

        summary.value = data.filtered_month
        expensesByCategory.value = data.expenses_by_category

        nextTick(() => {
          renderCategoryChart()
          renderCashFlowChart(data.cash_flow)
          renderNetWorthChart(data.net_worth_trend)
        })
      } catch (err) {
        console.error('Failed to load reports data:', err)
      }
    }

    // 1. Render Category Breakdown (Doughnut)
    const renderCategoryChart = () => {
      if (categoryChartInstance) categoryChartInstance.destroy()
      if (!categoryCanvas.value) return

      const ctx = categoryCanvas.value.getContext('2d')

      const labels = expensesByCategory.value.map(c => c.name)
      const data = expensesByCategory.value.map(c => c.amount)
      const colors = expensesByCategory.value.map(c => c.color)

      const finalLabels = labels.length > 0 ? labels : ['No Data']
      const finalData = data.length > 0 ? data : [1]
      const finalColors = colors.length > 0 ? colors : ['rgba(255, 255, 255, 0.08)']

      categoryChartInstance = new Chart(ctx, {
        type: 'doughnut',
        data: {
          labels: finalLabels,
          datasets: [{
            data: finalData,
            backgroundColor: finalColors,
            borderColor: '#110f24',
            borderWidth: 2,
            cutout: '68%'
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            tooltip: {
              enabled: data.length > 0,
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

    // 2. Render Cash Flow Chart (Bar Chart)
    const renderCashFlowChart = (cfData) => {
      if (cashFlowChartInstance) cashFlowChartInstance.destroy()
      if (!cashFlowCanvas.value) return

      const ctx = cashFlowCanvas.value.getContext('2d')

      cashFlowChartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
          labels: cfData.labels,
          datasets: [
            {
              label: t('reports.incomeLabel'),
              data: cfData.income,
              backgroundColor: '#10b981',
              borderRadius: 6
            },
            {
              label: t('reports.expensesLabel'),
              data: cfData.expense,
              backgroundColor: '#ef4444',
              borderRadius: 6
            }
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            y: {
              grid: { color: 'rgba(255, 255, 255, 0.05)' },
              ticks: { color: '#9ca3af' }
            },
            x: {
              grid: { display: false },
              ticks: { color: '#9ca3af' }
            }
          },
          plugins: {
            legend: {
              labels: { color: '#f3f4f6', font: { family: 'Inter' } }
            }
          }
        }
      })
    }

    // 3. Render Net Worth Chart (Line Chart with Area Fill)
    const renderNetWorthChart = (nwData) => {
      if (netWorthChartInstance) netWorthChartInstance.destroy()
      if (!netWorthCanvas.value) return

      const ctx = netWorthCanvas.value.getContext('2d')

      // Create glowing linear gradient for fill
      const gradient = ctx.createLinearGradient(0, 0, 0, 260)
      gradient.addColorStop(0, 'rgba(139, 92, 246, 0.4)')
      gradient.addColorStop(1, 'rgba(139, 92, 246, 0.0)')

      netWorthChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
          labels: nwData.labels,
          datasets: [{
            label: t('reports.netWorthLabel'),
            data: nwData.values,
            borderColor: '#8b5cf6',
            borderWidth: 3,
            backgroundColor: gradient,
            fill: true,
            tension: 0.35,
            pointBackgroundColor: '#fff',
            pointBorderColor: '#8b5cf6',
            pointBorderWidth: 2,
            pointRadius: 4,
            pointHoverRadius: 6
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          scales: {
            y: {
              grid: { color: 'rgba(255, 255, 255, 0.05)' },
              ticks: { color: '#9ca3af' }
            },
            x: {
              grid: { display: false },
              ticks: { color: '#9ca3af' }
            }
          },
          plugins: {
            legend: { display: false }
          }
        }
      })
    }

    onMounted(() => {
      fetchReportsData()
    })

    onUnmounted(() => {
      if (categoryChartInstance) categoryChartInstance.destroy()
      if (cashFlowChartInstance) cashFlowChartInstance.destroy()
      if (netWorthChartInstance) netWorthChartInstance.destroy()
    })

    return {
      t,
      monthNames,
      availableYears,
      filters,
      summary,
      expensesByCategory,
      categoryCanvas,
      cashFlowCanvas,
      netWorthCanvas,
      formatCurrency,
      fetchReportsData
    }
  }
}
</script>
