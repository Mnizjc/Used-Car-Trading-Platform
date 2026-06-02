import axios from "axios";

const TOKEN_KEY = "api_token";

const api = axios.create({
  baseURL: "/api",
  withCredentials: false
});

function getToken() {
  return sessionStorage.getItem(TOKEN_KEY) || "";
}

function setToken(token) {
  if (token) sessionStorage.setItem(TOKEN_KEY, token);
}

function clearToken() {
  sessionStorage.removeItem(TOKEN_KEY);
}

api.interceptors.request.use((config) => {
  const token = getToken();
  if (token) {
    config.headers = config.headers || {};
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export async function me() {
  const { data } = await api.get("/me");
  return data;
}

export async function updateProfile({ phone, displayName }) {
  const payload = {};
  if (phone !== undefined) payload.phone = phone;
  if (displayName !== undefined) payload.displayName = displayName;
  const { data } = await api.post("/me/profile", payload);
  return data;
}

export async function listAddresses() {
  const { data } = await api.get("/addresses");
  return data;
}

export async function saveAddress(payload) {
  const { data } = await api.post("/addresses", payload);
  return data;
}

export async function deleteAddress(addressId) {
  const { data } = await api.delete(`/addresses/${addressId}`);
  return data;
}

export async function listBrowsingHistory() {
  const { data } = await api.get("/browsing-history");
  return data;
}

export async function login({ username, password }) {
  clearToken();
  const { data } = await api.post("/auth/login", { username, password });
  setToken(data.token || "");
  return data;
}

export async function logout() {
  const { data } = await api.post("/auth/logout");
  clearToken();
  return data;
}

export async function register({ username, password, role }) {
  const { data } = await api.post("/auth/register", { username, password, role });
  return data;
}

export async function listVehicles(params = {}) {
  const { data } = await api.get("/vehicles", { params });
  return data;
}

export async function getVehicle(vehicleId) {
  const { data } = await api.get(`/vehicles/${vehicleId}`);
  return data;
}

export async function listFavorites() {
  const { data } = await api.get("/favorites");
  return data;
}

export async function addFavorite(vehicleId) {
  const { data } = await api.post(`/favorites/${vehicleId}`);
  return data;
}

export async function removeFavorite(vehicleId) {
  const { data } = await api.post(`/favorites/${vehicleId}/delete`);
  return data;
}

export async function createTransaction({ vehicleId }) {
  const { data } = await api.post("/transactions", { vehicleId });
  return data;
}

export async function getTransactionDetail(transactionId) {
  const { data } = await api.get(`/transactions/${transactionId}`);
  return data;
}

export async function getContractDetail(transactionId) {
  const { data } = await api.get(`/contracts/${transactionId}`);
  return data;
}

export async function listMyTransactions() {
  const { data } = await api.get("/transactions/list");
  return data;
}

export async function publishVehicle(payload) {
  const { data } = await api.post("/vehicles/create", payload);
  return data;
}

export async function adminListVehicles() {
  const { data } = await api.get("/admin/vehicles");
  return data;
}

export async function adminApproveVehicle(vehicleId) {
  const { data } = await api.post(`/admin/vehicles/${vehicleId}/approve`);
  return data;
}

export async function adminOfflineVehicle(vehicleId) {
  const { data } = await api.post(`/admin/vehicles/${vehicleId}/offline`);
  return data;
}

export async function adminDeleteVehicle(vehicleId) {
  const { data } = await api.delete(`/admin/vehicles/${vehicleId}/delete`);
  return data;
}

export async function adminListRecycledVehicles() {
  const { data } = await api.get("/admin/vehicles/recycle");
  return data;
}

export async function adminRestoreVehicle(vehicleId) {
  const { data } = await api.post(`/admin/vehicles/${vehicleId}/restore`);
  return data;
}

export async function adminListUsers(params = {}) {
  const { data } = await api.get("/admin/users", { params });
  return data;
}

export async function adminUpdateUser({ userId, payload }) {
  const { data } = await api.post(`/admin/users/${userId}/update`, payload);
  return data;
}

export async function adminCreateUser(payload) {
  const { data } = await api.post("/admin/users/create", payload);
  return data;
}

export async function adminListTransactions(params = {}) {
  const { data } = await api.get("/admin/transactions", { params });
  return data;
}

export async function adminGetTransactionDetail(transactionId) {
  const { data } = await api.get(`/admin/transactions/${transactionId}`);
  return data;
}

export async function listMyVehicles() {
  const { data } = await api.get("/merchant/vehicles");
  return data;
}

export async function offlineMyVehicle(vehicleId) {
  const { data } = await api.post(`/merchant/vehicles/${vehicleId}/offline`);
  return data;
}

export async function onlineMyVehicle(vehicleId) {
  const { data } = await api.post(`/merchant/vehicles/${vehicleId}/online`);
  return data;
}

export async function deleteMyVehicle(vehicleId) {
  const { data } = await api.delete(`/merchant/vehicles/${vehicleId}/delete`);
  return data;
}

export async function listMyRecycledVehicles() {
  const { data } = await api.get("/merchant/vehicles/recycle");
  return data;
}

export async function restoreMyVehicle(vehicleId) {
  const { data } = await api.post(`/merchant/vehicles/${vehicleId}/restore`);
  return data;
}

export async function updateMyVehicle({ vehicleId, payload }) {
  const { data } = await api.post(`/merchant/vehicles/${vehicleId}/update`, payload);
  return data;
}

export async function submitVehicleVerification({ vehicleId, overallScore, reportMeta }) {
  const { data } = await api.post(
    `/merchant/vehicles/${vehicleId}/verifications/create`,
    { overallScore, reportMeta }
  );
  return data;
}

export async function listVehicleVerifications(vehicleId) {
  const { data } = await api.get(`/merchant/vehicles/${vehicleId}/verifications`);
  return data;
}

export async function listMerchantConsultations({ vehicleId } = {}) {
  const params = {};
  if (vehicleId) params.vehicleId = vehicleId;
  const { data } = await api.get("/merchant/consultations", { params });
  return data;
}

export async function replyConsultation({ consultationId, replyMessage }) {
  const { data } = await api.post(`/merchant/consultations/${consultationId}/reply`, { replyMessage });
  return data;
}

export async function createPromotion(payload) {
  const { data } = await api.post("/admin/promotions", payload);
  return data;
}

export async function cancelTransaction(transactionId) {
  const { data } = await api.post(`/transactions/${transactionId}/cancel`);
  return data;
}

export async function acceptTransaction(transactionId) {
  const { data } = await api.post(`/transactions/${transactionId}/accept`);
  return data;
}

export async function rejectTransaction({ transactionId, reason }) {
  const { data } = await api.post(`/transactions/${transactionId}/reject`, { reason });
  return data;
}

export async function payTransaction({ transactionId, payAmount }) {
  const { data } = await api.post(`/transactions/${transactionId}/pay`, { payAmount });
  return data;
}

export async function confirmDelivery({ transactionId, deliveryNote }) {
  const { data } = await api.post(`/transactions/${transactionId}/confirm-delivery`, { deliveryNote });
  return data;
}

export async function createVehicleConsultation({ vehicleId, message }) {
  const { data } = await api.post(`/vehicles/${vehicleId}/consultations`, { message });
  return data;
}

export async function listUserConsultations() {
  const { data } = await api.get("/user/consultations");
  return data;
}

