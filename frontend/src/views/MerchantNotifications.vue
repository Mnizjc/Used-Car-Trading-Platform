<template>
  <div style="max-width:980px;">
    <h2 style="margin-bottom:12px;">待确认通知（商家）</h2>

    <div v-if="loading">加载中...</div>
    <div v-else-if="error" style="color:#c00;margin-bottom:12px;">{{ error }}</div>
    <div v-else>
      <div style="color:#666;font-size:13px;margin-bottom:12px;">
        展示待处理交易通知与未回复咨询通知。
      </div>

      <div v-if="items.length===0 && consultItems.length===0" class="muted-box">暂无待处理通知</div>

      <div v-if="items.length" style="margin-bottom:10px;font-weight:700;">交易通知（待处理）</div>
      <div v-if="items.length" style="display:flex;flex-direction:column;gap:10px;margin-bottom:12px;">
        <div
          v-for="t in items"
          :key="t.id"
          style="border:1px solid #eee;border-radius:10px;padding:12px;background:#fff;"
        >
          <div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;">
            <div style="font-weight:800;">{{ t.vehicle?.title || "车辆" }}</div>
            <div style="color:#666;font-size:13px;">状态：{{ t.status }}</div>
          </div>

          <div style="margin-top:6px;color:#666;font-size:13px;line-height:1.7;">
            买家：{{ t.user_id }}<br />
            应付金额：{{ t.payment?.payable_amount || "0" }} 元<br />
            下单时间：{{ formatDate(t.requested_at) }}
          </div>

          <div style="margin-top:10px;display:flex;gap:10px;flex-wrap:wrap;">
            <button class="btn-primary" @click="goDetail(t.id)">确认处理</button>
          </div>
        </div>
      </div>

      <div v-if="consultItems.length" style="margin-bottom:10px;font-weight:700;">咨询通知（待回复）</div>
      <div v-if="consultItems.length" style="display:flex;flex-direction:column;gap:10px;">
        <div
          v-for="c in consultItems"
          :key="`c-${c.id}`"
          style="border:1px solid #eee;border-radius:10px;padding:12px;background:#fff;"
        >
          <div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;">
            <div style="font-weight:800;">{{ c.vehicle_title || "车辆" }}</div>
            <div style="color:#666;font-size:13px;">状态：{{ c.status }}</div>
          </div>

          <div style="margin-top:6px;color:#666;font-size:13px;line-height:1.7;">
            用户：{{ c.user_username || c.user_id }}<br />
            咨询内容：{{ c.message }}<br />
            咨询时间：{{ formatDate(c.created_at) }}
          </div>

          <div style="margin-top:10px;display:flex;gap:10px;flex-wrap:wrap;">
            <button class="btn-primary" @click="goConsult(c.vehicle_id)">去回复</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { listMerchantConsultations, listMyTransactions } from "../api";
import { useRouter } from "vue-router";

const props = defineProps({ user: Object });
const router = useRouter();

const loading = ref(false);
const error = ref("");
const items = ref([]);
const consultItems = ref([]);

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

function goDetail(id) {
  router.push(`/transactions/${id}`);
}

function goConsult(vehicleId) {
  router.push({ path: "/merchant/consultations", query: vehicleId ? { vehicleId: String(vehicleId) } : {} });
}

async function load() {
  if (!props.user) {
    error.value = "请先登录";
    return;
  }
  loading.value = true;
  error.value = "";
  try {
    const [data, consultData] = await Promise.all([
      listMyTransactions(),
      listMerchantConsultations()
    ]);
    const list = data.items || [];
    items.value = list.filter((t) => t.status === "REQUESTED");
    consultItems.value = (consultData.items || []).filter((c) => c.status === "UNREAD");
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "加载失败";
  } finally {
    loading.value = false;
  }
}

onMounted(load);
</script>

