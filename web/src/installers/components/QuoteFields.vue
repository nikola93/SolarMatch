<script setup lang="ts">
import FormField from '../../components/FormField.vue'
import FormTextarea from '../../components/FormTextarea.vue'
</script>

<template>
  <div class="space-y-4">
    <div class="grid grid-cols-2 gap-4">
      <FormField name="system_size_kw" label="System size (kW)" type="text" inputmode="decimal" />
      <FormField name="total_price_usd" label="Total price (USD)" type="text" inputmode="decimal" />
    </div>
    <div class="grid grid-cols-2 gap-4">
      <FormField name="panel_manufacturer" label="Panel manufacturer" type="text" />
      <FormField name="panel_count" label="Number of panels" type="text" inputmode="numeric" />
    </div>
    <div class="grid grid-cols-2 gap-4">
      <FormField name="warranty_years" label="Warranty (years)" type="text" inputmode="numeric" />
      <FormField
        name="estimated_annual_production_kwh"
        label="Annual production (kWh)"
        type="text"
        inputmode="numeric"
      />
    </div>
    <FormTextarea name="message" label="Message (optional)" />
  </div>
</template>
