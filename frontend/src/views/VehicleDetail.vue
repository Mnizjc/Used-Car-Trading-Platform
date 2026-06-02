<template>
  <div style="max-width:980px;">
    <h2 style="margin-bottom:12px;">车辆详情</h2>
    <div v-if="loading">加载中...</div>
    <div v-else-if="error" style="color:#c00;margin-bottom:12px;">{{ error }}</div>

    <div v-else-if="vehicle">
      <div style="border:1px solid #eee;border-radius:12px;padding:14px;margin-bottom:12px;">
        <div v-if="vehicleImages.length" style="margin-bottom:14px;">
          <div
            style="width:100%;max-height:420px;border-radius:12px;overflow:hidden;background:#f5f5f5;border:1px solid #eee;"
          >
            <img
              :src="vehicleImages[activeImageIndex]"
              alt="车辆图片"
              style="width:100%;height:100%;max-height:420px;object-fit:contain;display:block;"
            />
          </div>
          <div
            v-if="vehicleImages.length > 1"
            style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap;"
          >
            <button
              v-for="(src, idx) in vehicleImages"
              :key="idx"
              type="button"
              @click="activeImageIndex = idx"
              :style="{
                padding: 0,
                border: activeImageIndex === idx ? '2px solid #2563eb' : '1px solid #ddd',
                borderRadius: '8px',
                overflow: 'hidden',
                cursor: 'pointer',
                background: '#fff',
                width: '72px',
                height: '54px'
              }"
            >
              <img :src="src" alt="" style="width:100%;height:100%;object-fit:cover;display:block;" />
            </button>
          </div>
        </div>

        <div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;">
          <div>
            <div style="font-weight:800;font-size:18px;margin-bottom:6px;">{{ vehicle.title }}</div>
            <div style="color:#666;font-size:13px;margin-bottom:6px;">
              商家：{{ vehicle.merchant_username }}｜状态：{{ vehicle.status }}
            </div>
          </div>
          <div style="min-width:220px;">
            <div style="color:#666;font-size:13px;">价格</div>
            <div style="font-size:18px;font-weight:800;">{{ vehicle.price }} 元</div>
          </div>
        </div>

        <div style="margin-top:10px;color:#666;font-size:13px;line-height:1.8;">
          里程：{{ vehicle.mileage_km }} km｜过户次数：{{ vehicle.transfer_count }} 次<br />
          车况描述：{{ vehicle.description || "-" }}<br />
          车况标签：{{ (vehicle.vehicle_tags || []).join("、") || "-" }}
        </div>
      </div>

      <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px;">
        <button v-if="userCanFavorite" @click="toggleFavorite" style="padding:10px 14px;">
          {{ isFavorited ? "取消收藏" : "收藏" }}
        </button>

        <button
          @click="trade"
          style="padding:10px 14px;"
          :disabled="!canUserTrade"
        >
          发起交易
        </button>

        <button @click="back" style="padding:10px 14px;">返回</button>
      </div>

      <div style="color:#666;font-size:13px;">
        {{ canUserTrade ? "可交易车辆" : "不可交易：商家名额不足或车辆状态不允许（仅用户可发起交易）" }}
      </div>

      <div style="border:1px solid #eee;border-radius:12px;padding:14px;margin-top:12px;">
        <div style="font-weight:700;margin-bottom:8px;">咨询商家</div>
        <div style="color:#666;font-size:13px;margin-bottom:10px;">
          可在下单前向商家咨询车况、保养、过户等问题。
        </div>
        <textarea
          v-model="consultMessage"
          placeholder="请输入咨询内容，例如：这台车最近一次保养是什么时候？"
          style="width:100%;min-height:90px;padding:10px;border:1px solid #ddd;border-radius:10px;"
        ></textarea>
        <div style="margin-top:10px;display:flex;gap:10px;align-items:center;flex-wrap:wrap;">
          <button
            @click="submitConsultation"
            style="padding:10px 14px;"
            :disabled="!canConsult || consulting"
          >
            {{ consulting ? "提交中..." : "提交咨询" }}
          </button>
          <span style="font-size:13px;color:#16a34a;" v-if="consultSuccess">{{ consultSuccess }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import {
  addFavorite,
  createTransaction,
  createVehicleConsultation,
  getVehicle,
  listFavorites,
  removeFavorite
} from "../api";

const route = useRoute();
const router = useRouter();

const props = defineProps({ user: Object });

const loading = ref(false);
const error = ref("");
const vehicle = ref(null);
const canTrade = ref(false);
const isFavorited = ref(false);
const activeImageIndex = ref(0);
const consultMessage = ref("");
const consulting = ref(false);
const consultSuccess = ref("");

const vehicleImages = computed(() => {
  const imgs = vehicle.value?.vehicle_images;
  if (!Array.isArray(imgs)) return [];
  return imgs.filter((u) => typeof u === "string" && u.trim().length > 0);
});

const canUserTrade = computed(() => {
  return Boolean(props.user && props.user.role === "USER" && canTrade.value);
});

const userCanFavorite = computed(() => Boolean(props.user && props.user.role === "USER"));
const canConsult = computed(() => Boolean(props.user && props.user.role !== "ADMIN" && vehicle.value?.id));

const storageKeys = computed(() => {
  const uid = props.user?.user_id || "";
  return {
    browse: `trading_browse_${uid}`,
    addrs: `trading_addresses_${uid}`
  };
});

function parseVehicleTags(v) {
  return v || [];
}

function recordBrowseHistory() {
  if (!props.user) return;
  const uid = props.user.user_id;
  const key = `trading_browse_${uid}`;
  const list = JSON.parse(localStorage.getItem(key) || "[]");
  const entry = {
    vehicleId: vehicle.value.id,
    title: vehicle.value.title,
    price: vehicle.value.price,
    mileage_km: vehicle.value.mileage_km,
    visitedAt: new Date().toISOString()
  };
  const filtered = list.filter((x) => x.vehicleId !== entry.vehicleId);
  filtered.unshift(entry);
  localStorage.setItem(key, JSON.stringify(filtered.slice(0, 10)));
}

async function load() {
  loading.value = true;
  error.value = "";
  try {
    const id = route.params.id;
    const data = await getVehicle(id);
    vehicle.value = data.vehicle;
    activeImageIndex.value = 0;
    canTrade.value = Boolean(data.can_trade);

    if (userCanFavorite.value) {
      const fav = await listFavorites();
      const set = new Set((fav.items || []).map((x) => x.vehicle.id));
      isFavorited.value = set.has(vehicle.value.id);
    }
    recordBrowseHistory();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "加载失败";
  } finally {
    loading.value = false;
  }
}

async function toggleFavorite() {
  if (!props.user) {
    error.value = "请先登录";
    return;
  }
  if (props.user.role !== "USER") {
    error.value = "仅用户端可收藏";
    return;
  }
  try {
    if (isFavorited.value) {
      await removeFavorite(vehicle.value.id);
      isFavorited.value = false;
    } else {
      await addFavorite(vehicle.value.id);
      isFavorited.value = true;
    }
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "收藏操作失败";
  }
}

async function trade() {
  if (!props.user) {
    error.value = "请先登录";
    return;
  }
  if (props.user.role !== "USER") {
    error.value = "仅用户端可发起交易";
    return;
  }
  try {
    const data = await createTransaction({ vehicleId: vehicle.value.id });
    router.push(`/transactions/${data.transaction.id}`);
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "发起交易失败";
  }
}

async function submitConsultation() {
  error.value = "";
  consultSuccess.value = "";
  if (!props.user) {
    error.value = "请先登录";
    return;
  }
  if (props.user.role === "ADMIN") {
    error.value = "管理员不可发起咨询";
    return;
  }
  const msg = (consultMessage.value || "").trim();
  if (!msg) {
    error.value = "请输入咨询内容";
    return;
  }
  consulting.value = true;
  try {
    await createVehicleConsultation({ vehicleId: vehicle.value.id, message: msg });
    consultMessage.value = "";
    consultSuccess.value = "咨询已提交，商家会尽快回复。";
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "提交咨询失败";
  } finally {
    consulting.value = false;
  }
}

function back() {
  router.back();
}

onMounted(load);
</script>

