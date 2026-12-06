<script setup lang="ts">
import { ref } from "vue";

const count = ref(0);
</script>

<template>
  <main>
    <h1>Hello Vite+</h1>
    <button type="button" @click="count += 1">count is {{ count }}</button>
  </main>
</template>
