<template>
  <AppShell>
    <div class="page-head"><h2>{{ $t("fleet.title") }}</h2></div>
    <div class="panel">
      <h3>{{ $t("fleet.add") }}</h3>
      <form @submit.prevent="save">
        <div class="form-row">
          <label class="field"><span>{{ $t("fleet.plate") }}</span><input v-model="form.plate_number" required /></label>
          <label class="field"><span>{{ $t("fleet.make") }}</span><input v-model="form.make" /></label>
          <label class="field"><span>{{ $t("fleet.model") }}</span><input v-model="form.model" /></label>
          <label class="field"><span>{{ $t("fleet.year") }}</span><input v-model.number="form.year" type="number" /></label>
        </div>
        <div class="form-row">
          <label class="field"><span>{{ $t("fleet.branch") }}</span>
            <select v-model="form.branch" required><option v-for="b in branches" :key="b.id" :value="b.id">{{ b.name }}</option></select>
          </label>
          <label class="field"><span>{{ $t("fleet.category") }}</span>
            <select v-model="form.category"><option v-for="c in cats" :key="c" :value="c">{{ $t("fleet." + c) }}</option></select>
          </label>
          <label class="field"><span>{{ $t("fleet.transmission") }}</span>
            <select v-model="form.transmission"><option value="manual">{{ $t("fleet.manual") }}</option><option value="automatic">{{ $t("fleet.automatic") }}</option></select>
          </label>
          <label class="field"><span>{{ $t("fleet.rate") }}</span><input v-model="form.daily_rate" type="number" step="0.01" min="0" required /></label>
          <div class="form-actions"><button class="btn" type="submit" :disabled="saving">{{ saving ? $t("common.saving") : $t("common.save") }}</button></div>
        </div>
      </form>
      <p v-if="flash" class="flash err">{{ flash }}</p>
    </div>
    <div class="toolbar">
      <input v-model="search" :placeholder="$t('fleet.search')" @input="load" />
      <select v-model="status" @change="load">
        <option value="">{{ $t("fleet.all") }}</option>
        <option v-for="s in statuses" :key="s" :value="s">{{ $t("fleet." + s) }}</option>
      </select>
    </div>
    <div class="panel">
      <p v-if="!rows.length" class="empty">{{ $t("fleet.empty") }}</p>
      <div v-else class="table-wrap">
        <table>
          <thead><tr>
            <th>{{ $t("fleet.plate") }}</th><th>{{ $t("fleet.make") }} / {{ $t("fleet.model") }}</th><th>{{ $t("fleet.category") }}</th>
            <th>{{ $t("fleet.branch") }}</th><th>{{ $t("fleet.rate") }}</th><th>{{ $t("fleet.status") }}</th>
          </tr></thead>
          <tbody>
            <tr v-for="v in rows" :key="v.id">
              <td>{{ v.plate_number }}</td><td>{{ v.make }} {{ v.model }} {{ v.year || "" }}</td><td>{{ $t("fleet." + v.category) }}</td>
              <td>{{ v.branch_name }}</td><td>{{ v.daily_rate }}</td><td><span class="badge">{{ $t("fleet." + v.status) }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </AppShell>
</template>

<script setup lang="ts">
const { request } = useApi();
const { t } = useI18n();
const cats = ["economy", "compact", "suv", "luxury", "van"];
const statuses = ["available", "rented", "maintenance", "retired"];
const rows = ref<any[]>([]);
const branches = ref<any[]>([]);
const search = ref("");
const status = ref("");
const saving = ref(false);
const flash = ref("");
const form = reactive({ plate_number: "", make: "", model: "", year: null as number | null, branch: null as number | null, category: "economy", transmission: "manual", daily_rate: "" });

async function load() {
  const p = new URLSearchParams();
  if (search.value) p.set("search", search.value);
  if (status.value) p.set("status", status.value);
  const d = await request(`/vehicles?${p}`);
  rows.value = d.results ?? d;
}
async function save() {
  saving.value = true;
  flash.value = "";
  try {
    await request("/vehicles", { method: "POST", body: JSON.stringify(form) });
    form.plate_number = ""; form.make = ""; form.model = ""; form.year = null; form.daily_rate = "";
    await load();
  } catch {
    flash.value = t("common.error");
  } finally {
    saving.value = false;
  }
}
onMounted(async () => {
  const b = await request("/branches");
  branches.value = b.results ?? b;
  form.branch = branches.value[0]?.id ?? null;
  await load();
});
</script>
