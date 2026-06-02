<template>
  <div style="max-width:980px;">
    <h2 style="margin-bottom:12px;">个人中心</h2>

    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">
      <div style="border:1px solid #eee;border-radius:12px;padding:14px;">
        <div style="font-weight:700;margin-bottom:8px;">个人信息</div>
        <div style="color:#666;font-size:13px;line-height:1.8;">
          名称：{{ user?.displayName || user?.username || "-" }} <br />
        </div>

        <div style="margin-top:12px;display:flex;gap:10px;flex-wrap:wrap;">
          <label style="flex:1;min-width:200px;">
            名称
            <input v-model="form.displayName" style="width:100%;padding:8px;margin-top:6px;" placeholder="用于展示的名称" />
          </label>
          <label style="flex:1;min-width:200px;">
            手机号
            <input v-model="form.phone" style="width:100%;padding:8px;margin-top:6px;" placeholder="用于接收交易/交付信息" />
          </label>
          <div style="display:flex;align-items:flex-end;">
            <button @click="saveProfile" style="padding:10px 14px;">保存</button>
          </div>
        </div>
        <div v-if="profileMsg" style="margin-top:10px;color:#666;font-size:13px;">{{ profileMsg }}</div>
      </div>

      <div style="border:1px solid #eee;border-radius:12px;padding:14px;">
        <div style="font-weight:700;margin-bottom:8px;">快捷入口</div>
        <div style="display:flex;flex-direction:column;gap:10px;">
          <router-link class="cardlink" to="/transactions" v-if="user && user.role === 'USER'">
            <div style="font-weight:700;margin-bottom:4px;">交易记录查询</div>
            <div style="color:#666;font-size:13px;">查看待付款/待确认/已完成</div>
          </router-link>
          <router-link class="cardlink" to="/favorites" v-if="user && user.role === 'USER'">
            <div style="font-weight:700;margin-bottom:4px;">车辆收藏</div>
            <div style="color:#666;font-size:13px;">收藏/取消收藏车辆</div>
          </router-link>
        </div>
      </div>

      <div style="grid-column:span 2;border:1px solid #eee;border-radius:12px;padding:14px;">
        <div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;">
          <div>
            <div style="font-weight:700;margin-bottom:8px;">待处理交易</div>
            <div style="color:#666;font-size:13px;">可在这里直接操作待付款/待响应订单。</div>
          </div>
          <router-link
            v-if="user && user.role === 'USER'"
            to="/transactions"
            style="color:#2b6cff;font-size:13px;text-decoration:none;align-self:center;"
          >
            去交易记录
          </router-link>
        </div>

        <div style="margin-top:12px;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px;">
          <div v-if="pendingTx.length===0" style="color:#666;font-size:13px;">暂无待处理交易</div>
          <div v-for="t in pendingTx" :key="t.id" style="border:1px solid #f0f0f0;border-radius:10px;padding:12px;background:#fff;">
            <div style="font-weight:700;margin-bottom:6px;">{{ t.vehicle?.title || "车辆" }}</div>
            <div style="color:#666;font-size:13px;line-height:1.7;">
              状态：{{ t.status }}<br />
              应付金额：{{ t.payment?.payable_amount || "0" }} 元<br />
              交易时间：{{ formatDate(t.requested_at) }}
            </div>
            <div style="margin-top:10px;display:flex;gap:10px;flex-wrap:wrap;">
              <button v-if="t.status==='REQUESTED'" @click="cancelTx(t.id)" style="padding:8px 12px;">取消交易</button>
              <button v-if="t.status==='PENDING_PAYMENT'" @click="payTx(t.id)" style="padding:8px 12px;">确认支付（模拟）</button>
            </div>
          </div>
        </div>
      </div>

      <div style="grid-column:span 2;border:1px solid #eee;border-radius:12px;padding:14px;">
        <div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;">
          <div>
            <div style="font-weight:700;margin-bottom:8px;">收藏车辆列表</div>
            <div style="color:#666;font-size:13px;">快速查看你收藏的车辆（最多展示6条）</div>
          </div>
          <router-link v-if="user && user.role === 'USER'" to="/favorites" style="color:#2b6cff;font-size:13px;text-decoration:none;">
            查看全部
          </router-link>
        </div>

        <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px;">
          <div v-if="favoritePreview.length===0" style="color:#666;font-size:13px;">暂无收藏车辆</div>
          <div
            v-for="f in favoritePreview"
            :key="f.vehicle.id"
            style="border:1px solid #f0f0f0;border-radius:10px;padding:12px;"
          >
            <div style="font-weight:700;margin-bottom:6px;">{{ f.vehicle.title }}</div>
            <div style="color:#666;font-size:13px;margin-bottom:10px;">价格：{{ f.vehicle.price }} 元｜里程：{{ f.vehicle.mileage_km }} km</div>
            <button @click="goVehicle(f.vehicle.id)" style="padding:8px 12px;">查看详情</button>
          </div>
        </div>
      </div>

      <div style="grid-column:span 2;border:1px solid #eee;border-radius:12px;padding:14px;">
        <div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;">
          <div>
            <div style="font-weight:700;margin-bottom:8px;">收货地址管理</div>
            <!-- <div style="color:#666;font-size:13px;">交易交付阶段商家确认交付时使用（MVP：前端本地保存）</div> -->
            <div style="color:#666;font-size:13px;">交易交付阶段商家确认交付时使用</div>
          </div>
          <div style="color:#666;font-size:13px;">当前地址数量：{{ addresses.length }}</div>
        </div>

        <div style="margin-top:12px;display:grid;grid-template-columns:1fr 1fr;gap:12px;">
          <label>
            收货人
            <input v-model="addrForm.receiverName" style="width:100%;padding:8px;margin-top:6px;" placeholder="例如：张三" />
          </label>
          <label>
            联系电话
            <input v-model="addrForm.phone" style="width:100%;padding:8px;margin-top:6px;" placeholder="例如：138****8888" />
          </label>
          <label>
            省
            <input v-model="addrForm.province" style="width:100%;padding:8px;margin-top:6px;" placeholder="例如：北京市" />
          </label>
          <label>
            市
            <input v-model="addrForm.city" style="width:100%;padding:8px;margin-top:6px;" placeholder="例如：北京市" />
          </label>
          <label style="grid-column:span 2;">
            详细地址
            <input v-model="addrForm.detail" style="width:100%;padding:8px;margin-top:6px;" placeholder="例如：XX区XX路XX号" />
          </label>
        </div>

        <div style="margin-top:12px;display:flex;gap:10px;flex-wrap:wrap;">
          <button @click="addOrUpdateAddress" style="padding:10px 14px;">
            {{ editingIndex == null ? "添加地址" : "保存修改" }}
          </button>
          <button @click="resetAddressForm" style="padding:10px 14px;" v-if="editingIndex != null">
            取消编辑
          </button>
        </div>

        <div style="margin-top:14px;display:flex;flex-direction:column;gap:10px;">
          <div v-if="addresses.length===0" style="color:#666;font-size:13px;">暂无地址</div>
          <div v-for="(a, idx) in addresses" :key="idx" style="border:1px solid #f0f0f0;border-radius:10px;padding:10px;">
            <div style="font-weight:700;">
              {{ a.receiverName }}（{{ a.phone }}）
            </div>
            <div style="color:#666;font-size:13px;margin-top:4px;line-height:1.6;">
              {{ a.province }} {{ a.city }} {{ a.detail }}
            </div>
            <div style="margin-top:10px;display:flex;gap:10px;flex-wrap:wrap;">
              <button @click="startEdit(idx)" style="padding:6px 10px;">编辑</button>
              <button @click="removeAddress(idx)" style="padding:6px 10px;">删除</button>
            </div>
          </div>
        </div>
      </div>

      <div style="grid-column:span 2;border:1px solid #eee;border-radius:12px;padding:14px;">
        <div style="font-weight:700;margin-bottom:8px;">浏览历史</div>
        <!-- <div style="color:#666;font-size:13px;margin-bottom:12px;">记录你最近查看的车辆（前端本地保存）</div> -->
        <div style="color:#666;font-size:13px;margin-bottom:12px;">记录你最近查看的车辆</div>

        <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px;">
          <div v-for="h in browseHistory" :key="h.vehicleId" style="border:1px solid #eee;border-radius:10px;padding:12px;">
            <div style="font-weight:700;margin-bottom:6px;">{{ h.title }}</div>
            <div style="color:#666;font-size:13px;margin-bottom:8px;">价格：{{ h.price }} 元｜里程：{{ h.mileage_km }} km</div>
            <button @click="goVehicle(h.vehicleId)" style="padding:8px 12px;">查看</button>
          </div>
        </div>
        <div v-if="browseHistory.length===0" style="color:#666;font-size:13px;margin-top:12px;">暂无浏览历史</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from "vue";
import { useRouter } from "vue-router";
import { cancelTransaction, listFavorites, listMyTransactions, payTransaction, updateProfile } from "../api";

const props = defineProps({ user: Object });
const router = useRouter();

const form = reactive({
  displayName: "",
  phone: ""
});
const profileMsg = ref("");

const storageAddrKey = () => `trading_addresses_${props.user?.user_id || ""}`;
const storageBrowseKey = () => `trading_browse_${props.user?.user_id || ""}`;

const addresses = ref([]);
const browseHistory = ref([]);
const favoritePreview = ref([]);
const pendingTx = ref([]);

const addrForm = reactive({
  receiverName: "",
  phone: "",
  province: "",
  city: "",
  detail: ""
});

const editingIndex = ref(null);

function formatDate(value) {
  if (!value) return "-";
  const d = new Date(value);
  if (!Number.isFinite(d.getTime())) return value;
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  const hh = String(d.getHours()).padStart(2, "0");
  const mm = String(d.getMinutes()).padStart(2, "0");
  return `${y}-${m}-${day} ${hh}:${mm}`;
}

function loadLocal() {
  if (!props.user) return;
  const k1 = storageAddrKey();
  const k2 = storageBrowseKey();
  addresses.value = JSON.parse(localStorage.getItem(k1) || "[]");
  browseHistory.value = JSON.parse(localStorage.getItem(k2) || "[]");
}

function persistAddresses() {
  if (!props.user) return;
  localStorage.setItem(storageAddrKey(), JSON.stringify(addresses.value));
}

function persistBrowse() {
  if (!props.user) return;
  localStorage.setItem(storageBrowseKey(), JSON.stringify(browseHistory.value));
}

function resetAddressForm() {
  editingIndex.value = null;
  addrForm.receiverName = "";
  addrForm.phone = "";
  addrForm.province = "";
  addrForm.city = "";
  addrForm.detail = "";
}

function validateAddress() {
  if (!addrForm.receiverName.trim()) return "请输入收货人";
  if (!addrForm.phone.trim()) return "请输入联系电话";
  if (!addrForm.detail.trim()) return "请输入详细地址";
  return "";
}

function addOrUpdateAddress() {
  const msg = validateAddress();
  if (msg) {
    profileMsg.value = msg;
    return;
  }
  const addr = {
    receiverName: addrForm.receiverName.trim(),
    phone: addrForm.phone.trim(),
    province: addrForm.province.trim(),
    city: addrForm.city.trim(),
    detail: addrForm.detail.trim()
  };
  if (editingIndex.value == null) {
    addresses.value.unshift(addr);
  } else {
    addresses.value[editingIndex.value] = addr;
  }
  addresses.value = addresses.value.slice(0, 10);
  persistAddresses();
  profileMsg.value = "已保存地址";
  resetAddressForm();
}

function startEdit(idx) {
  editingIndex.value = idx;
  const a = addresses.value[idx];
  addrForm.receiverName = a.receiverName || "";
  addrForm.phone = a.phone || "";
  addrForm.province = a.province || "";
  addrForm.city = a.city || "";
  addrForm.detail = a.detail || "";
}

function removeAddress(idx) {
  addresses.value.splice(idx, 1);
  persistAddresses();
  profileMsg.value = "已删除地址";
  if (editingIndex.value === idx) resetAddressForm();
}

async function saveProfile() {
  profileMsg.value = "";
  if (!props.user) return;
  try {
    await updateProfile({ phone: form.phone, displayName: form.displayName });
    profileMsg.value = "个人信息已保存";
  } catch (e) {
    profileMsg.value = e?.response?.data?.error || e.message || "保存失败";
  }
}

function goVehicle(vehicleId) {
  router.push(`/vehicles/${vehicleId}`);
}

onMounted(() => {
  if (props.user) {
    form.displayName = props.user.displayName || props.user.username || "";
    form.phone = props.user.phone || "";
    loadLocal();
    loadFavorites();
    loadTransactions();
  }
});

async function loadFavorites() {
  if (!props.user) return;
  try {
    const data = await listFavorites();
    favoritePreview.value = (data.items || []).slice(0, 6);
  } catch {
    favoritePreview.value = [];
  }
}

async function loadTransactions() {
  if (!props.user) return;
  try {
    const data = await listMyTransactions();
    const list = data.items || [];
    pendingTx.value = list
      .filter((t) => ["REQUESTED", "PENDING_PAYMENT"].includes(t.status))
      .slice(0, 4);
  } catch {
    pendingTx.value = [];
  }
}

async function cancelTx(id) {
  profileMsg.value = "";
  try {
    await cancelTransaction(id);
    await loadTransactions();
  } catch (e) {
    profileMsg.value = e?.response?.data?.error || e.message || "取消失败";
  }
}

async function payTx(id) {
  profileMsg.value = "";
  try {
    await payTransaction({ transactionId: id });
    await loadTransactions();
  } catch (e) {
    profileMsg.value = e?.response?.data?.error || e.message || "支付失败";
  }
}
</script>

<style>
.cardlink {
  display: block;
  border: 1px solid #eee;
  border-radius: 10px;
  padding: 14px;
  text-decoration: none;
  color: inherit;
  background: #fff;
}
.cardlink:hover {
  border-color: #ddd;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}
</style>

