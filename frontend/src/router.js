import { createRouter, createWebHashHistory } from "vue-router";
import Login from "./views/Login.vue";
import VehicleList from "./views/VehicleList.vue";
import VehicleDetail from "./views/VehicleDetail.vue";
import TransactionDetail from "./views/TransactionDetail.vue";
import MyTransactions from "./views/MyTransactions.vue";
import MerchantPublish from "./views/MerchantPublish.vue";
import Favorites from "./views/Favorites.vue";
import UserCenter from "./views/UserCenter.vue";
import MerchantVehicles from "./views/MerchantVehicles.vue";
import MerchantVerifications from "./views/MerchantVerifications.vue";
import MerchantOrders from "./views/MerchantOrders.vue";
import MerchantConsultations from "./views/MerchantConsultations.vue";
import AdminDashboard from "./views/AdminDashboard.vue";
import AdminVehicles from "./views/AdminVehicles.vue";
import AdminTransactions from "./views/AdminTransactions.vue";
import AdminAccounts from "./views/AdminAccounts.vue";
import MerchantNotifications from "./views/MerchantNotifications.vue";
import UserNotifications from "./views/UserNotifications.vue";
import UserConsultations from "./views/UserConsultations.vue";

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: "/", name: "home", component: VehicleList },
    { path: "/login", name: "login", component: Login },
    { path: "/transactions", name: "my-transactions", component: MyTransactions },
    { path: "/favorites", name: "favorites", component: Favorites },
    { path: "/me", name: "me", component: UserCenter },
    { path: "/vehicles/:id", name: "vehicle-detail", component: VehicleDetail },
    { path: "/merchant/publish", name: "merchant-publish", component: MerchantPublish },
    { path: "/merchant/vehicles", name: "merchant-vehicles", component: MerchantVehicles },
    { path: "/merchant/verifications", name: "merchant-verifications", component: MerchantVerifications },
    { path: "/merchant/consultations", name: "merchant-consultations", component: MerchantConsultations },
    { path: "/merchant/orders", name: "merchant-orders", component: MerchantOrders },
    { path: "/merchant/notifications", name: "merchant-notifications", component: MerchantNotifications },
    { path: "/user/notifications", name: "user-notifications", component: UserNotifications },
    { path: "/user/consultations", name: "user-consultations", component: UserConsultations },
    { path: "/admin", name: "admin-dashboard", component: AdminDashboard },
    { path: "/admin/vehicles", name: "admin-vehicles", component: AdminVehicles },
    { path: "/admin/transactions", name: "admin-transactions", component: AdminTransactions },
    { path: "/admin/accounts", name: "admin-accounts", component: AdminAccounts },
    { path: "/transactions/:id", name: "transaction-detail", component: TransactionDetail }
  ]
});

export default router;

