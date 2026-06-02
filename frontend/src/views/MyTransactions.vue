<template>
  <div>
    <div style="margin-bottom:12px;">
      <h2 style="margin:0;">交易记录查询</h2>
      <div style="color:var(--muted);font-size:13px;margin-top:6px;">
        查看全部交易进度：待付款、待确认、已完成、已取消；展示交易金额、交易时间、车辆信息与交易对方。
      </div>
    </div>

    <div v-if="loading" class="muted-box">加载中...</div>
    <div v-else-if="error" class="muted-box" style="color:#c00;">{{ error }}</div>
    <div v-else>
      <div class="chips" style="margin:0 0 12px 0;">
        <div
          v-for="tab in tabs"
          :key="tab.key"
          :class="['chip', tab.key === activeTab ? 'active' : '']"
          @click="activeTab = tab.key"
        >
          {{ tab.label }}
        </div>
      </div>

      <div v-if="filtered.length === 0" style="color:#666;">暂无交易</div>

      <div class="vehicle-grid">
        <div v-for="t in filtered" :key="t.id" class="vehicle-card">
          <div class="vehicle-card-inner">
            <div class="vehicle-img">交易</div>
            <div class="vehicle-info">
              <div class="vehicle-title" :title="t.vehicle?.title || '车辆'">
                {{ t.vehicle?.title || "车辆" }}
              </div>
              <div class="vehicle-meta">
                状态：{{ statusText(t.status) }}
              </div>
              <div style="margin-top:6px;color:#666;font-size:13px;line-height:1.7;">
                交易时间：{{ formatDate(t.requested_at) }}<br />
                应付金额：{{ t.payment?.payable_amount || "0" }} 元<br />
                对方：{{ t.merchant_username || "商家" }}
              </div>

              <div class="vehicle-actions" style="margin-top:10px;">
                <button class="btn-small" @click="goDetail(t.id)">查看详情</button>
                <button v-if="t.status === 'REQUESTED'" class="btn-small" @click="cancel(t.id)">
                  取消交易
                </button>
                <button v-if="t.status === 'PENDING_PAYMENT'" class="btn-small primary" @click="pay(t.id)">
                  确认支付（模拟）
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import { cancelTransaction, listMyTransactions, payTransaction } from "../api";

const props = defineProps({ user: Object });
const router = useRouter();

const loading = ref(false);
const error = ref("");
const items = ref([]);
const activeTab = ref("ALL");

const activeTabStyle = {
  padding: "8px 12px",
  border: "1px solid #ddd",
  borderRadius: "10px",
  background: "#f5f5f5"
};

const tabs = [
  { key: "ALL", label: "全部" },
  { key: "PENDING_PAYMENT", label: "待付款" },
  { key: "PENDING_DELIVERY", label: "待确认" },
  { key: "COMPLETED", label: "已完成" },
  { key: "CANCELED", label: "已取消" }
];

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
  if (status === "PENDING_PAYMENT") return "待付款";
  if (status === "PENDING_DELIVERY") return "待确认（交付确认中）";
  if (status === "COMPLETED") return "已完成";
  if (status === "REQUESTED") return "申请中（等待商家响应）";
  return "已取消";
}

const filtered = computed(() => {
  const list = items.value || [];
  if (activeTab.value === "ALL") return list;
  if (activeTab.value === "CANCELED") {
    return list.filter(
      (t) =>
        t.status === "CANCELED_BY_USER" ||
        t.status === "AUTO_CANCELED_TIMEOUT" ||
        t.status === "MERCHANT_REJECTED"
    );
  }
  return list.filter((t) => t.status === activeTab.value);
});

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

function goDetail(id) {
  router.push(`/transactions/${id}`);
}

async function cancel(id) {
  try {
    await cancelTransaction(id);
    await load();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "取消失败";
  }
}

async function pay(id) {
  try {
    await payTransaction({ transactionId: id });
    await load();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "支付失败";
  }
}

onMounted(load);
</script>

