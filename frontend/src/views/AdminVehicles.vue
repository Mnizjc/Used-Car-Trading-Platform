<template>
  <div style="max-width:980px;">
    <h2 style="margin-bottom:12px;">管理员车辆审核</h2>
    <div v-if="error" style="color:#c00;margin-bottom:12px;">{{ error }}</div>

    <div v-if="loading">加载中...</div>
    <div v-else>
      <div style="margin-bottom:12px;color:#666;font-size:13px;">
        说明：只要点击“通过审核”，车辆就会进入用户可搜索的状态（APPROVED）。
      </div>

      <table style="width:100%;border-collapse:collapse;">
        <thead>
          <tr>
            <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">ID</th>
            <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">标题</th>
            <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">商家</th>
            <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">价格</th>
            <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">状态</th>
            <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="v in items" :key="v.id">
            <td style="border-bottom:1px solid #f3f3f3;padding:8px;">{{ v.id }}</td>
            <td style="border-bottom:1px solid #f3f3f3;padding:8px;">{{ v.title }}</td>
            <td style="border-bottom:1px solid #f3f3f3;padding:8px;">{{ v.merchant_username }}</td>
            <td style="border-bottom:1px solid #f3f3f3;padding:8px;">{{ v.price }}</td>
            <td style="border-bottom:1px solid #f3f3f3;padding:8px;">{{ v.status }}</td>
            <td style="border-bottom:1px solid #f3f3f3;padding:8px;">
              <button v-if="v.status !== 'APPROVED'" style="padding:6px 10px;margin-right:8px;" @click="approve(v.id)">
                通过审核
              </button>
              <button style="padding:6px 10px;margin-right:8px;" @click="offline(v.id)" :disabled="v.status==='OFFLINE'">
                下架
              </button>
              <button style="padding:6px 10px;color:#b91c1c;" @click="removeVehicle(v.id)">
                删除
              </button>
            </td>
          </tr>
        </tbody>
      </table>

      <div v-if="items.length===0" style="margin-top:12px;color:#666;">暂无车辆</div>

      <div style="margin-top:18px;border-top:1px dashed #e5e7eb;padding-top:12px;">
        <div style="font-weight:900;margin-bottom:8px;">回收站（30天内可恢复）</div>
        <div v-if="recycleItems.length===0" style="color:#6b7280;font-size:13px;">暂无已删除车辆</div>
        <table v-else style="width:100%;border-collapse:collapse;">
          <thead>
            <tr>
              <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">ID</th>
              <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">标题</th>
              <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">商家</th>
              <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">永久删除时间</th>
              <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="v in recycleItems" :key="`recycle-${v.id}`">
              <td style="border-bottom:1px solid #f3f3f3;padding:8px;">{{ v.id }}</td>
              <td style="border-bottom:1px solid #f3f3f3;padding:8px;">{{ v.title }}</td>
              <td style="border-bottom:1px solid #f3f3f3;padding:8px;">{{ v.merchant_username }}</td>
              <td style="border-bottom:1px solid #f3f3f3;padding:8px;">{{ formatDateTime(v.delete_after) || "-" }}</td>
              <td style="border-bottom:1px solid #f3f3f3;padding:8px;">
                <button style="padding:6px 10px;" @click="restoreVehicle(v.id)">恢复</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from "vue";
import { adminListVehicles, adminApproveVehicle, adminOfflineVehicle, adminDeleteVehicle, adminListRecycledVehicles, adminRestoreVehicle } from "../api";

const loading = ref(false);
const error = ref("");
const items = ref([]);
const recycleItems = ref([]);

async function load() {
  error.value = "";
  loading.value = true;
  try {
    const [data, recycleData] = await Promise.all([adminListVehicles(), adminListRecycledVehicles()]);
    items.value = data.items || [];
    recycleItems.value = recycleData.items || [];
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "加载失败";
  } finally {
    loading.value = false;
  }
}

async function approve(id) {
  error.value = "";
  try {
    await adminApproveVehicle(id);
    await load();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "审核失败";
  }
}

async function offline(id) {
  error.value = "";
  try {
    await adminOfflineVehicle(id);
    await load();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "下架失败";
  }
}

async function removeVehicle(id) {
  error.value = "";
  if (!window.confirm("确认删除该车辆？删除后将进入回收站，30天内可恢复。")) return;
  try {
    await adminDeleteVehicle(id);
    await load();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "删除失败";
  }
}

async function restoreVehicle(id) {
  error.value = "";
  try {
    await adminRestoreVehicle(id);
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

