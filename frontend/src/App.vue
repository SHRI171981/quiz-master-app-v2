
<template>
    <div class="wrapper">
      <component :is="navbarComponent" v-if="navbarComponent"/>
    </div>

  <RouterView :key="$route.fullPath" />
  <ToastHost />
</template>

<script setup>
import UserNavBar from '@/components/nav/UserNavBar.vue';
import AdminNavBar from '@/components/nav/AdminNavBar.vue';
import GuestNavBar from '@/components/nav/GuestNavBar.vue';
import ToastHost from '@/components/ToastHost.vue';

import { computed } from 'vue';
import { useRoute } from 'vue-router';

const route = useRoute();

// Re-read the role on every navigation so the top bar updates right after login/logout
const navbarComponent = computed(() => {
  route.fullPath;
  const role = localStorage.getItem('role');
  if (role === 'admin') return AdminNavBar;
  if (role === 'user') return UserNavBar;
  return GuestNavBar; // fallback
});


</script>
