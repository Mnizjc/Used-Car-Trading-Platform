<template>
  <div style="max-width:980px;">
    <h2 style="margin-bottom:12px;">待处理通知</h2>

    <div v-if="loading">加载中...</div>
    <div v-else-if="error" style="color:#c00;margin-bottom:12px;">{{ error }}</div>
    <div v-else>
      <div style="color:#666;font-size:13px;margin-bottom:12px;">
        仅展示需要你关注或处理的订单（待支付、待确认、商家拒绝）。
      </div>

      <div v-if="items.length===0" class="muted-box">暂无待处理通知</div>

      <div v-else style="display:flex;flex-direction:column;gap:10px;">
        <div
          v-for="t in items"
          :key="t.id"
          style="border:1px solid #eee;border-radius:10px;padding:12px;background:#fff;"
        >
          <div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;">
            <div style="font-weight:800;">{{ t.vehicle?.title || "车辆" }}</div>
            <div style="color:#666;font-size:13px;">状态：{{ statusText(t.status) }}</div>
          </div>

          <div style="margin-top:6px;color:#666;font-size:13px;line-height:1.7;">
            商家：{{ t.merchant_username || t.merchant_id }}<br />
            应付金额：{{ t.payment?.payable_amount || "0" }} 元<br />
            下单时间：{{ formatDate(t.requested_at) }}
          </div>

          <div style="margin-top:10px;display:flex;gap:10px;flex-wrap:wrap;">
            <button class="btn-primary" @click="goDetail(t.id)">
              {{ t.status === "PENDING_PAYMENT" ? "去支付" : "查看详情" }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from "vue";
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
  if (status === "PENDING_PAYMENT") return "待支付";
  if (status === "PENDING_DELIVERY") return "待确认";
  if (status === "MERCHANT_REJECTED") return "商家已拒绝";
  return status;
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
    const list = data.items || [];
    items.value = list.filter((t) =>
      ["PENDING_PAYMENT", "PENDING_DELIVERY", "MERCHANT_REJECTED"].includes(t.status)
    );
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "加载失败";
  } finally {
    loading.value = false;
  }
}

onMounted(load);
</script>

