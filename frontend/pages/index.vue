<template>
  <AppShell>
    <div class="page-head">
      <h2>{{ $t("dashboard.title") }}</h2>
    </div>
    <p v-if="pending" class="loading">{{ $t("common.loading") }}</p>
    <p v-else-if="failed" class="flash err">{{ $t("common.loadError") }}</p>
    <template v-else-if="data">
      <div class="cards">
        <div class="stat-card"><h3>{{ $t("dashboard.vehicles") }}</h3><p class="amount">{{ data.vehicles_total }}</p></div>
        <div class="stat-card"><h3>{{ $t("dashboard.available") }}</h3><p class="amount">{{ data.vehicles_by_status.available }}</p></div>
        <div class="stat-card"><h3>{{ $t("dashboard.rented") }}</h3><p class="amount">{{ data.vehicles_by_status.rented }}</p></div>
        <div class="stat-card"><h3>{{ $t("dashboard.maintenance") }}</h3><p class="amount">{{ data.vehicles_by_status.maintenance }}</p></div>
        <div class="stat-card"><h3>{{ $t("dashboard.customers") }}</h3><p class="amount">{{ data.customers_total }}</p></div>
        <div class="stat-card"><h3>{{ $t("dashboard.activeNow") }}</h3><p class="amount">{{ data.bookings_active_now }}</p></div>
        <div class="stat-card"><h3>{{ $t("dashboard.thisMonth") }}</h3><p class="amount">{{ data.bookings_this_month }}</p></div>
        <div class="stat-card"><h3>{{ $t("dashboard.revenueMonth") }}</h3><p class="amount">{{ data.revenue_this_month }}</p></div>
        <div class="stat-card"><h3>{{ $t("dashboard.outstanding") }}</h3><p class="amount">{{ data.outstanding_balance }}</p></div>
        <div class="stat-card"><h3>{{ $t("dashboard.utilization") }}</h3><p class="amount">{{ data.utilization_rate }}%</p></div>
      </div>
    </template>
  </AppShell>
</template>

<script setup lang="ts">
const { request } = useApi();
const data = ref<any>(null);
const pending = ref(true);
const failed = ref(false);
onMounted(async () => {
  try {
    data.value = await request("/reports/dashboard");
  } catch {
    failed.value = true;
  } finally {
    pending.value = false;
  }
});
</script>
