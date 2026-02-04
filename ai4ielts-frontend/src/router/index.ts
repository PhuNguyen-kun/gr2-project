import { createRouter, createWebHistory } from 'vue-router';
import ScoringView from '@/views/ScoringView.vue';

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'scoring',
      component: ScoringView,
    },
  ],
});

export default router;
