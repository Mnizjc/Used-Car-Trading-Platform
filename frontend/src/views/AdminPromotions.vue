<template>
  <div style="max-width:980px;">
    <h2 style="margin-bottom:12px;">活动管理（管理员）</h2>

    <div v-if="error" style="color:#c00;margin-bottom:12px;">{{ error }}</div>
    <div v-if="success" style="color:#090;margin-bottom:12px;">{{ success }}</div>

    <form @submit.prevent="submit" style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">
      <label style="grid-column:span 2;">
        活动名称
        <input v-model="form.name" style="width:100%;padding:8px;" placeholder="例如：新春优惠" />
      </label>

      <label>
        折扣类型
        <select v-model="form.discountType" style="width:100%;padding:8px;">
          <option value="PERCENT">PERCENT（百分比）</option>
          <option value="FIXED">FIXED（固定金额）</option>
        </select>
      </label>

      <label>
        折扣值（必填）
        <input v-model="form.discountValue" style="width:100%;padding:8px;" placeholder="例如：10 或 500" />
      </label>

      <label>
        优先级（可选）
        <input v-model="form.priority" style="width:100%;padding:8px;" placeholder="默认0" />
      </label>

      <label>
        适用车辆标签（可选）
        <input v-model="form.requiredVehicleTag" style="width:100%;padding:8px;" placeholder="例如：新能源" />
      </label>

      <label>
        最低价格（可选）
        <input v-model="form.minPrice" style="width:100%;padding:8px;" placeholder="例如：20000" />
      </label>
      <label>
        最高价格（可选）
        <input v-model="form.maxPrice" style="width:100%;padding:8px;" placeholder="例如：500000" />
      </label>

      <label style="grid-column:span 2;">
        封顶优惠（可选，最大优惠金额）
        <input v-model="form.maxDiscount" style="width:100%;padding:8px;" placeholder="例如：2000" />
      </label>

      <label>
        开始时间（可选，ISO）
        <input v-model="form.startAt" style="width:100%;padding:8px;" placeholder="例如：2026-01-01T00:00:00" />
      </label>

      <label>
        结束时间（可选，ISO）
        <input v-model="form.endAt" style="width:100%;padding:8px;" placeholder="例如：2026-12-31T23:59:59" />
      </label>

      <div style="grid-column:span 2;display:flex;gap:12px;align-items:center;">
        <button type="submit" style="padding:10px 14px;">创建活动</button>
        <div style="color:#666;font-size:13px;">
          注：本 MVP 不叠加优惠，按优先级取最高优先级活动计算。
        </div>
      </div>
    </form>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { createPromotion } from "../api";

const props = defineProps({ user: Object });

const error = ref("");
const success = ref("");

const form = ref({
  name: "",
  discountType: "PERCENT",
  discountValue: "",
  priority: 0,
  requiredVehicleTag: "",
  minPrice: "",
  maxPrice: "",
  maxDiscount: "",
  startAt: "",
  endAt: ""
});

function toOptNum(v) {
  const s = (v ?? "").toString().trim();
  if (!s) return null;
  const n = Number(s);
  if (!Number.isFinite(n)) return null;
  return n;
}

async function submit() {
  error.value = "";
  success.value = "";
  if (!props.user) {
    error.value = "请先登录";
    return;
  }
  const payload = {
    name: form.value.name,
    discountType: form.value.discountType,
    discountValue: toOptNum(form.value.discountValue),
    priority: Number(form.value.priority || 0),
    requiredVehicleTag: (form.value.requiredVehicleTag || "").trim() || null,
    minPrice: toOptNum(form.value.minPrice),
    maxPrice: toOptNum(form.value.maxPrice),
    maxDiscount: toOptNum(form.value.maxDiscount),
    startAt: (form.value.startAt || "").trim() || null,
    endAt: (form.value.endAt || "").trim() || null
  };

  if (!payload.name || payload.discountValue == null) {
    error.value = "活动名称与折扣值是必填项";
    return;
  }

  try {
    const data = await createPromotion(payload);
    success.value = `创建成功：${data.promotion?.name || ""}（ID: ${data.promotion?.id || ""}）`;
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "创建失败";
  }
}
</script>

