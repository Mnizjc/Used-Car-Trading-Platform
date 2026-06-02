<template>
  <div style="max-width:980px;">
    <h2 style="margin-bottom:12px;">订单处理</h2>

    <div v-if="loading">加载中...</div>
    <div v-else-if="error" style="color:#c00;margin-bottom:12px;">{{ error }}</div>
    <div v-else>
      <div v-if="items.length === 0" style="color:#666;">暂无订单</div>

      <div style="display:flex;flex-direction:column;gap:10px;">
        <div v-for="t in items" :key="t.id" style="border:1px solid #eee;border-radius:10px;padding:12px;">
          <div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;">
            <div style="font-weight:700;">{{ t.vehicle?.title || "车辆" }}</div>
            <div style="color:#666;font-size:13px;">{{ statusText(t.status) }}</div>
          </div>

          <div style="margin-top:6px;color:#666;font-size:13px;">
            交易时间：{{ formatDate(t.requested_at) }} <br />
            应付金额：{{ t.payment?.payable_amount || "0" }} 元
          </div>

          <div style="margin-top:10px;display:flex;gap:10px;flex-wrap:wrap;">
            <button @click="goDetail(t.id)" style="padding:8px 12px;">进入处理</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { listMyTransactions } from "../api";
import { useRouter } from "vue-router";

const props = defineProps({ user: Object });
const router = useRouter();

const loading = ref(false);
const error = ref("");
const items = ref([]);

function formatDate(value) {
  if (!value) return "-";
  const d = new Date(value);
  if (!Number.isFinite(d.getTime())) return value;
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  const hh = String(d.getHours()).padStart(2, "0");
  const mm = String(d.getMinutes()).padStart(2, "0");
  return `${y}-${m}-${day} ${hh}:${mm}`;
}

function statusText(status) {
  if (status === "REQUESTED") return "待接受（商家响应中）";
  if (status === "MERCHANT_REJECTED") return "已拒绝";
  if (status === "PENDING_PAYMENT") return "待付款";
  if (status === "PENDING_DELIVERY") return "待交付确认";
  if (status === "COMPLETED") return "已完成";
  return "已取消";
}

function goDetail(id) {
  router.push(`/transactions/${id}`);
}

async function load() {
  if (!props.user) {
    error.value = "请先登录";
    return;
  }
  loading.value = true;
  error.value = "";
  try {
    const data = await listMyTransactions();
    items.value = data.items || [];
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "加载失败";
  } finally {
    loading.value = false;
  }
}

onMounted(load);
</script>

