<template>
  <div>
    <div style="margin-bottom:12px;">
      <h2 style="margin:0;">车辆收藏/取消收藏</h2>
      <div style="color:var(--muted);font-size:13px;margin-top:6px;">
        一键收藏，随时取消；收藏列表实时同步显示车辆状态与名额。
      </div>
    </div>

    <div v-if="loading" class="muted-box">加载中...</div>
    <div v-else-if="error" class="muted-box" style="color:#c00;">{{ error }}</div>
    <div v-else>
      <div v-if="items.length === 0" class="muted-box">
        暂无收藏，去车辆检索页看看吧。
      </div>

      <div v-else class="vehicle-grid">
        <div v-for="f in items" :key="f.favorite_id" class="vehicle-card">
          <div class="vehicle-card-inner">
            <div class="vehicle-img">车辆</div>
            <div class="vehicle-info">
              <div class="vehicle-title" :title="f.vehicle.title">
                {{ f.vehicle.title }}
              </div>
              <div v-if="f.vehicle.status==='OFFLINE'" style="margin-top:6px;color:#b91c1c;font-weight:900;font-size:12px;">
                已下架
              </div>
              <div class="vehicle-meta">
                商家：{{ f.vehicle.merchant_username || "—" }}｜状态：{{ f.vehicle.status }}
              </div>
              <div style="color:var(--brand);font-weight:900;font-size:16px;margin-top:6px;">
                {{ f.vehicle.price }} 元
              </div>
              <div class="vehicle-meta" style="margin-bottom:10px;">
                里程：{{ f.vehicle.mileage_km }} km｜过户：{{ f.vehicle.transfer_count }} 次
              </div>

              <div class="vehicle-actions">
                <button class="btn-small" @click="view(f.vehicle.id)">详情</button>
                <button class="btn-small primary" @click="trade(f.vehicle.id)" :disabled="!canTrade(f.vehicle)">
                  发起交易
                </button>
                <button v-if="userCanFavorite" class="btn-small" @click="remove(f.vehicle.id)">取消收藏</button>
              </div>
              <div style="margin-top:10px;color:#6b7280;font-size:12px;">
                {{ canTrade(f.vehicle) ? "可交易" : "不可交易" }}
              </div>
              <div class="vehicle-meta" style="margin-top:10px;">
                名额剩余：{{ f.vehicle.trade_quota_remaining }}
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
import { createTransaction, listFavorites, removeFavorite } from "../api";

const props = defineProps({ user: Object });
const router = useRouter();

const loading = ref(false);
const error = ref("");
const items = ref([]);

const canTrade = (v) => {
  return props.user && props.user.role === "USER" && v.status === "APPROVED" && Number(v.trade_quota_remaining) > 0;
};

const userCanFavorite = computed(() => Boolean(props.user && props.user.role === "USER"));

async function load() {
  if (!props.user) {
    error.value = "请先登录";
    return;
  }
  if (!userCanFavorite.value) {
    error.value = "forbidden";
    return;
  }
  loading.value = true;
  error.value = "";
  try {
    const data = await listFavorites();
    items.value = data.items || [];
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "加载失败";
  } finally {
    loading.value = false;
  }
}

async function remove(vehicleId) {
  error.value = "";
  if (!userCanFavorite.value) {
    error.value = "仅用户端可取消收藏";
    return;
  }
  try {
    await removeFavorite(vehicleId);
    await load();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "取消收藏失败";
  }
}

async function trade(vehicleId) {
  error.value = "";
  if (!props.user) {
    error.value = "请先登录";
    return;
  }
  if (props.user.role !== "USER") {
    error.value = "仅用户端可发起交易";
    return;
  }
  try {
    const data = await createTransaction({ vehicleId });
    router.push(`/transactions/${data.transaction.id}`);
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "发起交易失败";
  }
}

function view(vehicleId) {
  router.push(`/vehicles/${vehicleId}`);
}

onMounted(load);
</script>

