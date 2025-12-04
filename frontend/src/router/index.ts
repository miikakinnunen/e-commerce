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


const routes = [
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

];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
