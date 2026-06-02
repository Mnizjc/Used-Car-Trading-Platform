<template>
  <div style="max-width:980px;">
    <h2 style="margin-bottom:12px;">我的车辆（商家运营）</h2>

    <div v-if="loading">加载中...</div>
    <div v-else-if="error" style="color:#c00;margin-bottom:12px;">{{ error }}</div>
    <div v-else>
      <div v-if="items.length===0" style="margin-top:12px;color:#666;">暂无车辆</div>

      <div v-else style="display:flex;flex-direction:column;gap:12px;">
        <div v-for="v in items" :key="v.id" style="border:1px solid #eee;border-radius:12px;background:#fff;padding:12px;">
          <div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;">
            <div>
              <div style="font-weight:900;font-size:16px;">{{ v.title }}</div>
              <div style="color:#6b7280;font-size:13px;margin-top:4px;">
                编号：{{ v.id }} · 状态：{{ v.status }} · 名额剩余：{{ v.trade_quota_remaining }} ·
                {{ v.status==='APPROVED' && Number(v.trade_quota_remaining)>0 ? '可交易' : '不可交易' }}
              </div>
            </div>
            <div style="display:flex;gap:10px;align-items:flex-start;flex-wrap:wrap;">
              <button class="btn-primary" @click="openEdit(v)" :disabled="!!v.active_trade_transaction_id">编辑</button>
              <button
                v-if="v.status!=='OFFLINE'"
                class="btn-ghost"
                @click="offline(v.id)"
              >
                下架
              </button>
              <button
                class="btn-ghost"
                style="color:#b91c1c;"
                @click="removeVehicle(v.id)"
                :disabled="!!v.active_trade_transaction_id"
              >
                删除
              </button>
              <button
                v-if="v.status==='OFFLINE'"
                class="btn-ghost"
                @click="online(v.id)"
                :disabled="!!v.active_trade_transaction_id"
              >
                申请上架
              </button>
              <router-link class="btn-ghost" :to="{ path: '/merchant/verifications', query: { vehicleId: v.id } }">车况核验</router-link>
              <router-link class="btn-ghost" :to="{ path: '/merchant/consultations', query: { vehicleId: v.id } }">查看咨询</router-link>
            </div>
          </div>

          <div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:12px;">
            <div style="flex:1;min-width:240px;">
              <div style="font-weight:800;font-size:13px;color:#111827;margin-bottom:6px;">车辆参数</div>
              <div style="color:#374151;font-size:13px;line-height:1.7;">
                价格：{{ v.price }}<br />
                里程：{{ v.mileage_km }} km · 过户：{{ v.transfer_count }} 次<br />
                车况标签：{{ (v.vehicle_tags || []).join("、") || "-" }}<br />
                描述：{{ v.description || "-" }}
              </div>
            </div>

            <div style="flex:1;min-width:220px;">
              <div style="font-weight:800;font-size:13px;color:#111827;margin-bottom:6px;">运营数据</div>
              <div style="color:#374151;font-size:13px;line-height:1.7;">
                已收藏人数：{{ v.favorites_count ?? 0 }}<br />
                咨询记录：总 {{ v.consultations_total ?? 0 }} · 未回复 {{ v.consultations_unread ?? 0 }}
              </div>
            </div>

            <div style="flex:1;min-width:240px;">
              <div style="font-weight:800;font-size:13px;color:#111827;margin-bottom:6px;">交易进度</div>
              <div style="color:#374151;font-size:13px;line-height:1.7;">
                待接受：{{ v.trade_progress?.requested ?? 0 }}<br />
                待付款：{{ v.trade_progress?.pending_payment ?? 0 }} · 待交付：{{ v.trade_progress?.pending_delivery ?? 0 }}<br />
                已完成：{{ v.trade_progress?.completed ?? 0 }} · 已拒绝/取消：{{ (v.trade_progress?.rejected ?? 0) + (v.trade_progress?.cancelled ?? 0) }}
              </div>
              <div style="margin-top:8px;color:#6b7280;font-size:12px;">
                最近状态：{{ v.latest_transaction_status || "-" }}
              </div>
            </div>
          </div>
        </div>
      </div>

      <div style="margin-top:18px;border-top:1px dashed #e5e7eb;padding-top:12px;">
        <div style="font-weight:900;margin-bottom:8px;">回收站（30天内可恢复）</div>
        <div v-if="recycleItems.length===0" style="color:#6b7280;font-size:13px;">暂无已删除车辆</div>
        <div v-else style="display:flex;flex-direction:column;gap:8px;">
          <div v-for="rv in recycleItems" :key="rv.id" style="border:1px solid #fee2e2;border-radius:10px;background:#fff7f7;padding:10px;display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;">
            <div style="font-size:13px;color:#374151;">
              <div style="font-weight:800;color:#111827;">{{ rv.title }}（ID: {{ rv.id }}）</div>
              <div>计划永久删除时间：{{ formatDateTime(rv.delete_after) || "-" }}</div>
            </div>
            <button class="btn-primary" @click="restoreVehicle(rv.id)">恢复</button>
          </div>
        </div>
      </div>
    </div>

    <!-- Edit Modal -->
    <div v-if="showEdit" style="position:fixed;inset:0;background:rgba(0,0,0,0.35);display:flex;align-items:center;justify-content:center;z-index:2000;">
      <div style="width:min(760px, 96vw);background:#fff;border-radius:14px;padding:14px;">
        <div style="display:flex;justify-content:space-between;gap:12px;align-items:center;">
          <div style="font-weight:900;">编辑车辆信息（ID：{{ editingVehicle && editingVehicle.id }}）</div>
          <button class="btn-ghost" @click="closeEdit">关闭</button>
        </div>

        <div v-if="editingVehicle" style="margin-top:12px;">
          <div style="font-weight:700;font-size:13px;color:#374151;margin-bottom:8px;">本车图片</div>
          <div
            v-if="editPreviewImages.length"
            style="display:flex;gap:8px;flex-wrap:wrap;max-height:200px;overflow-y:auto;padding:8px;border:1px solid #eee;border-radius:10px;background:#fafafa;"
          >
            <img
              v-for="(src, idx) in editPreviewImages"
              :key="idx"
              :src="src"
              alt="车辆图片"
              style="width:120px;height:80px;object-fit:cover;border-radius:8px;border:1px solid #e5e7eb;cursor:pointer;"
              title="点击放大"
              @click="openImageLightbox(src)"
            />
          </div>
          <div v-else style="color:#9ca3af;font-size:13px;padding:10px;border:1px dashed #e5e7eb;border-radius:10px;">
            暂无图片（发布时上传的图片会显示在这里）
          </div>
        </div>

        <div style="margin-top:12px;display:flex;gap:12px;flex-wrap:wrap;">
          <label style="flex:1;min-width:220px;">
            标题
            <input v-model="editForm.title" class="input" />
          </label>
          <label style="flex:1;min-width:220px;">
            车型/型号
            <input v-model="editForm.modelName" class="input" />
          </label>
          <label style="flex:1;min-width:180px;">
            价格
            <input v-model="editForm.price" class="input" />
          </label>
          <label style="flex:1;min-width:180px;">
            里程(km)
            <input v-model="editForm.mileageKm" class="input" />
          </label>
          <label style="flex:1;min-width:180px;">
            过户次数
            <input v-model="editForm.transferCount" class="input" />
          </label>
          <label style="flex:1;min-width:220px;">
            名额总量（仅用于未交易状态）
            <input v-model="editForm.tradeQuotaTotal" class="input" />
          </label>
          <label style="flex:1;min-width:260px;">
            车况标签（逗号分隔）
            <input v-model="editForm.vehicleTagsText" class="input" />
          </label>
          <label style="flex:1;min-width:320px;">
            描述
            <textarea v-model="editForm.description" class="input" style="min-height:100px;resize:vertical;"></textarea>
          </label>
        </div>

        <div v-if="editError" style="margin-top:10px;color:#c00;">{{ editError }}</div>
        <div style="margin-top:12px;display:flex;justify-content:flex-end;gap:10px;">
          <button class="btn-primary" @click="saveEdit" :disabled="saving">{{ saving ? "保存中..." : "保存" }}</button>
        </div>
      </div>
    </div>

    <!-- 点击图片放大预览（高于编辑弹层） -->
    <div
      v-if="lightboxSrc"
      style="position:fixed;inset:0;background:rgba(0,0,0,0.75);display:flex;align-items:center;justify-content:center;z-index:4000;padding:16px;"
      @click.self="closeImageLightbox"
    >
      <div style="position:relative;max-width:min(960px,96vw);max-height:90vh;">
        <button
          type="button"
          class="btn-ghost"
          style="position:absolute;top:-8px;right:-8px;background:#fff;"
          @click="closeImageLightbox"
        >
          关闭
        </button>
        <img
          :src="lightboxSrc"
          alt="预览"
          style="max-width:100%;max-height:90vh;object-fit:contain;border-radius:12px;display:block;"
          @click.stop
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { listMyVehicles, offlineMyVehicle, onlineMyVehicle, updateMyVehicle, deleteMyVehicle, listMyRecycledVehicles, restoreMyVehicle } from "../api";

const props = defineProps({ user: Object });
const loading = ref(false);
const error = ref("");
const items = ref([]);
const recycleItems = ref([]);

const showEdit = ref(false);
const saving = ref(false);
const editError = ref("");
const editingVehicle = ref(null);
const editForm = ref({
  title: "",
  modelName: "",
  price: "",
  mileageKm: "",
  transferCount: "",
  tradeQuotaTotal: "",
  vehicleTagsText: "",
  description: "",
});

const editPreviewImages = computed(() => {
  const imgs = editingVehicle.value?.vehicle_images;
  if (!Array.isArray(imgs)) return [];
  return imgs.filter((u) => typeof u === "string" && u.trim().length > 0);
});

const lightboxSrc = ref("");

function openImageLightbox(src) {
  if (src) lightboxSrc.value = src;
}

function closeImageLightbox() {
  lightboxSrc.value = "";
}

function normalizeNum(v) {
  if (v === null || v === undefined || v === "") return "";
  return String(v);
}

function openEdit(v) {
  editError.value = "";
  editingVehicle.value = v;
  editForm.value = {
    title: v.title || "",
    modelName: v.model_name || "",
    price: normalizeNum(v.price),
    mileageKm: normalizeNum(v.mileage_km),
    transferCount: normalizeNum(v.transfer_count),
    tradeQuotaTotal: normalizeNum(v.trade_quota_total ?? v.trade_quota_remaining),
    vehicleTagsText: (v.vehicle_tags || []).join(","),
    description: v.description || "",
  };
  showEdit.value = true;
}

function closeEdit() {
  showEdit.value = false;
  editError.value = "";
  closeImageLightbox();
}

async function saveEdit() {
  if (!editingVehicle.value) return;
  saving.value = true;
  editError.value = "";
  try {
    const payload = {
      title: editForm.value.title,
      modelName: editForm.value.modelName,
      price: editForm.value.price === "" ? null : editForm.value.price,
      mileageKm: editForm.value.mileageKm === "" ? null : editForm.value.mileageKm,
      transferCount: editForm.value.transferCount === "" ? null : editForm.value.transferCount,
      description: editForm.value.description,
      vehicleTags:
        editForm.value.vehicleTagsText.trim() === ""
          ? []
          : editForm.value.vehicleTagsText
              .split(",")
              .map((s) => s.trim())
              .filter(Boolean),
      tradeQuotaTotal: editForm.value.tradeQuotaTotal === "" ? null : editForm.value.tradeQuotaTotal,
    };
    await updateMyVehicle({ vehicleId: editingVehicle.value.id, payload });
    closeEdit();
    await load();
  } catch (e) {
    editError.value = e?.response?.data?.error || e.message || "保存失败";
  } finally {
    saving.value = false;
  }
}

async function load() {
  if (!props.user) {
    error.value = "请先登录";
    return;
  }
  loading.value = true;
  error.value = "";
  try {
    const [data, recycleData] = await Promise.all([listMyVehicles(), listMyRecycledVehicles()]);
    items.value = data.items || [];
    recycleItems.value = recycleData.items || [];
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "加载失败";
  } finally {
    loading.value = false;
  }
}

async function offline(vehicleId) {
  error.value = "";
  try {
    await offlineMyVehicle(vehicleId);
    await load();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "下架失败";
  }
}

async function online(vehicleId) {
  error.value = "";
  try {
    await onlineMyVehicle(vehicleId);
    await load();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "上架失败";
  }
}

async function removeVehicle(vehicleId) {
  error.value = "";
  if (!window.confirm("确认删除该车辆？删除后将进入回收站，30天内可恢复。")) return;
  try {
    await deleteMyVehicle(vehicleId);
    await load();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "删除失败";
  }
}

async function restoreVehicle(vehicleId) {
  error.value = "";
  try {
    await restoreMyVehicle(vehicleId);
    await load();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "恢复失败";
  }
}

function formatDateTime(s) {
  if (!s) return "";
  const d = new Date(s);
  if (Number.isNaN(d.getTime())) return s;
  return d.toLocaleString("zh-CN", { hour12: false });
}

onMounted(load);
</script>

