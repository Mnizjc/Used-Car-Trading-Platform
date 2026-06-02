<template>
  <div style="max-width:980px;">
    <h2 style="margin-bottom:12px;">车况核验提交（商家）</h2>

    <div v-if="loading">加载中...</div>
    <div v-else-if="error" style="color:#c00;margin-bottom:12px;">{{ error }}</div>

    <div v-else>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:12px;">
        <label>
          选择车辆
          <select v-model="selectedVehicleId" style="width:100%;padding:8px;">
            <option v-for="v in vehicles" :key="v.id" :value="v.id">
              {{ v.title }}（ID:{{ v.id }}）
            </option>
          </select>
        </label>
        <label>
          总体评分（可选）
          <input v-model="form.overallScore" style="width:100%;padding:8px;" placeholder="例如：85" />
        </label>
      </div>

      <div style="display:grid;grid-template-columns:1fr;gap:10px;margin-bottom:10px;">
        <label style="display:block;">
          上传核验图片（可多选）
          <input type="file" accept="image/*" multiple @change="onFilesChange" style="width:100%;padding:8px;margin-top:6px;" />
        </label>
        <label style="display:block;">
          图片说明（可选）
          <input v-model="form.noteText" style="width:100%;padding:8px;margin-top:6px;" placeholder="例如：发动机舱无渗漏，车况良好" />
        </label>

        <div v-if="form.images.length>0" style="display:flex;gap:10px;flex-wrap:wrap;">
          <div v-for="(img, idx) in form.images" :key="idx" style="border:1px solid #eee;border-radius:10px;padding:6px;background:#fff;">
            <img :src="img" alt="preview" style="width:120px;height:80px;object-fit:cover;border-radius:8px;" />
          </div>
        </div>
      </div>

      <button @click="submit" style="padding:10px 14px;margin-bottom:18px;">
        提交核验
      </button>

      <div style="font-weight:700;margin-bottom:8px;">最近核验记录</div>
      <div v-if="verifications.length === 0" style="color:#666;">暂无提交记录</div>
      <div v-else style="display:flex;flex-direction:column;gap:10px;">
        <div
          v-for="it in verifications"
          :key="it.id"
          style="border:1px solid #eee;border-radius:10px;padding:12px;"
        >
          <div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;">
            <div style="font-weight:700;">状态：{{ it.status }}</div>
            <div style="color:#666;font-size:13px;">提交：{{ it.submitted_at }}</div>
          </div>
          <div style="margin-top:8px;color:#666;font-size:13px;line-height:1.6;">
            评分：{{ it.overall_score || "-" }}
          </div>
          <div style="margin-top:8px;color:#666;font-size:13px;white-space:pre-wrap;">
            报告：{{ renderReportMeta(it.report_meta) }}
          </div>

          <div v-if="it.report_meta && it.report_meta.images && it.report_meta.images.length>0" style="margin-top:10px;display:flex;gap:10px;flex-wrap:wrap;">
            <div v-for="(img, i) in it.report_meta.images" :key="i" style="border:1px solid #eee;border-radius:10px;padding:6px;background:#fff;">
              <img :src="img" alt="verification" style="width:140px;height:90px;object-fit:cover;border-radius:8px;" />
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
import {
  listMyVehicles,
  listVehicleVerifications,
  submitVehicleVerification
} from "../api";

const props = defineProps({ user: Object });
const route = useRoute();

const loading = ref(false);
const error = ref("");
const vehicles = ref([]);
const selectedVehicleId = ref(null);
const verifications = ref([]);

const form = reactive({
  overallScore: "",
  images: [],
  noteText: ""
});

function renderReportMeta(meta) {
  if (!meta) return "-";
  if (typeof meta !== "object") return String(meta);
  if (meta.note) return meta.note;
  if (meta.images && meta.images.length) return `图片数量：${meta.images.length}`;
  return "-";
}

function readFileAsDataUrl(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = (e) => reject(e);
    reader.readAsDataURL(file);
  });
}

async function onFilesChange(e) {
  const files = Array.from(e.target.files || []);
  if (files.length === 0) {
    form.images = [];
    return;
  }
  error.value = "";
  try {
    const dataUrls = [];
    for (const f of files) {
      // MVP: store images as base64 data URLs.
      dataUrls.push(await readFileAsDataUrl(f));
    }
    form.images = dataUrls;
  } catch (err) {
    error.value = err?.message || "图片读取失败";
  }
}

async function loadVehicles() {
  const data = await listMyVehicles();
  vehicles.value = data.items || [];
  if (vehicles.value.length > 0 && selectedVehicleId.value == null) {
    selectedVehicleId.value = vehicles.value[0].id;
  }
}

async function loadVerifications() {
  if (!selectedVehicleId.value) return;
  const data = await listVehicleVerifications(selectedVehicleId.value);
  verifications.value = data.items || [];
}

async function submit() {
  error.value = "";
  if (!props.user) {
    error.value = "请先登录";
    return;
  }
  if (!selectedVehicleId.value) {
    error.value = "请先选择车辆";
    return;
  }

  try {
    await submitVehicleVerification({
      vehicleId: selectedVehicleId.value,
      overallScore: form.overallScore ? Number(form.overallScore) : null,
      reportMeta: {
        images: form.images || [],
        note: (form.noteText || "").trim() || ""
      }
    });
    form.overallScore = "";
    form.images = [];
    form.noteText = "";
    await loadVerifications();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "提交失败";
  }
}

onMounted(async () => {
  loading.value = true;
  try {
    await loadVehicles();
    const qVid = route.query.vehicleId;
    if (qVid) {
      const vid = Number(qVid);
      if (Number.isFinite(vid)) {
        selectedVehicleId.value = vid;
      }
    }
    await loadVerifications();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "加载失败";
  } finally {
    loading.value = false;
  }
});
</script>

