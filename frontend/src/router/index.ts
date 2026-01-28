import { createRouter, createWebHistory } from "vue-router";
import Home from "../views/Home.vue";
import RegisterView from "../views/RegisterView.vue";
import Login from "../views/Login.vue";
import RequestReset from "../views/RequestReset.vue";
import ResetPassword from "../views/ResetPassword.vue";
import Cart from "../views/Cart.vue"
import CheckoutPage from "../views/CheckoutPage.vue";
import OrderConfirmationPage from "../views/OrderConfirmationPage.vue";
import MyOrders from "../views/MyOrders.vue";
import BookDetails from "../components/BookDetails.vue";
import AdminView from "../views/admin/AdminView.vue";
import AdminCategories from "../views/admin/AdminCategories.vue";
import AdminBooks from "../views/admin/AdminBooks.vue";
import AdminOrders from "../views/admin/AdminOrders.vue";
import AdminUsers from "../views/admin/AdminUsers.vue";
import AdminShippingOptions from "../views/admin/AdminShippingOptions.vue";
import AdminReviews from "../views/admin/AdminReviews.vue";
import AdminBookBulkUpload from "../views/admin/AdminBookBulkUpload.vue";
import ProfileView from "../views/ProfileView.vue";
import ContactView from "../views/ContactView.vue";
import AboutView from "../views/AboutView.vue";
import NotFoundView from "../views/NotFoundView.vue";
import EntryHome from "../views/EntryHome.vue";
import MainLayout from "../views/MainLayout.vue";
import { useAuthStore } from "../stores/auth";

const routes = [
  { 
    path: "/",
    component: MainLayout,
    children: [
      { path: "/", name: "Home", component: Home },
      { path: "/register", component: RegisterView },
      { path: "/login", name: "Login", component: Login },
      { path: "/reset-request", name: "RequestReset", component: RequestReset },
      { path: "/reset-confirm", name: "ResetConfirm", component: ResetPassword },
      { path: "/book/:id", name: "BookDetails", component: BookDetails },
      // router/index.ts
      { path: "/cart", name: "cart", component: Cart },
      { path: "/checkout", name: "checkout", component: CheckoutPage },
      { path: "/order-confirmation", name: "OrderConfirmation", component: OrderConfirmationPage },
      { path: "/my-orders", name: "MyOrders", component: MyOrders },
      { path: "/admin", name: "AdminView", component: AdminView, meta: { requiresAdmin: true }},
      { path: "/admin/categories", name: "AdminCategories", component: AdminCategories, meta: { requiresAdmin: true } },
      { path: "/admin/books", name: "AdminBooks", component: AdminBooks, meta: { requiresAdmin: true } },
      { path: "/admin/orders", name: "AdminOrders", component: AdminOrders, meta: { requiresAdmin: true } },
      { path: "/admin/users", name: "AdminUsers", component: AdminUsers, meta: { requiresAdmin: true } },
      { path: "/admin/orders", name: "AdminOrders", component: AdminOrders, meta: { requiresAdmin: true } },
      { path: "/admin/shipping-options", name: "AdminShippingOptions", component: AdminShippingOptions, meta: { requiresAdmin: true } },
      { path: "/admin/reviews", name: "AdminReviews", component: AdminReviews, meta: { requiresAdmin: true }},
      { path: "/admin/bulk-upload", name: "AdminBookBulkUpload", component: AdminBookBulkUpload, meta: { requiresAdmin: true }},
      { path: "/profile", name: "ProfileView", component: ProfileView },
      { path: "/contact", component: ContactView },
      { path: "/about", component: AboutView },
      { path: "/:pathMatch(.*)*", component: NotFoundView },
      //{ path: "/", name: "EntryHome", component: EntryHome}
    ]
  }

];

const router = createRouter({
  history: createWebHistory(),
  routes,
});


router.beforeEach(async (to, from, next) => {

  if (!to.meta.requiresAdmin) {
    next();
  } else {
    const authStore = useAuthStore();

    if (!authStore.initialized) {
      await authStore.initializeAuth();
    }

    const isAdmin = !!authStore.user?.is_superuser;
    if (to.meta.requiresAdmin && !isAdmin) {
      next({ name: "Home" });
    } else {
      next();
    }
  }
});

export default router;
