<template>
  <el-card class="skeleton-card">
    <div class="skeleton-content">
      <div class="skeleton-icon"></div>
      <div class="skeleton-info">
        <div class="skeleton-line skeleton-value"></div>
        <div class="skeleton-line skeleton-title"></div>
      </div>
    </div>
  </el-card>
</template>

<style scoped>
.skeleton-card {
  cursor: default;
  animation: pulse 1.5s ease-in-out infinite;
}

.skeleton-content {
  display: flex;
  align-items: center;
  gap: 20px;
}

.skeleton-icon {
  width: 60px;
  height: 60px;
  border-radius: 10px;
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
}

.skeleton-info {
  flex: 1;
}

.skeleton-line {
  height: 20px;
  border-radius: 4px;
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
}

.skeleton-value {
  width: 80px;
  height: 24px;
  margin-bottom: 8px;
}

.skeleton-title {
  width: 60px;
  height: 16px;
}

@keyframes shimmer {
  0% {
    background-position: 200% 0;
  }
  100% {
    background-position: -200% 0;
  }
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.8;
  }
}
</style>
