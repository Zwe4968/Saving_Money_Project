<template>
  <div class="container-fluid animate-fade-in">
    <!-- Header -->
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h1 class="h2 mb-1">{{ t('transactions.title') }}</h1>
        <p class="text-secondary mb-0">{{ t('transactions.subtitle') }}</p>
      </div>
      <button @click="deleteAllHistory" class="btn btn-glass btn-sm text-danger" :disabled="deletingAll" v-if="transactions.length > 0">
        <span v-if="deletingAll" class="spinner-border spinner-border-sm me-2"></span>
        <i v-else class="fa-solid fa-trash-can me-2"></i>
        <span>{{ t('transactions.deleteAllHistory') }}</span>
      </button>
    </div>

    <div class="row g-4">
      <!-- Left: Past Transactions Feed -->
      <div class="col-12 col-lg-7">
        <div class="glass-card p-4">
          <h5 class="mb-3 text-secondary">{{ t('transactions.history') }}</h5>

          <div class="table-responsive">
            <table class="table table-borderless text-white align-middle mb-0">
              <thead>
                <tr class="border-bottom border-white border-opacity-10 text-secondary">
                  <th>{{ t('transactions.activity') }}</th>
                  <th class="d-none d-md-table-cell">{{ t('transactions.account') }}</th>
                  <th>{{ t('transactions.date') }}</th>
                  <th class="text-end">{{ t('transactions.amount') }}</th>
                  <th class="text-end">{{ t('transactions.actions') }}</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="tx in transactions" :key="tx.id" class="border-bottom border-white border-opacity-5">
                  <!-- Category Icon & Description -->
                  <td>
                    <div class="d-flex align-items-center gap-3">
                      <div class="rounded-circle d-flex align-items-center justify-content-center text-white"
                           :style="{ width: '38px', height: '38px', backgroundColor: tx.type === 'transfer' ? '#f39c12' : (tx.category_color || '#95a5a6') }">
                        <i class="fa-solid" :class="tx.type === 'transfer' ? 'fa-arrow-right-arrow-left' : (tx.category_icon || 'fa-question')"></i>
                      </div>
                      <div>
                        <div class="fw-bold">{{ tx.type === 'transfer' ? t('transactions.transfer') : (tx.category_name || t('transactions.uncategorized')) }}</div>
                        <div class="text-secondary small text-truncate" style="max-width: 160px;" :title="tx.description">{{ tx.description || t('transactions.noDescription') }}</div>
                      </div>
                    </div>
                  </td>

                  <!-- Account involved -->
                  <td class="d-none d-md-table-cell">
                    <span v-if="tx.type === 'income'" class="badge badge-kplus">{{ t('transactions.to') }}: {{ tx.account_name }}</span>
                    <span v-else-if="tx.type === 'expense'" class="badge badge-other">{{ t('transactions.from') }}: {{ tx.account_name }}</span>
                    <span v-else class="badge badge-scb">{{ tx.account_name }} <i class="fa-solid fa-arrow-right px-1"></i> {{ tx.to_account_name }}</span>
                  </td>

                  <!-- Date -->
                  <td class="small">{{ formatDate(tx.date) }}</td>

                  <!-- Amount -->
                  <td class="text-end fw-bold outfit-font" :class="tx.type === 'income' ? 'text-success' : (tx.type === 'expense' ? 'text-danger' : 'text-warning')">
                    {{ tx.type === 'income' ? '+' : (tx.type === 'expense' ? '-' : '') }} {{ formatCurrency(tx.amount) }}
                  </td>

                  <!-- Edit / Delete -->
                  <td class="text-end">
                    <div class="d-inline-flex gap-2">
                      <button @click="editTransaction(tx)" class="btn btn-glass btn-sm p-1" :title="t('common.edit')">
                        <i class="fa-solid fa-pen text-warning" style="font-size: 12px;"></i>
                      </button>
                      <button @click="deleteTransaction(tx.id)" class="btn btn-glass btn-sm p-1" :title="t('common.delete')">
                        <i class="fa-solid fa-trash text-danger" style="font-size: 12px;"></i>
                      </button>
                    </div>
                  </td>
                </tr>
                <tr v-if="transactions.length === 0">
                  <td colspan="5" class="text-center text-muted py-5">
                    <i class="fa-solid fa-money-bill-transfer fa-2x mb-3"></i>
                    <p>{{ t('transactions.noTransactions') }}</p>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- Right: Record Form -->
      <div class="col-12 col-lg-5">
        <div class="glass-card p-4">
          <h5 class="mb-3 text-secondary">{{ isEditing ? t('transactions.editTransaction') : t('transactions.recordTransaction') }}</h5>

          <form @submit.prevent="handleSubmit">

            <!-- Type (Income, Expense, Transfer) -->
            <div class="mb-3">
              <label class="form-label">{{ t('transactions.transactionType') }}</label>
              <div class="btn-group w-100" role="group">
                <input
                  type="radio"
                  class="btn-check"
                  name="txtype"
                  id="tx_expense"
                  value="expense"
                  v-model="form.type"
                  @change="handleTypeChange"
                />
                <label class="btn btn-outline-danger" for="tx_expense">{{ t('transactions.expense') }}</label>

                <input
                  type="radio"
                  class="btn-check"
                  name="txtype"
                  id="tx_income"
                  value="income"
                  v-model="form.type"
                  @change="handleTypeChange"
                />
                <label class="btn btn-outline-success" for="tx_income">{{ t('transactions.income') }}</label>

                <input
                  type="radio"
                  class="btn-check"
                  name="txtype"
                  id="tx_transfer"
                  value="transfer"
                  v-model="form.type"
                  @change="handleTypeChange"
                />
                <label class="btn btn-outline-warning" for="tx_transfer">{{ t('transactions.transferType') }}</label>
              </div>
            </div>

            <!-- Date -->
            <div class="mb-3">
              <label class="form-label">{{ t('transactions.date') }}</label>
              <input v-model="form.date" type="date" class="form-control" required />
            </div>

            <!-- Amount -->
            <div class="mb-3">
              <label class="form-label">{{ t('transactions.amount') }} ({{ currencySymbol }})</label>
              <input
                v-model.number="form.amount"
                type="number"
                step="0.01"
                min="0.01"
                class="form-control"
                placeholder="0.00"
                required
              />
            </div>

            <!-- Source Account (From) -->
            <div class="mb-3" v-if="form.type !== 'income'">
              <label class="form-label">{{ t('transactions.sourceAccount') }}</label>
              <select v-model="form.account_id" class="form-select" required>
                <option value="" disabled>{{ t('transactions.selectSourceAccount') }}</option>
                <option v-for="acc in accounts" :key="acc.id" :value="acc.id">{{ acc.name }} ({{ formatCurrency(acc.balance) }})</option>
              </select>
            </div>

            <!-- Destination Account (To) -->
            <div class="mb-3" v-if="form.type !== 'expense'">
              <label class="form-label">{{ form.type === 'transfer' ? t('transactions.destinationAccount') : t('transactions.accountDestination') }}</label>
              <select v-model="form.to_account_id" class="form-select" :required="form.type === 'transfer' || form.type === 'income'">
                <option value="" disabled>{{ t('transactions.selectDestinationAccount') }}</option>
                <!-- If income, we bind it to account_id in final model submission, else bind to to_account_id -->
                <option v-for="acc in accounts" :key="acc.id" :value="acc.id">{{ acc.name }} ({{ formatCurrency(acc.balance) }})</option>
              </select>
            </div>

            <!-- Category (Only if NOT Transfer) -->
            <div class="mb-3" v-if="form.type !== 'transfer'">
              <label class="form-label">{{ t('transactions.category') }}</label>
              <select v-model="form.category_id" class="form-select" required>
                <option value="" disabled>{{ t('transactions.selectCategory') }}</option>
                <option v-for="cat in filteredCategories" :key="cat.id" :value="cat.id">{{ cat.name }}</option>
              </select>
            </div>

            <!-- Description -->
            <div class="mb-4">
              <label class="form-label">{{ t('transactions.description') }}</label>
              <input
                v-model="form.description"
                type="text"
                class="form-control"
                :placeholder="t('transactions.descriptionPlaceholder')"
              />
            </div>

            <div class="d-flex gap-2">
              <button type="submit" class="btn btn-premium-grad flex-grow-1" :disabled="loading">
                <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
                <span>{{ isEditing ? t('transactions.saveChanges') : t('transactions.recordTransaction') }}</span>
              </button>
              <button v-if="isEditing" type="button" @click="resetForm" class="btn btn-glass">
                {{ t('transactions.cancel') }}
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
  name: 'Transactions',
  setup() {
    const { t } = useI18n()
    const transactions = ref([])
    const accounts = ref([])
    const categories = ref([])
    const loading = ref(false)
    const deletingAll = ref(false)
    const isEditing = ref(false)
    const editId = ref(null)
    const currencySymbol = computed(() => getCurrencySymbol())

    const form = reactive({
      date: new Date().toISOString().split('T')[0],
      type: 'expense',
      category_id: '',
      amount: 0.00,
      account_id: '',     // Source for expense/transfer, or Destination for income
      to_account_id: '',  // Destination for transfer
      description: ''
    })

    const formatDate = (dateStr) => {
      if (!dateStr) return ''
      const options = { month: 'short', day: 'numeric', year: 'numeric' }
      return new Date(dateStr).toLocaleDateString('en-US', options)
    }

    // Filter categories by selected transaction type
    const filteredCategories = computed(() => {
      return categories.value.filter(cat => cat.type === form.type)
    })

    const fetchTransactions = async () => {
      try {
        transactions.value = await store.apiRequest('/api/transactions')
      } catch (err) {
        console.error('Failed to load transactions:', err)
      }
    }

    const fetchAccounts = async () => {
      try {
        accounts.value = await store.apiRequest('/api/accounts')
      } catch (err) {
        console.error('Failed to load accounts:', err)
      }
    }

    const fetchCategories = async () => {
      try {
        categories.value = await store.apiRequest('/api/transactions/categories')
      } catch (err) {
        console.error('Failed to load categories:', err)
      }
    }

    const handleTypeChange = () => {
      form.category_id = ''
      form.account_id = ''
      form.to_account_id = ''
    }

    const editTransaction = (tx) => {
      isEditing.value = true
      editId.value = tx.id
      form.date = tx.date
      form.type = tx.type
      form.amount = tx.amount
      form.description = tx.description || ''
      form.category_id = tx.category_id || ''

      if (tx.type === 'income') {
        form.to_account_id = tx.account_id || ''
        form.account_id = ''
      } else if (tx.type === 'expense') {
        form.account_id = tx.account_id || ''
        form.to_account_id = ''
      } else {
        form.account_id = tx.account_id || ''
        form.to_account_id = tx.to_account_id || ''
      }
    }

    const deleteTransaction = async (id) => {
      if (!confirm(t('transactions.confirmDeleteOne'))) return

      try {
        await store.apiRequest(`/api/transactions/${id}`, { method: 'DELETE' })
        fetchTransactions()
        fetchAccounts()
      } catch (err) {
        alert(t('transactions.deleteFailed') + err.message)
      }
    }

    const deleteAllHistory = async () => {
      if (!confirm(t('transactions.confirmDeleteAll'))) return

      deletingAll.value = true
      try {
        await store.apiRequest('/api/transactions', { method: 'DELETE' })
        fetchTransactions()
        fetchAccounts()
      } catch (err) {
        alert(t('transactions.deleteAllFailed') + err.message)
      } finally {
        deletingAll.value = false
      }
    }

    const handleSubmit = async () => {
      // Validate transfer requirements
      if (form.type === 'transfer' && form.account_id === form.to_account_id) {
        alert(t('transactions.sourceDestSame'))
        return
      }

      loading.value = true
      try {
        // Map form parameters to match api expected payload
        const payload = {
          date: form.date,
          type: form.type,
          amount: parseFloat(form.amount),
          description: form.description,
          category_id: form.type === 'transfer' ? null : parseInt(form.category_id)
        }

        if (form.type === 'income') {
          // For income, backend expects destination account to be stored in account_id
          payload.account_id = parseInt(form.to_account_id)
          payload.to_account_id = null
        } else if (form.type === 'expense') {
          payload.account_id = parseInt(form.account_id)
          payload.to_account_id = null
        } else if (form.type === 'transfer') {
          payload.account_id = parseInt(form.account_id)
          payload.to_account_id = parseInt(form.to_account_id)
        }

        if (isEditing.value) {
          await store.apiRequest(`/api/transactions/${editId.value}`, {
            method: 'PUT',
            body: JSON.stringify(payload)
          })
        } else {
          await store.apiRequest('/api/transactions', {
            method: 'POST',
            body: JSON.stringify(payload)
          })
        }
        resetForm()
        fetchTransactions()
        fetchAccounts()
      } catch (err) {
        alert(t('transactions.operationFailed') + err.message)
      } finally {
        loading.value = false
      }
    }

    const resetForm = () => {
      isEditing.value = false
      editId.value = null
      form.date = new Date().toISOString().split('T')[0]
      form.type = 'expense'
      form.category_id = ''
      form.amount = 0.00
      form.account_id = ''
      form.to_account_id = ''
      form.description = ''
    }

    onMounted(() => {
      // Check query params for quick action (e.g. transfer preselect)
      const urlParams = new URLSearchParams(window.location.search)
      const typeParam = urlParams.get('type')
      if (typeParam && ['income', 'expense', 'transfer'].includes(typeParam)) {
        form.type = typeParam
      }

      fetchTransactions()
      fetchAccounts()
      fetchCategories()
    })

    return {
      t,
      transactions,
      accounts,
      form,
      loading,
      deletingAll,
      isEditing,
      filteredCategories,
      currencySymbol,
      formatCurrency,
      formatDate,
      handleTypeChange,
      editTransaction,
      deleteTransaction,
      deleteAllHistory,
      handleSubmit,
      resetForm
    }
  }
}
</script>
