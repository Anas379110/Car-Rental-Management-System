<template>
  <AppShell>
    <div class="page-head"><h2>{{ $t("bookings.title") }}</h2></div>
    <div class="panel">
      <h3>{{ $t("bookings.add") }}</h3>
      <form @submit.prevent="save">
        <div class="form-row">
          <label class="field"><span>{{ $t("bookings.branch") }}</span>
            <select v-model="form.branch" required @change="onBranch"><option v-for="b in branches" :key="b.id" :value="b.id">{{ b.name }}</option></select>
          </label>
          <label class="field"><span>{{ $t("bookings.vehicle") }}</span>
            <select v-model="form.vehicle" required><option v-for="v in branchVehicles" :key="v.id" :value="v.id">{{ v.plate_number }} · {{ v.make }} {{ v.model }}</option></select>
          </label>
          <label class="field"><span>{{ $t("bookings.customer") }}</span>
            <select v-model="form.customer" required><option v-for="c in branchCustomers" :key="c.id" :value="c.id">{{ c.full_name }}</option></select>
          </label>
        </div>
        <div class="form-row">
          <label class="field"><span>{{ $t("bookings.start") }}</span><input v-model="form.start_date" type="date" required /></label>
          <label class="field"><span>{{ $t("bookings.end") }}</span><input v-model="form.end_date" type="date" required /></label>
          <div class="form-actions"><button class="btn" type="submit" :disabled="saving">{{ saving ? $t("common.saving") : $t("common.save") }}</button></div>
        </div>
      </form>
      <p v-if="flash" class="flash err">{{ flash }}</p>
    </div>
    <div class="toolbar">
      <select v-model="status" @change="load">
        <option value="">{{ $t("bookings.all") }}</option>
        <option v-for="s in statuses" :key="s" :value="s">{{ $t("bookings." + s) }}</option>
      </select>
    </div>
    <div class="panel">
      <p v-if="!rows.length" class="empty">{{ $t("bookings.empty") }}</p>
      <div v-else class="table-wrap">
        <table>
          <thead><tr>
            <th>{{ $t("bookings.vehicle") }}</th><th>{{ $t("bookings.customer") }}</th><th>{{ $t("bookings.start") }}</th><th>{{ $t("bookings.end") }}</th>
            <th>{{ $t("bookings.total") }}</th><th>{{ $t("bookings.paid") }}</th><th>{{ $t("bookings.status") }}</th><th></th>
          </tr></thead>
          <tbody>
            <tr v-for="b in rows" :key="b.id">
              <td>{{ b.vehicle_plate }}</td><td>{{ b.customer_name }}</td><td>{{ b.start_date }}</td><td>{{ b.end_date }}</td>
              <td>{{ b.total_amount }}</td><td>{{ b.paid_amount }}</td><td><span class="badge">{{ $t("bookings." + b.status) }}</span></td>
              <td class="row-actions">
                <button v-if="b.status === 'reserved'" class="btn small" @click="setStatus(b, 'active')">{{ $t("bookings.activate") }}</button>
                <button v-if="b.status === 'active'" class="btn small" @click="setStatus(b, 'completed')">{{ $t("bookings.complete") }}</button>
                <button v-if="b.status === 'reserved' || b.status === 'active'" class="btn small ghost" @click="setStatus(b, 'cancelled')">{{ $t("bookings.cancel") }}</button>
                <button v-if="b.status !== 'cancelled'" class="btn small ghost" @click="openPay(b)">{{ $t("bookings.pay") }}</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
    <div v-if="payFor" class="panel">
      <h3>{{ $t("bookings.pay") }} · {{ payFor.vehicle_plate }}</h3>
      <form @submit.prevent="addPayment">
        <div class="form-row">
          <label class="field"><span>{{ $t("bookings.amount") }}</span><input v-model="pay.amount" type="number" step="0.01" min="0.01" required /></label>
          <label class="field"><span>{{ $t("bookings.method") }}</span>
            <select v-model="pay.method"><option value="cash">{{ $t("bookings.cash") }}</option><option value="card">{{ $t("bookings.card") }}</option><option value="transfer">{{ $t("bookings.transfer") }}</option></select>
          </label>
          <div class="form-actions"><button class="btn" type="submit">{{ $t("common.save") }}</button></div>
        </div>
      </form>
    </div>
  </AppShell>
</template>

<script setup lang="ts">
const { request } = useApi();
const { t } = useI18n();
const statuses = ["reserved", "active", "completed", "cancelled"];
const rows = ref<any[]>([]);
const branches = ref<any[]>([]);
const vehicles = ref<any[]>([]);
const customers = ref<any[]>([]);
const status = ref("");
const saving = ref(false);
const flash = ref("");
const payFor = ref<any>(null);
const pay = reactive({ amount: "", method: "cash" });
const form = reactive({ branch: null as number | null, vehicle: null as number | null, customer: null as number | null, start_date: "", end_date: "" });

const branchVehicles = computed(() => vehicles.value.filter((v) => v.branch === form.branch && !["maintenance", "retired"].includes(v.status)));
const branchCustomers = computed(() => customers.value.filter((c) => c.branch === form.branch && c.status === "active"));

function onBranch() { form.vehicle = null; form.customer = null; }

async function load() {
  const p = new URLSearchParams();
  if (status.value) p.set("status", status.value);
  const d = await request(`/bookings?${p}`);
  rows.value = d.results ?? d;
}
async function save() {
  saving.value = true;
  flash.value = "";
  try {
    await request("/bookings", { method: "POST", body: JSON.stringify(form) });
    await load();
  } catch {
    flash.value = t("bookings.conflict");
  } finally {
    saving.value = false;
  }
}
async function setStatus(b: any, s: string) {
  try {
    await request(`/bookings/${b.id}`, { method: "PATCH", body: JSON.stringify({ status: s }) });
    await load();
  } catch {
    flash.value = t("common.error");
  }
}
function openPay(b: any) { payFor.value = b; pay.amount = ""; }
async function addPayment() {
  await request(`/bookings/${payFor.value.id}/payments`, { method: "POST", body: JSON.stringify(pay) });
  payFor.value = null;
  await load();
}
onMounted(async () => {
  const [b, v, c] = await Promise.all([request("/branches"), request("/vehicles"), request("/customers")]);
  branches.value = b.results ?? b;
  vehicles.value = v.results ?? v;
  customers.value = c.results ?? c;
  form.branch = branches.value[0]?.id ?? null;
  await load();
});
</script>
