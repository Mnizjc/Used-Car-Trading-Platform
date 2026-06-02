<template>
  <div style="max-width:760px;">
    <h2 style="margin-bottom:12px;">商家发布车辆</h2>
    <div v-if="error" style="color:#c00;margin-bottom:12px;">{{ error }}</div>

    <form @submit.prevent="submit" style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">
      <label style="grid-column:span 2;">
        车辆标题
        <input v-model="form.title" style="width:100%;padding:8px;" placeholder="例如：2018款 本田雅阁 2.0L" />
      </label>

      <label>
        价格（元）
        <input v-model="form.price" style="width:100%;padding:8px;" placeholder="例如：88800" />
      </label>
      <label>
        交易名额（可选）
        <input v-model="form.tradeQuotaTotal" style="width:100%;padding:8px;" placeholder="默认1" />
      </label>

      <label>
        里程（km）
        <input v-model="form.mileageKm" style="width:100%;padding:8px;" placeholder="例如：65000" />
      </label>
      <label>
        过户次数
        <input v-model="form.transferCount" style="width:100%;padding:8px;" placeholder="例如：2" />
      </label>

      <div style="grid-column:span 2;">
        <div>车辆标签（可多选）</div>
        <div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:10px;">
          <div
            v-for="t in availableTags"
            :key="t"
            class="chip"
            :class="selectedTags.includes(t) ? 'active' : ''"
            style="user-select:none;"
            @click="toggleTag(t)"
          >
            {{ t }}
          </div>
        </div>
        <div style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap;">
          <button type="button" style="padding:8px 12px;" @click="openAddDialog('tag')">新增标签</button>
        </div>
      </div>

      <div style="grid-column:span 2;">
        <div>车辆类型（单选）</div>
        <div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:10px;">
          <div
            v-for="t in availableVehicleTypes"
            :key="t"
            class="chip"
            :class="selectedVehicleType===t ? 'active' : ''"
            style="user-select:none;"
            @click="toggleVehicleType(t)"
          >
            {{ t }}
          </div>
        </div>
        <div style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap;">
          <button type="button" style="padding:8px 12px;" @click="openAddDialog('type')">新增类型</button>
        </div>
      </div>

      <label style="grid-column:span 2;">
        详情描述（必填）
        <textarea v-model="form.description" style="width:100%;height:120px;padding:8px;"></textarea>
      </label>

      <label style="grid-column:span 2;">
        车辆图片，MVP：存储为Base64
        <input
          type="file"
          accept="image/*"
          multiple
          style="width:100%;padding:8px;margin-top:6px;"
          @change="onImagesChange"
        />
      </label>

      <div v-if="form.vehicleImages.length>0" style="grid-column:span 2;display:flex;gap:10px;flex-wrap:wrap;">
        <div v-for="(img, idx) in form.vehicleImages" :key="idx" style="border:1px solid #eee;border-radius:10px;padding:6px;background:#fff;">
          <img :src="img" alt="vehicle" style="width:140px;height:90px;object-fit:cover;border-radius:8px;" />
        </div>
      </div>

      <div style="grid-column:span 2;display:flex;gap:12px;align-items:center;">
        <button type="submit" style="padding:10px 14px;">提交发布</button>
        <div v-if="success" style="color:#090;font-size:13px;">{{ success }}</div>
      </div>
    </form>

    <div
      v-if="showAddDialog"
      style="position:fixed;inset:0;background:rgba(0,0,0,0.35);display:flex;align-items:center;justify-content:center;z-index:3000;"
    >
      <div style="width:min(420px,92vw);background:#fff;border-radius:12px;padding:14px;">
        <div style="font-weight:800;margin-bottom:10px;">
          {{ addTarget === "tag" ? "新增车辆标签" : "新增车辆类型" }}
        </div>
        <input
          v-model="addInput"
          :placeholder="addTarget === 'tag' ? '请输入标签名称，例如：一手车' : '请输入类型名称，例如：旅行车'"
          style="width:100%;padding:9px;border:1px solid #ddd;border-radius:8px;"
          @keyup.enter="confirmAdd"
        />
        <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:12px;">
          <button type="button" style="padding:8px 12px;" @click="closeAddDialog">取消</button>
          <button type="button" style="padding:8px 12px;" @click="confirmAdd">保存</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from "vue";
import { publishVehicle } from "../api";

const props = defineProps({ user: Object });
const form = reactive({
  title: "",
  price: "",
  tradeQuotaTotal: 1,
  mileageKm: 0,
  transferCount: 0,
  description: "",
  vehicleImages: []
});

const error = ref("");
const success = ref("");

const availableTags = ref(["新能源", "精品车", "低里程"]);
const selectedTags = ref([]);

const availableVehicleTypes = ref(["新能源", "轿车", "SUV", "MPV", "跑车", "皮卡", "微面", "微卡"]);
const selectedVehicleType = ref("");
const showAddDialog = ref(false);
const addTarget = ref("tag");
const addInput = ref("");

function readFileAsDataUrl(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = (e) => reject(e);
    reader.readAsDataURL(file);
  });
}

async function onImagesChange(e) {
  const files = Array.from(e.target.files || []);
  if (files.length === 0) {
    form.vehicleImages = [];
    return;
  }
  error.value = "";
  try {
    const dataUrls = [];
    for (const f of files) {
      dataUrls.push(await readFileAsDataUrl(f));
    }
    form.vehicleImages = dataUrls;
  } catch (err) {
    error.value = err?.message || "图片读取失败";
  }
}

function toggleTag(tag) {
  const idx = selectedTags.value.indexOf(tag);
  if (idx >= 0) selectedTags.value.splice(idx, 1);
  else selectedTags.value.push(tag);
}

function toggleVehicleType(t) {
  selectedVehicleType.value = t;
}

function openAddDialog(target) {
  addTarget.value = target;
  addInput.value = "";
  showAddDialog.value = true;
}

function closeAddDialog() {
  showAddDialog.value = false;
  addInput.value = "";
}

function confirmAdd() {
  const val = (addInput.value || "").trim();
  if (!val) return;
  if (addTarget.value === "tag") {
    if (!availableTags.value.includes(val)) {
      availableTags.value.push(val);
    }
    if (!selectedTags.value.includes(val)) {
      selectedTags.value.push(val);
    }
  } else {
    if (!availableVehicleTypes.value.includes(val)) {
      availableVehicleTypes.value.push(val);
    }
    selectedVehicleType.value = val;
  }
  closeAddDialog();
}

async function submit() {
  error.value = "";
  success.value = "";
  if (!props.user) {
    error.value = "请先登录";
    return;
  }
  const priceNum = Number(form.price);
  if (!form.title.trim() || !Number.isFinite(priceNum)) {
    error.value = "请填写标题和价格";
    return;
  }

  const payload = {
    title: form.title,
    price: priceNum,
    tradeQuotaTotal: Number(form.tradeQuotaTotal || 1),
    mileageKm: Number(form.mileageKm || 0),
    transferCount: Number(form.transferCount || 0),
    vehicleTags: selectedTags.value,
    vehicleType: selectedVehicleType.value,
    description: form.description,
    vehicleImages: form.vehicleImages || []
  };

  try {
    if (!payload.description || !payload.description.trim()) {
      error.value = "详情描述必填";
      return;
    }
    const data = await publishVehicle(payload);
    success.value = `已提交发布，车辆ID：${data.vehicle.id}（默认DRAFT，需管理员审核）`;
    // keep form but you can clear if needed
    selectedTags.value = [];
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "提交失败";
  }
}
</script>

