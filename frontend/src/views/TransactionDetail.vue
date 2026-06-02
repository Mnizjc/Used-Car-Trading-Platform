<template>
  <div>
    <h2 style="margin-bottom:6px;">交易详情</h2>
    <div v-if="error" style="color:#c00;margin-bottom:12px;">{{ error }}</div>
    <div v-if="loading">加载中...</div>

    <div v-else-if="transaction">
      <div style="border:1px solid #eee;border-radius:10px;padding:12px;margin-bottom:12px;">
        <div style="font-weight:700;margin-bottom:6px;">
          {{ transaction.vehicle?.title }}
        </div>
        <div style="color:#666;font-size:13px;margin-bottom:4px;">
          状态：{{ transaction.status }}
        </div>

        <div v-if="transaction.reject_reason" style="margin-top:8px;color:#c00;font-size:13px;">
          原因：{{ transaction.reject_reason }}
        </div>

        <div style="margin-top:10px;">
          <div style="font-weight:600;margin-bottom:6px;">应付金额（活动不叠加，已固化快照）</div>
          <div style="font-size:14px;">车辆原价：{{ transaction.payment.vehicle_price_snapshot }} 元</div>
          <div style="font-size:14px;">优惠金额：{{ transaction.payment.discount_amount }} 元</div>
          <div style="font-size:16px;font-weight:800;">应付金额：{{ transaction.payment.payable_amount }} 元</div>
          <div style="font-size:12px;color:#666;margin-top:6px;">
            活动：{{ transaction.payment.promotion_name || "无活动" }}
          </div>
        </div>
      </div>

      <div v-if="contract" style="border:1px solid #eee;border-radius:10px;padding:12px;margin-bottom:12px;">
        <div style="font-weight:700;margin-bottom:6px;">合同信息</div>
        <div style="color:#666;font-size:13px;line-height:1.8;">
          合同状态：{{ contract.status }}<br />
          合同标题：{{ contract.contract_title }}<br />
          生成时间：{{ formatDate(contract.created_at) }}
        </div>
        <div style="margin-top:10px;color:#666;font-size:13px;white-space:pre-wrap;">
          合同快照：{{ stringify(contract.contract_meta) }}
        </div>
      </div>

      <div style="display:flex;gap:12px;flex-wrap:wrap;">
        <div style="flex:1;min-width:260px;">
          <div style="font-weight:700;margin-bottom:6px;">交易时间线</div>
          <div style="border:1px solid #eee;border-radius:10px;padding:12px;">
            <div style="margin-bottom:8px;">申请中：{{ formatDate(transaction.requested_at) }}</div>
            <div v-if="transaction.responded_at" style="margin-bottom:8px;">商家已响应：{{ formatDate(transaction.responded_at) }}</div>
            <div v-if="transaction.payment.paid_at" style="margin-bottom:8px;">已付款：{{ formatDate(transaction.payment.paid_at) }}</div>
            <div v-if="transaction.delivery.delivered_at" style="margin-bottom:8px;">已交付：{{ formatDate(transaction.delivery.delivered_at) }}</div>
            <div v-if="transaction.status === 'REQUESTED'" style="color:#666;font-size:12px;">
              超时自动取消：剩余 {{ remainingText }}
            </div>
          </div>
        </div>

        <div style="width:320px;max-width:100%;">
          <div style="font-weight:700;margin-bottom:6px;">操作</div>
          <div style="border:1px solid #eee;border-radius:10px;padding:12px;">
            <div style="display:flex;flex-direction:column;gap:10px;">
              <div v-if="canUserCancel">
                <button @click="cancel" style="padding:10px;">取消交易</button>
              </div>

              <div v-if="canMerchantReject">
                <textarea
                  v-model="rejectReason"
                  placeholder="拒绝原因（必填）"
                  style="width:100%;height:76px;padding:8px;"
                ></textarea>
                <button @click="rejectNow" style="padding:10px;" :disabled="!rejectReason.trim()">拒绝交易</button>
              </div>

              <div v-if="canMerchantAccept">
                <button @click="acceptNow" style="padding:10px;">商家确认接受</button>
              </div>

              <div v-if="canUserPay">
                <button @click="payNow" style="padding:10px;">确认支付（模拟）</button>
              </div>

              <div v-if="canMerchantConfirmDelivery">
                <button @click="confirmDeliveryNow" style="padding:10px;">商家确认交付</button>
              </div>

              <div v-if="!anyAction" style="color:#666;font-size:12px;">
                当前状态不可操作
              </div>

              <div v-if="transaction.status === 'REQUESTED'" style="font-size:12px;color:#666;">
                提醒：商家未接受前你可以取消；一旦商家接受进入支付/交付流程将无法取消。
              </div>
            </div>
          </div>
        </div>
      </div>

      <div style="margin-top:12px;">
        <button @click="$router.push('/')" style="padding:8px 12px;">返回车辆列表</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import {
  acceptTransaction,
  cancelTransaction,
  confirmDelivery as confirmDeliveryApi,
  getContractDetail,
  getTransactionDetail,
  payTransaction,
  rejectTransaction
} from "../api";

const props = defineProps({ user: Object });
const route = useRoute();
const router = useRouter();

const loading = ref(false);
const error = ref("");
const transaction = ref(null);

const rejectReason = ref("");
const remainingText = ref("—");
let timer = null;
const contract = ref(null);

function parseIso(s) {
  if (!s) return null;
  return new Date(s.replace(" ", "T"));
}

function tickRemaining() {
  if (!transaction.value || transaction.value.status !== "REQUESTED") return;
  const expires = parseIso(transaction.value.expires_at);
  if (!expires) return;
  const ms = expires.getTime() - Date.now();
  if (ms <= 0) {
    remainingText.value = "已超时";
    return;
  }
  const totalMinutes = Math.floor(ms / 60000);
  const hours = Math.floor(totalMinutes / 60);
  const minutes = totalMinutes % 60;
  remainingText.value = `${hours}小时${minutes}分`;
}

function stringify(obj) {
  try {
    return JSON.stringify(obj);
  } catch {
    return String(obj);
  }
}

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

async function load() {
  const id = route.params.id;
  loading.value = true;
  error.value = "";
  try {
    const data = await getTransactionDetail(id);
    transaction.value = data.transaction;
    try {
      const cd = await getContractDetail(id);
      contract.value = cd.contract || null;
    } catch {
      contract.value = null;
    }
    rejectReason.value = "";
    tickRemaining();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "加载失败";
  } finally {
    loading.value = false;
  }
}

const canUserCancel = computed(() => {
  return props.user && transaction.value && transaction.value.status === "REQUESTED" && transaction.value.user_id === props.user.user_id;
});

const canUserPay = computed(() => {
  return props.user && transaction.value && transaction.value.status === "PENDING_PAYMENT" && transaction.value.user_id === props.user.user_id;
});

const canMerchantAccept = computed(() => {
  return props.user && transaction.value && props.user.role === "MERCHANT" && transaction.value.status === "REQUESTED" && transaction.value.merchant_id === props.user.user_id;
});

const canMerchantReject = computed(() => {
  return props.user && transaction.value && props.user.role === "MERCHANT" && transaction.value.status === "REQUESTED" && transaction.value.merchant_id === props.user.user_id;
});

const canMerchantConfirmDelivery = computed(() => {
  return props.user && transaction.value && props.user.role === "MERCHANT" && transaction.value.status === "PENDING_DELIVERY" && transaction.value.merchant_id === props.user.user_id;
});

const anyAction = computed(() => canUserCancel.value || canUserPay.value || canMerchantAccept.value || canMerchantReject.value || canMerchantConfirmDelivery.value);

async function cancel() {
  try {
    await cancelTransaction(transaction.value.id);
    await load();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "取消失败";
  }
}

async function acceptNow() {
  try {
    await acceptTransaction(transaction.value.id);
    await load();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "接受失败";
  }
}

async function rejectNow() {
  try {
    await rejectTransaction({ transactionId: transaction.value.id, reason: rejectReason.value });
    await load();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "拒绝失败";
  }
}

async function payNow() {
  try {
    await payTransaction({ transactionId: transaction.value.id });
    await load();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "支付失败";
  }
}

async function confirmDeliveryNow() {
  try {
    await confirmDeliveryApi({ transactionId: transaction.value.id });
    await load();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "交付失败";
  }
}

onMounted(() => {
  load();
  timer = setInterval(tickRemaining, 1000);
});

onUnmounted(() => {
  if (timer) clearInterval(timer);
});
</script>

