<template>
  <div style="max-width:980px;">
    <h2 style="margin-bottom:12px;">我的咨询</h2>

    <div v-if="loading">加载中...</div>
    <div v-else-if="error" style="color:#c00;margin-bottom:12px;">{{ error }}</div>
    <div v-else>
      <div style="color:#666;font-size:13px;margin-bottom:12px;">
      </div>

      <div v-if="items.length===0" class="muted-box">暂无咨询记录</div>

      <div v-else style="display:flex;flex-direction:column;gap:10px;">
        <div
          v-for="c in items"
          :key="c.id"
          style="border:1px solid #eee;border-radius:10px;padding:12px;background:#fff;"
        >
          <div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;align-items:flex-start;">
            <div style="display:flex;gap:10px;align-items:flex-start;">
              <div
                style="width:90px;height:66px;border-radius:8px;overflow:hidden;border:1px solid #eee;background:#f6f7fb;display:flex;align-items:center;justify-content:center;flex-shrink:0;"
              >
                <img
                  v-if="c.vehicle_images && c.vehicle_images.length"
                  :src="c.vehicle_images[0]"
                  alt="车辆图片"
                  style="width:100%;height:100%;object-fit:cover;"
                />
                <span v-else style="font-size:12px;color:#9ca3af;">暂无图片</span>
              </div>
              <div>
                <div style="font-weight:800;">{{ c.vehicle_title || `车辆#${c.vehicle_id}` }}</div>
                <div style="font-size:12px;color:#6b7280;margin-top:4px;">咨询时间：{{ formatDate(c.created_at) }}</div>
              </div>
            </div>
            <div style="color:#666;font-size:13px;">状态：{{ statusText(c.status) }}</div>
          </div>

          <div style="margin-top:8px;color:#374151;font-size:13px;line-height:1.7;">
            我的咨询：{{ c.message }}
          </div>
          <div
            style="margin-top:8px;font-size:13px;line-height:1.7;"
            :style="{ color: c.reply_message ? '#374151' : '#9ca3af' }"
          >
            商家回复：{{ c.reply_message || "暂未回复" }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from "vue";
import { listUserConsultations } from "../api";

defineProps({ user: Object });

const loading = ref(false);
const error = ref("");
const items = ref([]);

function statusText(status) {
  if (status === "REPLIED") return "已回复";
  if (status === "UNREAD") return "待回复";
  return status || "-";
}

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

async function load() {
  loading.value = true;
  error.value = "";
  try {
    const data = await listUserConsultations();
    items.value = data.items || [];
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "加载失败";
  } finally {
    loading.value = false;
  }
}

onMounted(load);
</script>

