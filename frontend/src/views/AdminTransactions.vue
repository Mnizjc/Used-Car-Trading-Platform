<template>
  <div style="max-width:980px;">
    <h2 style="margin-bottom:12px;">交易监控（管理员）</h2>

    <div v-if="error" style="color:#c00;margin-bottom:12px;">{{ error }}</div>

    <div style="display:flex;gap:12px;flex-wrap:wrap;align-items:flex-end;margin-bottom:12px;">
      <label style="flex:1;min-width:240px;">
        关键词（车辆/买家/商家）
        <input v-model="filters.keyword" class="input" placeholder="例如：雅阁 / buyer / merchant" />
      </label>
      <label style="min-width:220px;">
        状态
        <select v-model="filters.status" class="input">
          <option value="">全部</option>
          <option value="REQUESTED">REQUESTED</option>
          <option value="PENDING_PAYMENT">PENDING_PAYMENT</option>
          <option value="PENDING_DELIVERY">PENDING_DELIVERY</option>
          <option value="COMPLETED">COMPLETED</option>
          <option value="MERCHANT_REJECTED">MERCHANT_REJECTED</option>
          <option value="CANCELED_BY_USER">CANCELED_BY_USER</option>
          <option value="AUTO_CANCELED_TIMEOUT">AUTO_CANCELED_TIMEOUT</option>
        </select>
      </label>
      <button class="btn-primary" @click="load">查询</button>
    </div>

    <div v-if="loading">加载中...</div>
    <div v-else>
      <table style="width:100%;border-collapse:collapse;">
        <thead>
          <tr>
            <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">交易ID</th>
            <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">车辆</th>
            <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">买家</th>
            <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">商家</th>
            <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">状态</th>
            <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">应付金额</th>
            <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="t in items" :key="t.id">
            <td style="border-bottom:1px solid #f3f3f3;padding:8px;">{{ t.id }}</td>
            <td style="border-bottom:1px solid #f3f3f3;padding:8px;">{{ t.vehicle?.title || "-" }}</td>
            <td style="border-bottom:1px solid #f3f3f3;padding:8px;">{{ t.user_username || t.user_id }}</td>
            <td style="border-bottom:1px solid #f3f3f3;padding:8px;">{{ t.merchant_username || t.merchant_id }}</td>
            <td style="border-bottom:1px solid #f3f3f3;padding:8px;">{{ t.status }}</td>
            <td style="border-bottom:1px solid #f3f3f3;padding:8px;">{{ t.payment?.payable_amount || "0" }}</td>
            <td style="border-bottom:1px solid #f3f3f3;padding:8px;">
              <button class="btn-ghost" style="padding:8px 12px;" @click="openDetail(t.id)">详情</button>
            </td>
          </tr>
        </tbody>
      </table>

      <div v-if="items.length===0" style="margin-top:12px;color:#666;">暂无交易</div>
    </div>

      <div v-if="showDetail" style="position:fixed;inset:0;background:rgba(0,0,0,0.35);display:flex;align-items:center;justify-content:center;z-index:2000;">
      <div style="width:min(860px, 96vw);background:#fff;border-radius:14px;padding:14px;">
        <div style="display:flex;justify-content:space-between;gap:12px;align-items:center;">
          <div style="font-weight:900;">交易详情（ID：{{ detail && detail.id }}）</div>
          <button class="btn-ghost" @click="closeDetail">关闭</button>
        </div>
        <div v-if="detail" style="margin-top:12px;color:#374151;font-size:13px;line-height:1.8;">
          状态：{{ detail.status }}<br />
          车辆：{{ detail.vehicle?.title }}（{{ detail.vehicle?.id }}）<br />
          买家：{{ detail.user_username }}（{{ detail.user_id }}）<br />
          商家：{{ detail.merchant_username }}（{{ detail.merchant_id }}）<br />
          申请时间：{{ formatDate(detail.requested_at) }}<br />
          响应时间：{{ formatDate(detail.responded_at) }}<br />
          支付单号：{{ detail.payment?.payment_no || "-" }}<br />
          已支付：{{ formatDate(detail.payment?.paid_at) }}<br />
          已交付：{{ formatDate(detail.delivery?.delivered_at) }}<br />
          拒绝原因：{{ detail.reject_reason || "-" }}<br />
          金额快照：原价 {{ detail.payment?.vehicle_price_snapshot }}，优惠 {{ detail.payment?.discount_amount }}，应付 {{ detail.payment?.payable_amount }}
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from "vue";
import { adminGetTransactionDetail, adminListTransactions } from "../api";

defineProps({ user: Object });

const loading = ref(false);
const error = ref("");
const items = ref([]);

const filters = reactive({
  keyword: "",
  status: ""
});

const showDetail = ref(false);
const detail = ref(null);

function formatDate(value) {
  if (!value) return "-";
  try {
    const d = new Date(value);
    if (!Number.isFinite(d.getTime())) return value;
    const y = d.getFullYear();
    const m = String(d.getMonth() + 1).padStart(2, "0");
    const day = String(d.getDate()).padStart(2, "0");
    const hh = String(d.getHours()).padStart(2, "0");
    const mm = String(d.getMinutes()).padStart(2, "0");
    return `${y}-${m}-${day} ${hh}:${mm}`;
  } catch {
    return value;
  }
}

async function load() {
  loading.value = true;
  error.value = "";
  try {
    const data = await adminListTransactions({
      keyword: filters.keyword || undefined,
      status: filters.status || undefined
    });
    items.value = data.items || [];
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "加载失败";
  } finally {
    loading.value = false;
  }
}

async function openDetail(id) {
  error.value = "";
  try {
    const data = await adminGetTransactionDetail(id);
    detail.value = data.transaction || null;
    showDetail.value = true;
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "加载详情失败";
  }
}

function closeDetail() {
  showDetail.value = false;
  detail.value = null;
}

onMounted(load);
</script>

