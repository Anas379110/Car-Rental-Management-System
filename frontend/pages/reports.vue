<template>
  <AppShell>
    <div class="page-head"><h2>{{ $t("reports.title") }}</h2></div>
    <div class="panel">
      <h3>{{ $t("reports.summary") }}</h3>
      <p v-if="data" class="muted">
        {{ $t("dashboard.revenueMonth") }}: {{ data.revenue_this_month }} · {{ $t("dashboard.outstanding") }}: {{ data.outstanding_balance }} · {{ $t("dashboard.utilization") }}: {{ data.utilization_rate }}%
      </p>
    </div>
    <div class="panel">
      <h3>{{ $t("reports.downloads") }}</h3>
      <div class="form-row">
        <button class="btn" @click="download('/reports/revenue.csv', 'revenue.csv')">{{ $t("reports.revenueCsv") }}</button>
        <button class="btn" @click="download('/reports/fleet.csv', 'fleet.csv')">{{ $t("reports.fleetCsv") }}</button>
      </div>
    </div>
  </AppShell>
</template>

<script setup lang="ts">
const { request, download } = useApi();
const data = ref<any>(null);
onMounted(async () => {
  data.value = await request("/reports/dashboard");
});
</script>
