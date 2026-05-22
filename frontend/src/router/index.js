import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: '/dashboard'
    },
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/Login.vue')
    },
    {
      path: '/register',
      name: 'register',
      component: () => import('../views/Register.vue')
    },
    {
      path: '/dashboard',
      name: 'dashboard',
      component: () => import('../views/Dashboard.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/books',
      name: 'books',
      component: () => import('../views/Books.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/books/add',
      name: 'book-add',
      component: () => import('../views/BookAdd.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/books/:id/edit',
      name: 'book-edit',
      component: () => import('../views/BookEdit.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/categories',
      name: 'categories',
      component: () => import('../views/Categories.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/categories/add',
      name: 'category-add',
      component: () => import('../views/CategoryAdd.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/categories/:id/edit',
      name: 'category-edit',
      component: () => import('../views/CategoryEdit.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/users',
      name: 'users',
      component: () => import('../views/Users.vue'),
      meta: { requiresAuth: true, requiresAdmin: true }
    },
    {
      path: '/users/:id/edit',
      name: 'user-edit',
      component: () => import('../views/UserEdit.vue'),
      meta: { requiresAuth: true, requiresAdmin: true }
    },
    {
      path: '/profile',
      name: 'profile',
      component: () => import('../views/Profile.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/borrow-records',
      name: 'borrow-records',
      component: () => import('../views/BorrowRecords.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/stats',
      name: 'stats',
      component: () => import('../views/Stats.vue'),
      meta: { requiresAuth: true, requiresStaff: true }
    },
    {
      path: '/test',
      name: 'test',
      component: () => import('../views/TestPage.vue')
    }
  ]
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')

  if (to.meta.requiresAuth && !token) {
    next('/login')
  } else if (to.path === '/login' && token) {
    next('/dashboard')
  } else {
    if (to.meta.requiresAdmin && !isAdmin()) {
      next('/dashboard')
    } else if (to.meta.requiresStaff && !isStaff()) {
      next('/dashboard')
    } else {
      next()
    }
  }
})

function isAdmin() {
  const user = JSON.parse(localStorage.getItem('user') || '{}')
  return user.role === 'admin'
}

function isStaff() {
  const user = JSON.parse(localStorage.getItem('user') || '{}')
  return user.role === 'admin' || user.role === 'staff'
}

export default router