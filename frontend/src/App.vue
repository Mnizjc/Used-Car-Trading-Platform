<template>
  <div>
    <header class="site-topbar">
      <div class="site-topbar-inner">
        <div class="brand">
          <span class="brand-logo" aria-hidden="true"></span>
          二手车交易平台<span class="dot">.</span>
        </div>

        <div class="site-search">
          <div class="site-searchbox">
            <input
              v-model="searchKeyword"
              placeholder="输入车型/关键词/车况标签搜索"
              @keyup.enter="onSearch"
            />
            <button @click="onSearch">搜索</button>
          </div>
        </div>

        <div class="site-toplinks">
          <template v-if="user">
            <div class="top-user">
              {{ user.displayName || user.username }}
            </div>
            <router-link class="top-link" v-if="user.role === 'ADMIN'" to="/admin">管理中心</router-link>
            <router-link class="top-link" v-if="user.role === 'USER'" to="/favorites">收藏</router-link>
            <router-link class="top-link" v-if="user.role === 'USER'" to="/transactions">交易</router-link>
            <router-link class="top-link" v-if="user.role === 'USER'" :to="{ path: '/user/notifications', query: { from: 'top' } }">
              通知<span v-if="userNotifCount" style="margin-left:6px;color:#fff;background:#ef4444;border-radius:999px;padding:2px 8px;font-size:12px;">{{ userNotifCount }}</span>
            </router-link>
            <router-link class="top-link" v-if="user.role === 'USER'" to="/user/consultations">我的咨询</router-link>
            <router-link class="top-link" v-if="user.role === 'MERCHANT'" to="/merchant/vehicles">车辆中心</router-link>
            <router-link class="top-link" v-if="user.role === 'MERCHANT'" :to="{ path: '/merchant/notifications', query: { from: 'top' } }">
              通知
              <span v-if="merchantTxNotifCount" style="margin-left:6px;color:#fff;background:#f97316;border-radius:999px;padding:2px 8px;font-size:12px;">交 {{ merchantTxNotifCount }}</span>
              <span v-if="merchantConsultNotifCount" style="margin-left:6px;color:#fff;background:#ef4444;border-radius:999px;padding:2px 8px;font-size:12px;">询 {{ merchantConsultNotifCount }}</span>
            </router-link>
            <router-link class="top-link" v-if="user.role === 'USER'" to="/me">个人中心</router-link>
            <button class="top-link" style="cursor:pointer;border:none;background:transparent;" @click="onLogout">退出登录</button>
          </template>

          <template v-else>
            <router-link class="top-link" to="/login">登录</router-link>
          </template>
        </div>
      </div>
    </header>

    <div class="site-layout">
      <aside v-if="user && showAside" class="site-aside">
        <div class="aside-section">
          <div class="aside-title">网站导航</div>
          <div class="aside-links">
            <router-link class="aside-link" to="/">首页</router-link>
            <router-link class="aside-link" v-if="user && user.role === 'USER'" to="/favorites">车辆收藏</router-link>
            <router-link class="aside-link" v-if="user && (user.role === 'USER' || user.role === 'MERCHANT')" to="/transactions">交易记录</router-link>
            <router-link class="aside-link" v-if="user && user.role === 'USER'" to="/user/notifications">通知消息</router-link>
            <router-link class="aside-link" v-if="user && user.role === 'USER'" to="/user/consultations">我的咨询</router-link>
            <router-link class="aside-link" v-if="user && user.role === 'USER'" to="/me">个人中心</router-link>
          </div>
        </div>

        <div class="aside-section" v-if="user && user.role === 'MERCHANT'">
          <div class="aside-title">商家后台</div>
          <div class="aside-links">
            <router-link class="aside-link" to="/merchant/publish">发布车辆</router-link>
            <router-link class="aside-link" to="/merchant/vehicles">我的车辆</router-link>
            <router-link class="aside-link" to="/merchant/consultations">用户咨询</router-link>
            <router-link class="aside-link" to="/merchant/orders">订单处理</router-link>
            <router-link class="aside-link" to="/merchant/verifications">车况核验</router-link>
          </div>
        </div>

        <div class="aside-section" v-if="user && user.role === 'ADMIN'">
          <div class="aside-title">平台后台（管理员）</div>
          <div class="aside-links">
            <router-link class="aside-link" to="/admin">概览</router-link>
            <router-link class="aside-link" to="/admin/vehicles">车辆审核</router-link>
            <router-link class="aside-link" to="/admin/transactions">交易监控</router-link>
            <router-link class="aside-link" to="/admin/accounts">账号权限</router-link>
          </div>
        </div>
      </aside>

      <main class="site-main">
        <router-view v-slot="{ Component }">
          <component :is="Component" :user="user" />
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { me, logout } from "./api";
import { useRoute, useRouter } from "vue-router";
import { listMerchantConsultations, listMyTransactions } from "./api";

const router = useRouter();
const user = ref(null);
const searchKeyword = ref("");
const route = useRoute();
const showAside = computed(() => route.path !== "/");

const merchantNotifCount = ref(0);
const merchantTxNotifCount = ref(0);
const merchantConsultNotifCount = ref(0);
const userNotifCount = ref(0);
let notifTimer = null;

async function refreshNotifCounts(role) {
  try {
    const txData = await listMyTransactions();
    const list = txData.items || [];
    if (role === "MERCHANT") {
      const consultationData = await listMerchantConsultations();
      const consultations = consultationData.items || [];
      const txCount = list.filter((t) => t.status === "REQUESTED").length;
      const consultCount = consultations.filter((c) => c.status === "UNREAD").length;
      merchantTxNotifCount.value = txCount;
      merchantConsultNotifCount.value = consultCount;
      merchantNotifCount.value = txCount + consultCount;
      userNotifCount.value = 0;
      return;
    }
    if (role === "USER") {
      userNotifCount.value = list.filter((t) => t.status === "PENDING_PAYMENT" || t.status === "PENDING_DELIVERY").length;
      merchantNotifCount.value = 0;
      merchantTxNotifCount.value = 0;
      merchantConsultNotifCount.value = 0;
      return;
    }
    merchantNotifCount.value = 0;
    merchantTxNotifCount.value = 0;
    merchantConsultNotifCount.value = 0;
    userNotifCount.value = 0;
  } catch {
    merchantNotifCount.value = 0;
    merchantTxNotifCount.value = 0;
    merchantConsultNotifCount.value = 0;
    userNotifCount.value = 0;
  }
}

async function loadMe() {
  try {
    const data = await me();
    user.value = data;
    merchantNotifCount.value = 0;
    merchantTxNotifCount.value = 0;
    merchantConsultNotifCount.value = 0;
    userNotifCount.value = 0;
    if (data && (data.role === "MERCHANT" || data.role === "USER")) {
      await refreshNotifCounts(data.role);

      if (!notifTimer) {
        notifTimer = setInterval(async () => {
          try {
            const cur = user.value;
            if (!cur || (cur.role !== "MERCHANT" && cur.role !== "USER")) return;
            await refreshNotifCounts(cur.role);
          } catch {
            merchantNotifCount.value = 0;
            merchantTxNotifCount.value = 0;
            merchantConsultNotifCount.value = 0;
            userNotifCount.value = 0;
          }
        }, 15000);
      }
    } else {
      merchantNotifCount.value = 0;
      merchantTxNotifCount.value = 0;
      merchantConsultNotifCount.value = 0;
      userNotifCount.value = 0;
      if (notifTimer) {
        clearInterval(notifTimer);
        notifTimer = null;
      }
    }
  } catch (e) {
    user.value = null;
    merchantNotifCount.value = 0;
    merchantTxNotifCount.value = 0;
    merchantConsultNotifCount.value = 0;
    userNotifCount.value = 0;
    if (notifTimer) {
      clearInterval(notifTimer);
      notifTimer = null;
    }
  }
}

async function onLogout() {
  if (notifTimer) {
    clearInterval(notifTimer);
    notifTimer = null;
  }
  await logout();
  user.value = null;
  router.push("/login");
}

function onSearch() {
  const kw = (searchKeyword.value || "").trim();
  router.push({ path: "/", query: kw ? { keyword: kw } : {} });
}

onMounted(loadMe);
window.addEventListener("auth-updated", loadMe);
</script>

