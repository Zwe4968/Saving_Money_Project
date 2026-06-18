<template>
  <div class="container-fluid animate-fade-in">
    <!-- Header -->
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h1 class="h2 mb-1">{{ t('accounts.title') }}</h1>
        <p class="text-secondary mb-0">{{ t('accounts.subtitle') }}</p>
      </div>
    </div>

    <div class="row g-4">
      <!-- Left: Accounts List -->
      <div class="col-12 col-lg-7">
        <div class="glass-card p-4">
          <h5 class="mb-3 text-secondary">{{ t('accounts.myAccounts') }}</h5>

          <div class="d-flex flex-column gap-3">
            <div
              v-for="acc in accounts"
              :key="acc.id"
              class="p-3 rounded glass-card glass-card-hover d-flex justify-content-between align-items-center"
            >
              <div class="d-flex align-items-center gap-3">
                <!-- Color-coded Bank Icon representation -->
                <div class="rounded-circle d-flex align-items-center justify-content-center text-white"
                     :style="{ width: '42px', height: '42px', backgroundColor: getAccountColor(acc.name, acc.type) }">
                  <i class="fa-solid" :class="acc.type === 'Cash' ? 'fa-wallet' : 'fa-building-columns'"></i>
                </div>
                <div>
                  <h6 class="mb-0 fw-bold">{{ acc.name }}</h6>
                  <span class="text-secondary small">{{ acc.type }}</span>
                </div>
              </div>

              <div class="d-flex align-items-center gap-4">
                <div class="text-end">
                  <div class="h5 mb-0 fw-bold outfit-font">{{ formatCurrency(acc.balance) }}</div>
                  <span class="text-muted small">{{ t('accounts.currentBalance') }}</span>
                </div>

                <div class="d-flex gap-2">
                  <button @click="editAccount(acc)" class="btn btn-glass btn-sm p-2" :title="t('common.edit')">
                    <i class="fa-solid fa-pen text-warning"></i>
                  </button>
                  <button @click="deleteAccount(acc.id)" class="btn btn-glass btn-sm p-2" :title="t('common.delete')">
                    <i class="fa-solid fa-trash text-danger"></i>
                  </button>
                </div>
              </div>
            </div>

            <div v-if="accounts.length === 0" class="text-center text-muted py-5">
              <i class="fa-solid fa-building-columns fa-2x mb-3"></i>
              <p>{{ t('accounts.noAccountsYet') }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Right: Add/Edit Account Form -->
      <div class="col-12 col-lg-5">
        <div class="glass-card p-4">
          <h5 class="mb-3 text-secondary">{{ isEditing ? t('accounts.editAccount') : t('accounts.addNewAccount') }}</h5>

          <form @submit.prevent="handleSubmit">
            <!-- Name -->
            <div class="mb-3">
              <label class="form-label">{{ t('accounts.accountName') }}</label>
              <input
                v-model="form.name"
                type="text"
                class="form-control"
                :placeholder="t('accounts.accountNamePlaceholder')"
                required
              />
              <div class="text-muted small mt-1">
                {{ t('accounts.commonBanksHint') }}
              </div>
            </div>

            <!-- Type -->
            <div class="mb-3">
              <label class="form-label">{{ t('accounts.accountType') }}</label>
              <select v-model="form.type" class="form-select">
                <option value="Bank">{{ t('accounts.bankAccount') }}</option>
                <option value="Cash">{{ t('accounts.cash') }}</option>
                <option value="Investment">{{ t('accounts.investment') }}</option>
                <option value="Other">{{ t('accounts.otherCustomAccount') }}</option>
              </select>
            </div>

            <!-- Current Balance -->
            <div class="mb-4">
              <label class="form-label">{{ t('accounts.currentBalanceLabel') }} ({{ currencySymbol }})</label>
              <input
                v-model.number="form.balance"
                type="number"
                step="0.01"
                class="form-control"
                placeholder="0.00"
                required
              />
            </div>

            <div class="d-flex gap-2">
              <button type="submit" class="btn btn-premium-grad flex-grow-1" :disabled="loading">
                <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                <span>{{ isEditing ? t('accounts.saveChanges') : t('accounts.createAccount') }}</span>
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
  name: 'Accounts',
  setup() {
    const { t } = useI18n()
    const accounts = ref([])
    const loading = ref(false)
    const isEditing = ref(false)
    const editId = ref(null)
    const currencySymbol = computed(() => getCurrencySymbol())

    const form = reactive({
      name: '',
      type: 'Bank',
      balance: 0.00
    })

    const getAccountColor = (name, type) => {
      const lowerName = name.toLowerCase()
      if (lowerName.includes('k plus') || lowerName.includes('kbank')) return '#2ecc71'
      if (lowerName.includes('scb')) return '#9b59b6'
      if (lowerName.includes('bangkok') || lowerName.includes('bbl')) return '#1e3799'
      if (lowerName.includes('cash')) return '#f1c40f'
      if (type === 'Cash') return '#f1c40f'
      return '#7f8c8d'
    }

    const fetchAccounts = async () => {
      try {
        accounts.value = await store.apiRequest('/api/accounts')
      } catch (err) {
        console.error('Failed to load accounts:', err)
      }
    }

    const editAccount = (acc) => {
      isEditing.value = true
      editId.value = acc.id
      form.name = acc.name
      form.type = acc.type
      form.balance = acc.balance
    }

    const deleteAccount = async (id) => {
      if (!confirm(t('accounts.confirmDelete'))) return

      try {
        await store.apiRequest(`/api/accounts/${id}`, { method: 'DELETE' })
        fetchAccounts()
      } catch (err) {
        alert(t('accounts.deleteFailed') + err.message)
      }
    }

    const handleSubmit = async () => {
      loading.value = true
      try {
        if (isEditing.value) {
          await store.apiRequest(`/api/accounts/${editId.value}`, {
            method: 'PUT',
            body: JSON.stringify(form)
          })
        } else {
          await store.apiRequest('/api/accounts', {
            method: 'POST',
            body: JSON.stringify(form)
          })
        }
        resetForm()
        fetchAccounts()
      } catch (err) {
        alert(t('accounts.operationFailed') + err.message)
      } finally {
        loading.value = false
      }
    }

    const resetForm = () => {
      isEditing.value = false
      editId.value = null
      form.name = ''
      form.type = 'Bank'
      form.balance = 0.00
    }

    onMounted(() => {
      fetchAccounts()
    })

    return {
      t,
      accounts,
      form,
      loading,
      isEditing,
      currencySymbol,
      formatCurrency,
      getAccountColor,
      editAccount,
      deleteAccount,
      handleSubmit,
      resetForm
    }
  }
}
</script>
