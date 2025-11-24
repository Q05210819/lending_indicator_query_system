<template>
  <div class="chart-skeleton">
    <div class="skeleton-bars">
      <div v-for="i in 4" :key="i" class="skeleton-bar" :style="{ height: getRandomHeight() }"></div>
    </div>
  </div>
</template>

<script setup>
const getRandomHeight = () => {
  const heights = ['60%', '80%', '70%', '90%']
  return heights[Math.floor(Math.random() * heights.length)]
}
</script>

<style scoped>
.chart-skeleton {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: flex-end;
  padding: 20px;
}

.skeleton-bars {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: flex-end;
  justify-content: space-around;
  gap: 20px;
}

.skeleton-bar {
  flex: 1;
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: 4px 4px 0 0;
  min-height: 50px;
}

@keyframes shimmer {
  0% {
    background-position: 200% 0;
  }
  100% {
    background-position: -200% 0;
  }
}
</style>
