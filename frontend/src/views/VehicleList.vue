<template>
  <div class="home-skin">
    <div class="home-layout">
      <div class="home-leftnav">
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px;">
          <span class="ln-ico i-trade"></span>
          <div class="home-leftnav-title" style="margin-bottom:0;">二手车交易平台</div>
        </div>
        <div class="home-leftnav-links">
          <div class="home-leftnav-item img" @click="onLeftNav('')">
            <span class="ln-ico i-home"></span>
            推荐
          </div>
          <div class="home-leftnav-item img" @click="onLeftNav('新能源')">
            <span class="ln-ico i-ev"></span>
            新能源
          </div>
          <div class="home-leftnav-item img" @click="onLeftNav('精品车')">
            <span class="ln-ico i-star"></span>
            精品车
          </div>
          <div class="home-leftnav-item img" @click="onLeftNavKeyword('SUV')">
            <span class="ln-ico i-suv"></span>
            SUV
          </div>
          <div class="home-leftnav-item img" @click="onLeftNavKeyword('轿车')">
            <span class="ln-ico i-sedan"></span>
            轿车
          </div>
          <div class="home-leftnav-item img" @click="onLeftNavKeyword('MPV')">
            <span class="ln-ico i-mpv"></span>
            MPV
          </div>
          <div class="home-leftnav-item img" @click="onLeftNavKeyword('微卡')">
            <span class="ln-ico i-van"></span>
            微卡
          </div>
        </div>

        <div class="home-leftnav-block">
          <div class="home-leftnav-title">今日要闻</div>
          <div class="home-leftnav-news">
            <div class="home-leftnav-news-item">商家接受后进入模拟支付</div>
            <div class="home-leftnav-news-item">12小时未响应自动取消</div>
          </div>
        </div>
      </div>

      <div class="home-main">
        <div class="home-top-strip">
          <div class="home-top-strip-left">
            <span class="home-top-pill">已审核通过车辆</span>
          </div>
        </div>

        <!-- screenshot-like filter panel -->
        <div class="panel">
          <div class="icon-nav">
            <div class="icon-item" @click="onLeftNavKeyword('新能源')">
              <div class="icon-badge">EV</div>
              <div class="icon-text">新能源</div>
            </div>
            <div class="icon-item" @click="onLeftNavKeyword('轿车')">
              <div class="icon-badge">轿</div>
              <div class="icon-text">轿车</div>
            </div>
            <div class="icon-item" @click="onLeftNavKeyword('SUV')">
              <div class="icon-badge">SUV</div>
              <div class="icon-text">SUV</div>
            </div>
            <div class="icon-item" @click="onLeftNavKeyword('MPV')">
              <div class="icon-badge">MPV</div>
              <div class="icon-text">MPV</div>
            </div>
            <div class="icon-item" @click="onLeftNavKeyword('跑车')">
              <div class="icon-badge">跑</div>
              <div class="icon-text">跑车</div>
            </div>
            <div class="icon-item" @click="onLeftNavKeyword('皮卡')">
              <div class="icon-badge">皮</div>
              <div class="icon-text">皮卡</div>
            </div>
            <div class="icon-item" @click="onLeftNavKeyword('微面')">
              <div class="icon-badge">微</div>
              <div class="icon-text">微面</div>
            </div>
            <div class="icon-item" @click="onLeftNavKeyword('微卡')">
              <div class="icon-badge">卡</div>
              <div class="icon-text">微卡</div>
            </div>
          </div>

          <div class="panel-inner">
            <div class="tab-row">
              <div :class="['tab', panelTab==='hot'?'active':'']" @click="panelTab='hot'">热门</div>
              <div :class="['tab', panelTab==='brand'?'active':'']" @click="panelTab='brand'">品牌</div>
              <div :class="['tab', panelTab==='price'?'active':'']" @click="panelTab='price'">价格</div>
              <div style="flex:1;"></div>
              <div class="tab" @click="resetFilters">清空筛选</div>
            </div>

            <div class="quick-filters">
              <div class="qselect">
                <select v-model="quickModel" @change="applyQuick">
                  <option value="">选择车型</option>
                  <option
                    v-for="name in quickModelOptions"
                    :key="name"
                    :value="name"
                  >
                    {{ name }}
                  </option>
                </select>
              </div>
              <div class="qselect">
                <select v-model="quickMileage" @change="applyQuick">
                  <option value="">里程</option>
                  <option value="0-30000">3万以内</option>
                  <option value="30000-60000">3-6万</option>
                  <option value="60000-100000">6-10万</option>
                </select>
              </div>
              <div class="qselect">
                <select v-model="quickPrice" @change="applyQuick">
                  <option value="">价格</option>
                  <option value="0-50000">5万以下</option>
                  <option value="50000-100000">5-10万</option>
                  <option value="100000-200000">10-20万</option>
                  <option value="200000-500000">20-50万</option>
                </select>
              </div>
              <button class="btn-primary" @click="fetchVehicles">搜索</button>
            </div>

            <!-- merged advanced filters (remove duplicated second filter area) -->
            <div class="quick-filters" style="margin-top:10px;">
              <div class="qselect">
                <select v-model="quickTransfer" @change="applyQuick">
                  <option value="">过户次数</option>
                  <option value="0">0次</option>
                  <option value="1">1次</option>
                  <option value="2">2次</option>
                  <option value="3">3次+</option>
                </select>
              </div>
              <div class="qselect" style="min-width:240px;">
                <select v-model="quickTags" @change="applyQuick">
                  <option value="">车况标签</option>
                  <option value="新能源">新能源</option>
                  <option value="精品车">精品车</option>
                  <option value="低里程">低里程</option>
                </select>
              </div>
              <button class="btn-ghost" @click="resetFilters">重置</button>
            </div>

            <div v-if="panelTab==='brand'" class="brand-grid">
              <div class="brand-card" @click="setKeyword('宝马')">
                <div class="brand-name">宝马</div><div class="brand-sub">BMW</div>
              </div>
              <div class="brand-card" @click="setKeyword('奥迪')">
                <div class="brand-name">奥迪</div><div class="brand-sub">Audi</div>
              </div>
              <div class="brand-card" @click="setKeyword('奔驰')">
                <div class="brand-name">奔驰</div><div class="brand-sub">Benz</div>
              </div>
              <div class="brand-card" @click="setKeyword('大众')">
                <div class="brand-name">大众</div><div class="brand-sub">VW</div>
              </div>
              <div class="brand-card" @click="setKeyword('本田')">
                <div class="brand-name">本田</div><div class="brand-sub">Honda</div>
              </div>
              <div class="brand-card" @click="setKeyword('丰田')">
                <div class="brand-name">丰田</div><div class="brand-sub">Toyota</div>
              </div>
            </div>

            <div v-else-if="panelTab==='price'" class="chips" style="margin-top:8px;">
              <div class="chip" @click="setPrice('0','50000')">5万以下</div>
              <div class="chip" @click="setPrice('50000','100000')">5-10万</div>
              <div class="chip" @click="setPrice('100000','200000')">10-20万</div>
              <div class="chip" @click="setPrice('200000','500000')">20-50万</div>
            </div>

            <div v-else class="chips" style="margin-top:8px;">
              <div class="chip" :class="activeChip==='精选推荐'?'active':''" @click="onChip('精选推荐')">精选推荐</div>
              <div class="chip" :class="activeChip==='新能源'?'active':''" @click="onChip('新能源')">新能源</div>
              <div class="chip" :class="activeChip==='精品车'?'active':''" @click="onChip('精品车')">精品车</div>
              <div class="chip" :class="activeChip==='低里程'?'active':''" @click="onChip('低里程')">低里程</div>
            </div>
          </div>
        </div>

        <div class="home-body">
          <div class="home-leftcol">
            <div class="vehicle-grid" style="margin-top:14px;">
              <div v-if="loading" class="muted-box">加载中...</div>
              <div v-else-if="vehicles.length === 0" class="muted-box">
                暂无可交易车辆。请等待商家发布并经管理员审核通过。
              </div>

              <div v-else v-for="v in vehicles" :key="v.id" class="vehicle-card">
                <div class="vehicle-card-inner">
                  <div class="vehicle-img">
                    <img
                      v-if="v.vehicle_images && v.vehicle_images.length>0"
                      :src="v.vehicle_images[0]"
                      alt="vehicle"
                      style="width:100%;height:100%;object-fit:cover;border-radius:12px;"
                    />
                    <div v-else>车辆</div>
                  </div>
                  <div class="vehicle-info">
                    <div class="vehicle-title">{{ v.title }}</div>
                    <div class="vehicle-meta">商家：{{ v.merchant_username || "—" }}｜名额剩余：{{ v.trade_quota_remaining }}</div>
                    <div style="color:var(--brand);font-weight:900;font-size:16px;margin-top:8px;">
                      {{ v.price }} 元
                    </div>
                    <div v-if="sortKey==='recommend'" style="margin-top:6px;color:#6b7280;font-size:12px;line-height:1.6;">
                      匹配度：{{ v.recommendScore != null ? Number(v.recommendScore).toFixed(3) : "-" }}
                    </div>
                    <div
                      v-if="sortKey==='recommend' && (v.recommendReasons||[]).length>0"
                      style="margin-top:4px;color:#374151;font-size:12px;line-height:1.6;"
                    >
                      推荐理由：{{ (v.recommendReasons||[]).join("、") }}
                    </div>
                    <div class="vehicle-meta" style="margin-top:6px;">
                      里程：{{ v.mileage_km }} km｜过户：{{ v.transfer_count }} 次
                    </div>
                    <div style="margin-top:6px;color:#6b7280;font-size:12px;">
                      {{ isTradeable(v) ? "可交易" : "不可交易（名额/状态不足）" }}
                    </div>
                    <div class="tag-row" v-if="(v.vehicle_tags||[]).length>0">
                      <div v-for="t in (v.vehicle_tags||[]).slice(0,3)" :key="t" class="tag">{{ t }}</div>
                    </div>
                    <div class="vehicle-actions" style="margin-top:10px;">
                      <button class="btn-small" @click="viewDetail(v.id)">详情</button>
                      <button
                        v-if="userCanFavorite"
                        class="btn-small primary"
                        @click="toggleFavorite(v.id)"
                      >
                        {{ isFavorited(v.id) ? "已收藏" : "收藏" }}
                      </button>
                      <button class="btn-small" @click="trade(v.id)" :disabled="!userCanTrade(v)">发起交易</button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="home-rightcol">
            <div class="hero-banner" style="margin-bottom:12px;">
              <div class="small-title">推荐新车源（MVP展示）</div>
              <div class="muted" style="margin-bottom:10px;">从当前列表选取前几条展示</div>
              <div style="display:flex;flex-direction:column;gap:10px;">
                <div v-for="rv in rightRail" :key="rv.id" style="border:1px solid var(--line);border-radius:12px;padding:10px;background:#fff;">
                  <div style="font-weight:900;margin-bottom:4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{{ rv.title }}</div>
                  <div style="color:var(--brand);font-weight:900;margin-bottom:6px;">{{ rv.price }} 元</div>
                  <div style="color:var(--muted);font-size:12px;">名额剩余：{{ rv.trade_quota_remaining }}</div>
                  <button class="btn-small" style="margin-top:8px;" @click="viewDetail(rv.id)">查看</button>
                </div>
              </div>
            </div>

            <div class="hero-banner">
              <div class="small-title">交易流程说明</div>
              <div class="muted" style="line-height:1.7;">
                1) 用户发起交易<br />
                2) 商家接受：扣减名额、生成合同、计算应付金额<br />
                3) 用户模拟支付<br />
                4) 商家确认交付完成
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from "vue";
import { createTransaction, listFavorites, listVehicles, addFavorite, removeFavorite } from "../api";
import { useRoute, useRouter } from "vue-router";

const props = defineProps({ user: Object });
const route = useRoute();
const router = useRouter();

const loading = ref(false);
const error = ref("");
const vehicles = ref([]);
const rightRail = ref([]);
const panelTab = ref("hot");
const quickModel = ref("");
const quickMileage = ref("");
const quickPrice = ref("");
const quickTransfer = ref("");
const quickTags = ref("");

const filters = reactive({
  minPrice: "",
  maxPrice: "",
  keyword: "",
  mileageMin: "",
  mileageMax: "",
  transferCount: "",
  vehicleTagsText: "",
  vehicleType: ""
});

// Personal recommendation lock:
// - when sortKey === "recommend" backend will apply personalized sorting for logged-in users.
// - when sortKey is "" we just use backend default ordering (no explicit sorting UI).
const sortKey = ref("");
const activeChip = ref("");

const favorites = ref(new Set());

const isFavorited = (vehicleId) => favorites.value.has(vehicleId);

function isTradeable(v) {
  return v.status === "APPROVED" && Number(v.trade_quota_remaining) > 0;
}

function userCanTrade(v) {
  // Only USER can initiate a transaction.
  return props.user && props.user.role === "USER" && isTradeable(v);
}

const userCanFavorite = computed(() => Boolean(props.user && props.user.role === "USER"));

// 动态从当前列表车辆中提取可选车型名称（标题），上架新车后会自动出现在下拉中
const quickModelOptions = computed(() => {
  const set = new Set();
  for (const v of vehicles.value || []) {
    const name = (v.title || "").trim();
    if (name) set.add(name);
  }
  return Array.from(set).sort((a, b) => a.localeCompare(b, "zh-CN"));
});

async function fetchFavorites() {
  if (!userCanFavorite.value) return;
  const data = await listFavorites();
  const set = new Set(data.items.map((x) => x.vehicle.id));
  favorites.value = set;
}

async function fetchVehicles() {
  loading.value = true;
  error.value = "";
  try {
    const params = {
      page: 1,
      pageSize: 20
    };
    // Let backend handle personalized sorting when enabled.
    if (sortKey.value) params.sort = sortKey.value;
    if (filters.minPrice) params.minPrice = filters.minPrice;
    if (filters.maxPrice) params.maxPrice = filters.maxPrice;
    if (filters.keyword) params.keyword = filters.keyword;
    if (filters.mileageMin) params.mileageMin = filters.mileageMin;
    if (filters.mileageMax) params.mileageMax = filters.mileageMax;
    if (filters.transferCount) params.transferCount = filters.transferCount;
    if (filters.vehicleTagsText) params.vehicleTags = filters.vehicleTagsText;
    if (filters.vehicleType) params.vehicleType = filters.vehicleType;
    const data = await listVehicles(params);
    vehicles.value = data.items || [];
    rightRail.value = (data.items || []).slice(0, 3);
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "加载失败";
  } finally {
    loading.value = false;
  }
}

function setKeyword(kw) {
  filters.keyword = kw;
  fetchVehicles();
}

function setPrice(min, max) {
  filters.minPrice = min;
  filters.maxPrice = max;
  fetchVehicles();
}

function applyQuick() {
  if (quickModel.value) filters.keyword = quickModel.value;
  if (quickMileage.value) {
    const [a, b] = quickMileage.value.split("-");
    filters.mileageMin = a;
    filters.mileageMax = b;
  }
  if (quickPrice.value) {
    const [a, b] = quickPrice.value.split("-");
    filters.minPrice = a;
    filters.maxPrice = b;
  }
  if (quickTransfer.value) {
    if (quickTransfer.value === "3") filters.transferCount = "3";
    else filters.transferCount = quickTransfer.value;
  }
  if (quickTags.value) {
    if (quickTags.value === "低里程") {
      onChip("低里程");
    } else {
      filters.vehicleTagsText = quickTags.value;
    }
  }
}

function resetFilters() {
  filters.minPrice = "";
  filters.maxPrice = "";
  filters.keyword = "";
  filters.mileageMin = "";
  filters.mileageMax = "";
  filters.transferCount = "";
  filters.vehicleTagsText = "";
  filters.vehicleType = "";
  activeChip.value = "";
  sortKey.value = "";
  fetchVehicles();
}

function onChip(chip) {
  activeChip.value = chip;
  if (chip === "") {
    resetFilters();
    return;
  }

  // Clicking a chip should follow the latest selection (no "lock"),
  // so we clear other chip-related constraints first.
  sortKey.value = "";
  filters.vehicleTagsText = "";
  filters.mileageMin = "";
  filters.mileageMax = "";

  if (chip === "精选推荐") {
    sortKey.value = "recommend";
    fetchVehicles();
    return;
  }
  if (chip === "低里程") {
    filters.mileageMax = "30000";
    fetchVehicles();
    return;
  }

  if (chip === "新能源") {
    filters.vehicleTagsText = "新能源";
    fetchVehicles();
    return;
  }

  if (chip === "精品车") {
    filters.vehicleTagsText = "精品车";
    fetchVehicles();
    return;
  }

  filters.vehicleTagsText = chip;
  fetchVehicles();
}

function applyRouteQuery() {
  const q = route.query || {};
  if (q.keyword != null) filters.keyword = String(q.keyword);
}

async function toggleFavorite(vehicleId) {
  if (!props.user) {
    error.value = "请先登录";
    return;
  }
  if (props.user.role !== "USER") {
    error.value = "仅用户端可收藏";
    return;
  }
  try {
    if (isFavorited(vehicleId)) {
      await removeFavorite(vehicleId);
      favorites.value.delete(vehicleId);
    } else {
      await addFavorite(vehicleId);
      favorites.value.add(vehicleId);
    }
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "操作失败";
  }
}

async function trade(vehicleId) {
  if (!props.user) {
    error.value = "请先登录";
    return;
  }
  if (props.user.role !== "USER") {
    error.value = "仅用户端可发起交易";
    return;
  }
  error.value = "";
  try {
    const data = await createTransaction({ vehicleId });
    const tid = data.transaction.id;
    router.push(`/transactions/${tid}`);
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "发起交易失败";
  }
}

function viewDetail(vehicleId) {
  router.push(`/vehicles/${vehicleId}`);
}

onMounted(async () => {
  applyRouteQuery();
  await fetchVehicles();
  await fetchFavorites();
});

watch(
  () => route.query,
  () => {
    applyRouteQuery();
    fetchVehicles();
  }
);

function onLeftNav(tag) {
  if (!tag) {
    onChip("");
    return;
  }
  onChip(tag);
}

function onLeftNavKeyword(keyword) {
  if (keyword === "低里程") {
    onChip("低里程");
    return;
  }
  // Map the top nav types (新能源/轿车/SUV/...) to vehicle_type filter.
  const knownVehicleTypes = ["新能源", "轿车", "SUV", "MPV", "跑车", "皮卡", "微面", "微卡"];
  if (knownVehicleTypes.includes(keyword)) {
    filters.vehicleType = keyword;
    filters.keyword = "";
  } else {
    filters.keyword = keyword;
  }
  fetchVehicles();
}
</script>

