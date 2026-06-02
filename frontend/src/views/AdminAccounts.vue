<template>
  <div style="max-width:980px;">
    <h2 style="margin-bottom:12px;">账号权限管理（管理员）</h2>

    <div v-if="error" style="color:#c00;margin-bottom:12px;">{{ error }}</div>

    <div style="display:flex;gap:12px;flex-wrap:wrap;align-items:flex-end;margin-bottom:12px;">
      <label style="flex:1;min-width:220px;">
        关键词（用户名）
        <input v-model="filters.keyword" class="input" placeholder="例如：buyer / merchant" />
      </label>
      <label style="min-width:180px;">
        角色
        <select v-model="filters.role" class="input">
          <option value="">全部</option>
          <option value="USER">USER</option>
          <option value="MERCHANT">MERCHANT</option>
          <option value="ADMIN">ADMIN</option>
        </select>
      </label>
      <label style="min-width:180px;">
        启用状态
        <select v-model="filters.isActive" class="input">
          <option value="">全部</option>
          <option value="true">已启用</option>
          <option value="false">已禁用</option>
        </select>
      </label>
      <button class="btn-primary" @click="load">查询</button>
    </div>

    <div style="margin-bottom:12px;">
      <button class="btn-primary" @click="openCreateModal">新增账户</button>
    </div>

    <div
      v-if="showCreateModal"
      style="position:fixed;inset:0;background:rgba(0,0,0,0.35);display:flex;align-items:center;justify-content:center;z-index:999;"
      @click="closeCreateModal"
    >
      <div
        style="width:min(860px, 92vw);background:#fff;border-radius:14px;padding:18px;box-shadow:0 10px 30px rgba(0,0,0,0.18);"
        @click.stop
      >
        <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:12px;">
          <div style="font-weight:800;">新增账户</div>
          <button class="btn-ghost" style="padding:6px 10px;" @click="closeCreateModal">关闭</button>
        </div>

        <div style="display:flex;gap:12px;flex-wrap:wrap;align-items:flex-end;">
          <label style="flex:1;min-width:220px;">
            用户名
            <input v-model="createForm.username" class="input" placeholder="用于登录的账号（username）" />
          </label>
          <label style="flex:1;min-width:220px;">
            密码
            <input v-model="createForm.password" class="input" type="password" placeholder="登录密码" />
          </label>
          <label style="min-width:200px;">
            角色
            <select v-model="createForm.role" class="input">
              <option value="USER">USER</option>
              <option value="MERCHANT">MERCHANT</option>
              <option value="ADMIN">ADMIN</option>
            </select>
          </label>
          <label style="min-width:200px;">
            手机号
            <input v-model="createForm.phone" class="input" placeholder="可选" />
          </label>
          <label style="min-width:160px;">
            启用状态
            <select v-model="createForm.isActive" class="input">
              <option value="true">已启用</option>
              <option value="false">已禁用</option>
            </select>
          </label>
        </div>

        <div v-if="createError" style="color:#c00;margin-top:10px;">{{ createError }}</div>

        <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:14px;">
          <button class="btn-ghost" style="padding:10px 14px;" @click="closeCreateModal">取消</button>
          <button class="btn-primary" style="padding:10px 14px;" @click="createAccount">创建</button>
        </div>
      </div>
    </div>

    <div v-if="loading">加载中...</div>
    <div v-else>
      <table style="width:100%;border-collapse:collapse;">
        <thead>
          <tr>
            <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">ID</th>
            <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">用户名</th>
            <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">角色</th>
            <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">手机号</th>
            <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">状态</th>
            <th style="border-bottom:1px solid #eee;text-align:left;padding:8px;">操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(u, idx) in items" :key="u.id">
            <td style="border-bottom:1px solid #f3f3f3;padding:8px;">{{ idx + 1 }}</td>
            <td style="border-bottom:1px solid #f3f3f3;padding:8px;">{{ u.username }}</td>
            <td style="border-bottom:1px solid #f3f3f3;padding:8px;">
              <select v-model="editRole[u.id]" class="input" style="padding:6px 8px;border-radius:10px;">
                <option value="USER">USER</option>
                <option value="MERCHANT">MERCHANT</option>
                <option value="ADMIN">ADMIN</option>
              </select>
            </td>
            <td style="border-bottom:1px solid #f3f3f3;padding:8px;">
              <input v-model="editPhone[u.id]" class="input" style="padding:6px 8px;border-radius:10px;" />
            </td>
            <td style="border-bottom:1px solid #f3f3f3;padding:8px;">
              <span v-if="u.is_active" style="color:#059669;font-weight:800;">启用</span>
              <span v-else style="color:#b91c1c;font-weight:800;">禁用</span>
            </td>
            <td style="border-bottom:1px solid #f3f3f3;padding:8px;white-space:nowrap;">
              <button class="btn-ghost" style="padding:8px 12px;" @click="save(u)">保存</button>
              <button
                class="btn-ghost"
                style="padding:8px 12px;margin-left:8px;"
                @click="toggleActive(u)"
              >
                {{ u.is_active ? "禁用" : "启用" }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>

      <div v-if="items.length===0" style="margin-top:12px;color:#666;">暂无账号</div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from "vue";
import { adminListUsers, adminUpdateUser, adminCreateUser } from "../api";

defineProps({ user: Object });

const loading = ref(false);
const error = ref("");
const createError = ref("");
const items = ref([]);
const showCreateModal = ref(false);

const filters = reactive({
  keyword: "",
  role: "",
  isActive: ""
});

const editRole = reactive({});
const editPhone = reactive({});

const createForm = reactive({
  username: "",
  password: "",
  role: "USER",
  phone: "",
  isActive: "true",
});

function resetCreateForm() {
  createForm.username = "";
  createForm.password = "";
  createForm.role = "USER";
  createForm.phone = "";
  createForm.isActive = "true";
  createError.value = "";
}

function openCreateModal() {
  resetCreateForm();
  showCreateModal.value = true;
}

function closeCreateModal() {
  showCreateModal.value = false;
  createError.value = "";
}

function initEdits() {
  for (const u of items.value) {
    if (!editRole[u.id]) editRole[u.id] = u.role || "USER";
    if (editPhone[u.id] === undefined) editPhone[u.id] = u.phone || "";
  }
}

async function load() {
  loading.value = true;
  error.value = "";
  try {
    const data = await adminListUsers({
      keyword: filters.keyword || undefined,
      role: filters.role || undefined,
      isActive: filters.isActive || undefined
    });
    items.value = data.items || [];
    initEdits();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "加载失败";
  } finally {
    loading.value = false;
  }
}

async function save(u) {
  error.value = "";
  try {
    await adminUpdateUser({
      userId: u.id,
      payload: {
        role: editRole[u.id],
        phone: editPhone[u.id]
      }
    });
    await load();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "保存失败";
  }
}

async function toggleActive(u) {
  error.value = "";
  try {
    await adminUpdateUser({
      userId: u.id,
      payload: { isActive: !u.is_active }
    });
    await load();
  } catch (e) {
    error.value = e?.response?.data?.error || e.message || "操作失败";
  }
}

async function createAccount() {
  createError.value = "";
  if (!createForm.username || !createForm.password) {
    createError.value = "用户名和密码不能为空";
    return;
  }
  try {
    await adminCreateUser({
      username: createForm.username,
      password: createForm.password,
      role: createForm.role,
      phone: createForm.phone || "",
      isActive: createForm.isActive,
    });
    showCreateModal.value = false;
    resetCreateForm();
    await load();
  } catch (e) {
    createError.value = e?.response?.data?.error || e.message || "创建失败";
  }
}

onMounted(load);
</script>

