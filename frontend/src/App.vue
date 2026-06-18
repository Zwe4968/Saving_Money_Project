<template>
  <div class="app-container">
    <!-- Navigation shown only if authenticated -->
    <Sidebar v-if="showNavigation" />
    <MobileNav v-if="showNavigation" @toggle-transfer="openTransferModal" />

    <!-- Main Content Area -->
    <main :class="{ 'main-content': showNavigation, 'w-100 min-vh-100 d-flex align-items-center justify-content-center': !showNavigation }">
      <router-view></router-view>
    </main>
  </div>
</template>

<script>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import store from './store.js'
import Sidebar from './components/Sidebar.vue'
import MobileNav from './components/MobileNav.vue'

export default {
  name: 'App',
  components: {
    Sidebar,
    MobileNav
  },
  setup() {
    const route = useRoute()
    
    // Show navigation only for authenticated views (not Login/Register)
    const showNavigation = computed(() => {
      return store.state.isAuthenticated && 
             route.name !== 'Login' && 
             route.name !== 'Register'
    })

    const openTransferModal = () => {
      // Directs to the transactions view to perform operations
      // Or handles an overlay directly (we will direct them to Transactions view with transfer mode pre-selected)
      window.location.href = '/transactions?type=transfer'
    }

    return {
      showNavigation,
      openTransferModal
    }
  }
}
</script>
