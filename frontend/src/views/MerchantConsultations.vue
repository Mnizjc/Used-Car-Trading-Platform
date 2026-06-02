<template>
  <div style="max-width:980px;">
    <h2 style="margin-bottom:12px;">用户咨询管理（商家端）</h2>

    <div style="margin-bottom:12px;color:var(--muted);font-size:13px;">
      选择车辆查看咨询记录，并可回复用户，更新咨询状态为“已回复”。（MVP：对接后端咨询接口）
    </div>

    <div v-if="loading">加载中...</div>
    <div v-else-if="error" style="color:#c00;margin-bottom:12px;">{{ error }}</div>
    <div v-else>
      <div style="display:flex;gap:12px;align-items:flex-end;flex-wrap:wrap;margin-bottom:12px;">
        <label style="flex:1;min-width:260px;">
          选择车辆
          <select
            v-model="selectedVehicleId"
            @change="load"
            style="width:100%;padding:10px;border:1px solid var(--line);border-radius:10px;"
          >
            <option :value="null">全部车辆</option>
            <option v-for="v in vehicles" :key="v.id" :value="v.id">{{ v.title }}</option>
          </select>
        </label>
      </div>

      <div v-if="items.length === 0" class="muted-box">暂无咨询记录</div>

      <div style="display:flex;flex-direction:column;gap:12px;" v-else>
        <div v-for="c in items" :key="c.id" style="border:1px solid #eee;border-radius:12px;padding:12px;background:#fff;">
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
                <div style="font-weight:900;">车辆：{{ c.vehicle_title || `车辆#${c.vehicle_id}` }}</div>
                <div style="font-size:12px;color:#6b7280;margin-top:4px;">车辆ID：{{ c.vehicle_id }}</div>
              </div>
            </div>
            <div style="color:#666;font-size:13px;">状态：{{ c.status }}</div>
          </div>

          <div style="margin-top:8px;color:#374151;font-size:13px;line-height:1.7;">
            用户：{{ c.user_username }}<br />
            咨询内容：{{ c.message }}
          </div>

          <div v-if="c.reply_message" style="margin-top:10px;color:#6b7280;font-size:13px;line-height:1.7;">
            商家回复：{{ c.reply_message }}
          </div>

          <div v-if="c.status === 'UNREAD'" style="margin-top:12px;">
            <textarea v-model="replyMap[c.id]" placeholder="输入回复内容" style="width:100%;height:110px;padding:10px;border:1px solid var(--line);border-radius:10px;"></textarea>
            <div style="margin-top:10px;display:flex;gap:10px;flex-wrap:wrap;">
              <button class="btn-primary" @click="doReply(c.id)" :disabled="!replyMap[c.id] || !replyMap[c.id].trim()">提交回复</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from "vue";
import { useRoute } from "vue-router";
import { listMerchantConsultations, listMyVehicles, replyConsultation } from "../api";

const props = defineProps({ user: Object });

const route = useRoute();
const loading = ref(false);
const error = ref("");

const vehicles = ref([]);
const selectedVehicleId = ref(null);

const items = ref([]);
const replyMap = reactive({});

async function loadVehicles() {
  const data = await listMyVehicles();
  vehicles.value = data.items || [];
}

async function load() {
  error.value = "";
  if (!props.user) {
    error.value = "请先登录";
    return;
  }
  loading.value = true;
  try {
    const data = await listMerchantConsultations({ vehicleId: selectedVehicleId.value });
    items.value = data.items || [];
    // init reply boxes
    for (const c of items.value) {
      if (!replyMap[c.id]) replyMap[c.id] = "";
    }
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "加载失败";
  } finally {
    loading.value = false;
  }
}

async function doReply(id) {
  const replyMessage = replyMap[id] || "";
  try {
    await replyConsultation({ consultationId: id, replyMessage });
    await load();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "回复失败";
  }
}

onMounted(async () => {
  await loadVehicles();
  const qVid = route.query.vehicleId;
  if (qVid) selectedVehicleId.value = Number(qVid) || null;
  await load();
});
</script>

