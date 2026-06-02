<template>
  <div class="admin-dashboard">
    <div class="header-row">
      <div>
        <h2 class="title">平台后台管理</h2>
        <div class="subtitle">管理员数据概览</div>
      </div>
      <span class="badge">ADMIN</span>
    </div>

    <div class="quick-actions">
      <router-link class="btn-ghost" to="/admin/vehicles">车辆审核</router-link>
      <router-link class="btn-ghost" to="/admin/transactions">交易监控</router-link>
      <router-link class="btn-ghost" to="/admin/accounts">账号权限</router-link>
    </div>

    <div class="toolbar card">
      <label>
        统计时间范围
        <select v-model.number="selectedDays">
          <option :value="7">近 7 天</option>
          <option :value="30">近 30 天</option>
          <option :value="90">近 90 天</option>
          <option :value="180">近 180 天</option>
        </select>
      </label>
      <button @click="loadDashboardData" :disabled="loading">{{ loading ? "加载中..." : "刷新数据" }}</button>
    </div>

    <div v-if="error" class="error">{{ error }}</div>

    <div class="metrics">
      <div class="metric-card">
        <div class="metric-label">交易总量（全部）</div>
        <div class="metric-value">{{ transactions.length }}</div>
      </div>
      <div class="metric-card">
        <div class="metric-label">已完成交易量</div>
        <div class="metric-value">{{ completedTransactions.length }}</div>
      </div>
      <div class="metric-card">
        <div class="metric-label">{{ selectedDaysLabel }}交易量</div>
        <div class="metric-value">{{ periodTransactions.length }}</div>
      </div>
    </div>

    <div class="charts-grid">
      <section class="chart-card">
        <div class="chart-head">
          <h3>{{ selectedDaysLabel }}成交占比</h3>
          <label class="mini-select">
            车辆
            <select v-model="selectedVehicle">
              <option value="">全部车辆</option>
              <option v-for="name in vehicleNameOptions" :key="name" :value="name">{{ name }}</option>
            </select>
          </label>
        </div>
        <div v-if="typeChartData.length" class="pie-wrap">
          <div class="pie" :style="pieStyle"></div>
          <div class="legend">
            <div class="legend-item" v-for="item in typeChartData" :key="item.name">
              <span class="legend-dot" :style="{ background: item.color }"></span>
              <span class="legend-name">{{ item.name }}</span>
              <span class="legend-val">{{ item.value }} 单（{{ item.percent }}%）</span>
            </div>
          </div>
        </div>
        <div v-else class="empty">当前时间范围内暂无成交数据</div>
      </section>

      <section class="chart-card">
        <div class="chart-head">
          <h3>{{ selectedDaysLabel }}成交趋势</h3>
          <label class="mini-select">
            指标
            <select v-model="timeMetric">
              <option value="count">单量</option>
              <option value="amount">成交金额</option>
              <option value="avg">平均成交价</option>
            </select>
          </label>
        </div>
        <div v-if="timeBarData.length" class="bar-chart-vertical">
          <div class="bar-vertical" v-for="item in timeBarData" :key="`bar-${item.key}`">
            <div class="bar-vertical-track">
              <div
                class="bar-vertical-fill"
                :style="{ height: `${item.height}%`, background: '#3b82f6' }"
              ></div>
            </div>
            <div class="bar-vertical-value">{{ formatMetricValue(item.valueRaw) }}</div>
            <div class="bar-vertical-sub">{{ item.count }} 单</div>
            <div class="bar-vertical-label" :title="item.label">{{ item.label }}</div>
          </div>
        </div>
        <div v-else class="empty">当前时间范围内暂无成交数据</div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { adminListTransactions, adminListVehicles } from "../api";

defineProps({ user: Object });

const loading = ref(false);
const error = ref("");
const selectedDays = ref(30);
const selectedVehicle = ref("");
const timeMetric = ref("count");
const transactions = ref([]);
const vehicleTitleMap = ref({});

const CHART_COLORS = ["#3b82f6", "#16a34a", "#f59e0b", "#ef4444", "#a855f7", "#14b8a6", "#6366f1", "#f97316"];

const selectedDaysLabel = computed(() => `近 ${selectedDays.value} 天`);

const completedTransactions = computed(() =>
  transactions.value.filter((t) => t.status === "COMPLETED")
);

const periodTransactions = computed(() => {
  const now = Date.now();
  const ms = selectedDays.value * 24 * 60 * 60 * 1000;
  return completedTransactions.value.filter((t) => {
    const createdAt = t?.timestamps?.created_at || t?.requested_at;
    if (!createdAt) return false;
    const ts = new Date(createdAt).getTime();
    return Number.isFinite(ts) && now - ts <= ms;
  });
});

const typeChartData = computed(() => {
  const counters = {};
  for (const tx of periodTransactions.value) {
    const vehicleId = tx?.vehicle?.id;
    const rawTitle = vehicleTitleMap.value[String(vehicleId)] || "未分类";
    const title = (rawTitle || "").trim() || "未分类";
    if (selectedVehicle.value) {
      const key = title === selectedVehicle.value ? selectedVehicle.value : "其他车辆";
      counters[key] = (counters[key] || 0) + 1;
    } else {
      counters[title] = (counters[title] || 0) + 1;
    }
  }

  const total = Object.values(counters).reduce((sum, v) => sum + v, 0) || 1;
  return Object.entries(counters)
    .map(([name, value], index) => ({
      name,
      value,
      percent: Number(((value / total) * 100).toFixed(1)),
      color: CHART_COLORS[index % CHART_COLORS.length]
    }))
    .sort((a, b) => b.value - a.value);
});

const vehicleNameOptions = computed(() => {
  const set = new Set();
  for (const name of Object.values(vehicleTitleMap.value || {})) {
    const n = (name || "").trim();
    if (n) set.add(n);
  }
  return Array.from(set).sort((a, b) => a.localeCompare(b, "zh-CN"));
});

const timeBarData = computed(() => {
  const dayCounters = {};
  for (const tx of periodTransactions.value) {
    const createdAt = tx?.timestamps?.created_at || tx?.requested_at;
    if (!createdAt) continue;
    const d = new Date(createdAt);
    if (!Number.isFinite(d.getTime())) continue;
    const dayKey = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
    const payableAmount = Number(tx?.payment?.payable_amount || 0);
    if (!dayCounters[dayKey]) {
      dayCounters[dayKey] = { count: 0, amount: 0 };
    }
    dayCounters[dayKey].count += 1;
    dayCounters[dayKey].amount += Number.isFinite(payableAmount) ? payableAmount : 0;
  }

  const list = Object.entries(dayCounters)
    .map(([key, value]) => {
      const count = value.count || 0;
      const amount = value.amount || 0;
      const avg = count ? amount / count : 0;
      const metricValue = timeMetric.value === "amount" ? amount : timeMetric.value === "avg" ? avg : count;
      return {
        key,
        count,
        amount,
        avg,
        metricValue
      };
    })
    .sort((a, b) => a.key.localeCompare(b.key));

  if (!list.length) return [];
  const maxValue = Math.max(...list.map((x) => x.metricValue), 1);
  return list.map((item) => ({
    ...item,
    label: item.key.slice(5),
    valueRaw: item.metricValue,
    height: Math.max(6, Number(((item.metricValue / maxValue) * 100).toFixed(1)))
  }));
});

function formatMetricValue(value) {
  if (timeMetric.value === "count") {
    return String(Math.round(value));
  }
  if (timeMetric.value === "amount") {
    return `￥${Math.round(value).toLocaleString()}`;
  }
  return `￥${Math.round(value).toLocaleString()}`;
}

const pieStyle = computed(() => {
  if (!typeChartData.value.length) return {};
  let start = 0;
  const parts = typeChartData.value.map((item) => {
    const end = start + item.percent;
    const part = `${item.color} ${start}% ${Math.min(end, 100)}%`;
    start = end;
    return part;
  });
  if (start < 100) {
    parts.push(`#e5e7eb ${start}% 100%`);
  }
  return {
    background: `conic-gradient(${parts.join(", ")})`
  };
});

async function loadDashboardData() {
  loading.value = true;
  error.value = "";
  try {
    const [txRes, vehicleRes] = await Promise.all([adminListTransactions(), adminListVehicles()]);
    transactions.value = txRes?.items || [];
    const map = {};
    for (const v of vehicleRes?.items || []) {
      const title = (v.title || "").trim() || "未分类";
      map[String(v.id)] = title;
    }
    vehicleTitleMap.value = map;
  } catch (e) {
    error.value = e?.response?.data?.error || e?.message || "加载统计数据失败";
  } finally {
    loading.value = false;
  }
}

onMounted(loadDashboardData);
</script>

<style scoped>
.admin-dashboard {
  max-width: 1080px;
  padding: 8px 4px 12px;
}

.header-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 14px;
}

.title {
  margin: 0;
  letter-spacing: 0.2px;
}

.subtitle {
  color: #6b7280;
  font-size: 13px;
  margin-top: 5px;
}

.badge {
  font-size: 12px;
  font-weight: 700;
  color: #1d4ed8;
  background: #dbeafe;
  border: 1px solid #bfdbfe;
  border-radius: 999px;
  padding: 6px 10px;
}

.quick-actions {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 18px;
}

.quick-actions :deep(.btn-ghost) {
  border: 1px solid #dbe1eb;
  border-radius: 10px;
  background: #fff;
  color: #334155;
  font-weight: 600;
  text-align: center;
  padding: 10px 12px;
  transition: all 0.18s ease;
}

.quick-actions :deep(.btn-ghost:hover) {
  border-color: #93c5fd;
  background: #eff6ff;
  color: #1e40af;
  transform: translateY(-1px);
}

.card {
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  background: #fff;
  box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
}

.toolbar {
  display: flex;
  gap: 12px;
  align-items: end;
  margin-bottom: 14px;
  padding: 12px;
}

.toolbar select {
  margin-left: 8px;
  padding: 8px 10px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  background: #fff;
}

.toolbar button {
  padding: 8px 14px;
  border: 1px solid #2563eb;
  border-radius: 8px;
  background: #2563eb;
  color: #fff;
  font-weight: 600;
  cursor: pointer;
}

.toolbar button:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.metrics {
  display: grid;
  gap: 12px;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  margin-bottom: 16px;
}

.metric-card {
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 16px;
  background: #fff;
  box-shadow: 0 6px 16px rgba(15, 23, 42, 0.05);
}

.metric-label {
  color: #6b7280;
  font-size: 12px;
  margin-bottom: 8px;
}

.metric-value {
  font-size: 30px;
  font-weight: 700;
  color: #111827;
  line-height: 1;
}

.charts-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.chart-card {
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 16px;
  background: #fff;
  box-shadow: 0 6px 16px rgba(15, 23, 42, 0.05);
}

.chart-card h3 {
  margin-top: 0;
  margin-bottom: 12px;
  font-size: 15px;
  color: #0f172a;
}

.chart-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 8px;
}

.mini-select {
  font-size: 12px;
  color: #64748b;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.mini-select select {
  border: 1px solid #d1d5db;
  border-radius: 6px;
  padding: 4px 8px;
  background: #fff;
}

.pie-wrap {
  display: flex;
  gap: 16px;
  align-items: center;
}

.pie {
  width: 190px;
  height: 190px;
  border-radius: 50%;
  border: 1px solid #e5e7eb;
  flex-shrink: 0;
  box-shadow: inset 0 0 0 6px #fff, 0 6px 16px rgba(30, 64, 175, 0.1);
}

.legend {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-width: 0;
}

.legend-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  font-size: 13px;
  border: 1px solid #f1f5f9;
  border-radius: 8px;
  padding: 7px 10px;
  background: #fafcff;
}

.legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  flex-shrink: 0;
}

.legend-name {
  color: #111827;
  min-width: 72px;
  white-space: nowrap;
  text-overflow: ellipsis;
  overflow: hidden;
}

.legend-val {
  color: #6b7280;
  white-space: nowrap;
}

.bar-chart-vertical {
  display: flex;
  align-items: flex-end;
  gap: 12px;
  min-height: 180px;
  overflow-x: auto;
  padding-bottom: 6px;
}

.bar-vertical {
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 60px;
  gap: 4px;
}

.bar-vertical-track {
  width: 32px;
  height: 150px;
  border-radius: 999px;
  background: #f3f4f6;
  overflow: hidden;
  display: flex;
  align-items: flex-end;
  box-shadow: inset 0 0 0 1px #e5e7eb;
}

.bar-vertical-fill {
  width: 100%;
  border-radius: 999px;
  min-height: 4px;
  transition: height 0.25s ease;
}

.bar-vertical-value {
  font-size: 12px;
  color: #111827;
  font-weight: 600;
}

.bar-vertical-sub {
  font-size: 11px;
  color: #94a3b8;
}

.bar-vertical-label {
  font-size: 12px;
  color: #6b7280;
  text-align: center;
  max-width: 80px;
  white-space: nowrap;
  text-overflow: ellipsis;
  overflow: hidden;
}

.empty {
  color: #6b7280;
  font-size: 13px;
  background: #f8fafc;
  border: 1px dashed #dbe1eb;
  border-radius: 8px;
  padding: 14px;
}

.error {
  color: #dc2626;
  margin-bottom: 12px;
  border: 1px solid #fecaca;
  background: #fef2f2;
  border-radius: 8px;
  padding: 10px 12px;
}

@media (max-width: 980px) {
  .charts-grid,
  .metrics {
    grid-template-columns: 1fr;
  }

  .pie-wrap {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>

