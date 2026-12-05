<template>
  <AppShell>
    <div class="page-head"><h2>{{ $t("customers.title") }}</h2></div>
    <div class="panel">
      <h3>{{ $t("customers.add") }}</h3>
      <form @submit.prevent="save">
        <div class="form-row">
          <label class="field"><span>{{ $t("customers.name") }}</span><input v-model="form.full_name" required /></label>
          <label class="field"><span>{{ $t("customers.phone") }}</span><input v-model="form.phone" /></label>
          <label class="field"><span>{{ $t("customers.nationalId") }}</span><input v-model="form.national_id" required /></label>
          <label class="field"><span>{{ $t("customers.license") }}</span><input v-model="form.driver_license_no" required /></label>
        </div>
        <div class="form-row">
          <label class="field"><span>{{ $t("customers.branch") }}</span>
            <select v-model="form.branch" required><option v-for="b in branches" :key="b.id" :value="b.id">{{ b.name }}</option></select>
          </label>
          <div class="form-actions"><button class="btn" type="submit" :disabled="saving">{{ saving ? $t("common.saving") : $t("common.save") }}</button></div>
        </div>
      </form>
      <p v-if="flash" class="flash err">{{ flash }}</p>
    </div>
    <div class="toolbar">
      <input v-model="search" :placeholder="$t('customers.search')" @input="load" />
      <select v-model="status" @change="load">
        <option value="">{{ $t("customers.all") }}</option>
        <option value="active">{{ $t("customers.active") }}</option>
        <option value="blacklisted">{{ $t("customers.blacklisted") }}</option>
      </select>
    </div>
    <div class="panel">
      <p v-if="!rows.length" class="empty">{{ $t("customers.empty") }}</p>
      <div v-else class="table-wrap">
        <table>
          <thead><tr>
            <th>{{ $t("customers.name") }}</th><th>{{ $t("customers.branch") }}</th><th>{{ $t("customers.phone") }}</th>
            <th>{{ $t("customers.nationalId") }}</th><th>{{ $t("customers.license") }}</th><th>{{ $t("customers.status") }}</th>
          </tr></thead>
          <tbody>
            <tr v-for="c in rows" :key="c.id">
              <td>{{ c.full_name }}</td><td>{{ c.branch_name }}</td><td>{{ c.phone }}</td>
              <td>{{ c.national_id }}</td><td>{{ c.driver_license_no }}</td><td><span class="badge">{{ $t("customers." + c.status) }}</span></td>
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
const rows = ref<any[]>([]);
const branches = ref<any[]>([]);
const search = ref("");
const status = ref("");
const saving = ref(false);
const flash = ref("");
const form = reactive({ full_name: "", phone: "", national_id: "", driver_license_no: "", branch: null as number | null });

async function load() {
  const p = new URLSearchParams();
  if (search.value) p.set("search", search.value);
  if (status.value) p.set("status", status.value);
  const d = await request(`/customers?${p}`);
  rows.value = d.results ?? d;
}
async function save() {
  saving.value = true;
  flash.value = "";
  try {
    await request("/customers", { method: "POST", body: JSON.stringify(form) });
    form.full_name = ""; form.phone = ""; form.national_id = ""; form.driver_license_no = "";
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
