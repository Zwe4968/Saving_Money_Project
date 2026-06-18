<template>
  <div class="container-fluid animate-fade-in">
    <!-- Header -->
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h1 class="h2 mb-1">{{ t('liabilities.title') }}</h1>
        <p class="text-secondary mb-0">{{ t('liabilities.subtitle') }}</p>
      </div>
    </div>

    <!-- Total Debt Indicator -->
    <div class="glass-card p-3 mb-4 d-inline-flex align-items-center gap-3">
      <div class="rounded-circle bg-danger bg-opacity-10 p-3 text-danger">
        <i class="fa-solid fa-hand-holding-dollar fa-xl"></i>
      </div>
      <div>
        <div class="text-secondary small fw-medium">{{ t('liabilities.totalOutstandingDebt') }}</div>
        <div class="h3 mb-0 text-danger fw-bold outfit-font">{{ formatCurrency(totalDebt) }}</div>
      </div>
    </div>

    <div class="row g-4">
      <!-- Left: Liabilities List -->
      <div class="col-12 col-lg-7">
        <div class="glass-card p-4">
          <h5 class="mb-3 text-secondary">{{ t('liabilities.myLiabilitiesTimeline') }}</h5>

          <div class="d-flex flex-column gap-3">
            <div
              v-for="lia in liabilities"
              :key="lia.id"
              class="p-3 rounded glass-card glass-card-hover border-start border-3 d-flex justify-content-between align-items-center"
              :class="isOverdue(lia.due_date) ? 'border-danger' : 'border-warning'"
            >
              <div class="d-flex align-items-center gap-3">
                <div class="rounded-circle d-flex align-items-center justify-content-center text-white bg-glass" style="width: 42px; height: 42px;">
                  <i class="fa-solid fa-file-invoice text-danger"></i>
                </div>
                <div>
                  <h6 class="mb-0 fw-bold">{{ lia.name }}</h6>
                  <span class="text-secondary small d-block mb-1">
                    {{ t('liabilities.dueLabel') }}: <strong :class="{ 'text-danger': isOverdue(lia.due_date) }">{{ formatDate(lia.due_date) }}</strong>
                  </span>
                  <span class="text-muted small" style="font-size: 11px;">{{ lia.notes || t('dashboard.noNotes') }}</span>
                </div>
              </div>

              <div class="d-flex align-items-center gap-4">
                <div class="text-end">
                  <div class="h5 mb-0 text-white fw-bold outfit-font">{{ formatCurrency(lia.amount) }}</div>
                  <span class="text-muted small">{{ t('liabilities.outstanding') }}</span>
                </div>

                <div class="d-flex gap-2">
                  <button @click="editLiability(lia)" class="btn btn-glass btn-sm p-2" :title="t('common.edit')">
                    <i class="fa-solid fa-pen text-warning"></i>
                  </button>
                  <button @click="deleteLiability(lia.id)" class="btn btn-glass btn-sm p-2" :title="t('common.delete')">
                    <i class="fa-solid fa-trash text-danger"></i>
                  </button>
                </div>
              </div>
            </div>

            <div v-if="liabilities.length === 0" class="text-center text-muted py-5">
              <i class="fa-solid fa-circle-check fa-2x text-success mb-3"></i>
              <p>{{ t('liabilities.noLiabilities') }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Right: Add/Edit Form -->
      <div class="col-12 col-lg-5">
        <div class="glass-card p-4">
          <h5 class="mb-3 text-secondary">{{ isEditing ? t('liabilities.editLiability') : t('liabilities.addNewLiability') }}</h5>

          <form @submit.prevent="handleSubmit">
            <!-- Name -->
            <div class="mb-3">
              <label class="form-label">{{ t('liabilities.liabilityName') }}</label>
              <input
                v-model="form.name"
                type="text"
                class="form-control"
                :placeholder="t('liabilities.liabilityNamePlaceholder')"
                required
              />
            </div>

            <!-- Amount -->
            <div class="mb-3">
              <label class="form-label">{{ t('liabilities.amount') }} ({{ currencySymbol }})</label>
              <input
                v-model.number="form.amount"
                type="number"
                step="0.01"
                class="form-control"
                placeholder="0.00"
                required
              />
            </div>

            <!-- Due Date -->
            <div class="mb-3">
              <label class="form-label">{{ t('liabilities.dueDate') }}</label>
              <input
                v-model="form.due_date"
                type="date"
                class="form-control"
                required
              />
            </div>

            <!-- Notes -->
            <div class="mb-4">
              <label class="form-label">{{ t('liabilities.notes') }}</label>
              <textarea
                v-model="form.notes"
                class="form-control"
                rows="3"
                :placeholder="t('liabilities.notesPlaceholder')"
              ></textarea>
            </div>

            <div class="d-flex gap-2">
              <button type="submit" class="btn btn-premium-grad flex-grow-1" :disabled="loading">
                <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                <span>{{ isEditing ? t('liabilities.saveChanges') : t('liabilities.recordLiability') }}</span>
              </button>
              <button v-if="isEditing" type="button" @click="resetForm" class="btn btn-glass">
                {{ t('common.cancel') }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { useI18n } from 'vue-i18n'
import store from '../store.js'
import { formatCurrency, getCurrencySymbol } from '../currency.js'

export default {
  name: 'Liabilities',
  setup() {
    const { t } = useI18n()
    const liabilities = ref([])
    const loading = ref(false)
    const isEditing = ref(false)
    const editId = ref(null)
    const currencySymbol = computed(() => getCurrencySymbol())

    const form = reactive({
      name: '',
      amount: 0.00,
      due_date: '',
      notes: ''
    })

    const totalDebt = computed(() => {
      return liabilities.value.reduce((acc, curr) => acc + parseFloat(curr.amount), 0.00)
    })

    const formatDate = (dateStr) => {
      if (!dateStr) return ''
      const options = { month: 'short', day: 'numeric', year: 'numeric' }
      return new Date(dateStr).toLocaleDateString('en-US', options)
    }

    const isOverdue = (dateStr) => {
      if (!dateStr) return false
      const today = new Date()
      today.setHours(0, 0, 0, 0)
      return new Date(dateStr) < today
    }

    const fetchLiabilities = async () => {
      try {
        liabilities.value = await store.apiRequest('/api/liabilities')
      } catch (err) {
        console.error('Failed to load liabilities:', err)
      }
    }

    const editLiability = (lia) => {
      isEditing.value = true
      editId.value = lia.id
      form.name = lia.name
      form.amount = lia.amount
      form.due_date = lia.due_date
      form.notes = lia.notes
    }

    const deleteLiability = async (id) => {
      if (!confirm(t('liabilities.confirmDelete'))) return

      try {
        await store.apiRequest(`/api/liabilities/${id}`, { method: 'DELETE' })
        fetchLiabilities()
      } catch (err) {
        alert(t('liabilities.deleteFailed') + err.message)
      }
    }

    const handleSubmit = async () => {
      loading.value = true
      try {
        if (isEditing.value) {
          await store.apiRequest(`/api/liabilities/${editId.value}`, {
            method: 'PUT',
            body: JSON.stringify(form)
          })
        } else {
          await store.apiRequest('/api/liabilities', {
            method: 'POST',
            body: JSON.stringify(form)
          })
        }
        resetForm()
        fetchLiabilities()
      } catch (err) {
        alert(t('liabilities.operationFailed') + err.message)
      } finally {
        loading.value = false
      }
    }

    const resetForm = () => {
      isEditing.value = false
      editId.value = null
      form.name = ''
      form.amount = 0.00
      form.due_date = ''
      form.notes = ''
    }

    onMounted(() => {
      // Set default date to next week
      const nextWeek = new Date()
      nextWeek.setDate(nextWeek.getDate() + 7)
      form.due_date = nextWeek.toISOString().split('T')[0]

      fetchLiabilities()
    })

    return {
      t,
      liabilities,
      form,
      loading,
      isEditing,
      totalDebt,
      currencySymbol,
      formatCurrency,
      formatDate,
      isOverdue,
      editLiability,
      deleteLiability,
      handleSubmit,
      resetForm
    }
  }
}
</script>
