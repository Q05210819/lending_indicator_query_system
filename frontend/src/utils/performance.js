/**
 * 性能监控工具
 */

/**
 * 测量函数执行时间
 */
export function measureTime(fn, label = 'Function') {
  return async function (...args) {
    const start = performance.now()
    const result = await fn.apply(this, args)
    const end = performance.now()
    const duration = (end - start).toFixed(2)
    
    console.log(`[Performance] ${label}: ${duration}ms`)
    
    return result
  }
}

/**
 * 页面加载性能监控
 */
export function monitorPageLoad() {
  if (typeof window === 'undefined') return
  
  window.addEventListener('load', () => {
    setTimeout(() => {
      const perfData = performance.getEntriesByType('navigation')[0]
      
      if (perfData) {
        console.group('[Performance] 页面加载性能')
        console.log(`DNS 查询: ${perfData.domainLookupEnd - perfData.domainLookupStart}ms`)
        console.log(`TCP 连接: ${perfData.connectEnd - perfData.connectStart}ms`)
        console.log(`请求响应: ${perfData.responseEnd - perfData.requestStart}ms`)
        console.log(`DOM 解析: ${perfData.domContentLoadedEventEnd - perfData.domContentLoadedEventStart}ms`)
        console.log(`页面加载: ${perfData.loadEventEnd - perfData.loadEventStart}ms`)
        console.log(`总时间: ${perfData.loadEventEnd - perfData.fetchStart}ms`)
        console.groupEnd()
      }
    }, 0)
  })
}

/**
 * API 请求性能监控
 */
export function monitorApiPerformance(config) {
  const start = Date.now()
  
  return {
    end: (response) => {
      const duration = Date.now() - start
      const url = config.url
      const method = config.method?.toUpperCase() || 'GET'
      
      // 根据响应时间设置不同的日志级别
      if (duration > 3000) {
        console.warn(`[API] 🐌 慢请求 ${method} ${url}: ${duration}ms`)
      } else if (duration > 1000) {
        console.log(`[API] ⚠️ ${method} ${url}: ${duration}ms`)
      } else {
        console.log(`[API] ✓ ${method} ${url}: ${duration}ms`)
      }
      
      return response
    }
  }
}

/**
 * 内存使用监控
 */
export function monitorMemory() {
  if (typeof window === 'undefined' || !performance.memory) {
    console.warn('[Performance] 浏览器不支持内存监控')
    return
  }
  
  const memory = performance.memory
  const used = (memory.usedJSHeapSize / 1048576).toFixed(2)
  const total = (memory.totalJSHeapSize / 1048576).toFixed(2)
  const limit = (memory.jsHeapSizeLimit / 1048576).toFixed(2)
  
  console.group('[Performance] 内存使用')
  console.log(`已使用: ${used} MB`)
  console.log(`总分配: ${total} MB`)
  console.log(`限制: ${limit} MB`)
  console.log(`使用率: ${((used / limit) * 100).toFixed(2)}%`)
  console.groupEnd()
}

/**
 * 长任务监控
 */
export function monitorLongTasks() {
  if (typeof PerformanceObserver === 'undefined') {
    console.warn('[Performance] 浏览器不支持 PerformanceObserver')
    return
  }
  
  try {
    const observer = new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        console.warn(`[Performance] 检测到长任务: ${entry.duration.toFixed(2)}ms`)
      }
    })
    
    observer.observe({ entryTypes: ['longtask'] })
  } catch (e) {
    console.warn('[Performance] 长任务监控不可用')
  }
}

/**
 * 首屏渲染时间
 */
export function measureFCP() {
  if (typeof PerformanceObserver === 'undefined') return
  
  try {
    const observer = new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        if (entry.name === 'first-contentful-paint') {
          console.log(`[Performance] 首屏渲染 (FCP): ${entry.startTime.toFixed(2)}ms`)
          observer.disconnect()
        }
      }
    })
    
    observer.observe({ entryTypes: ['paint'] })
  } catch (e) {
    console.warn('[Performance] FCP 监控不可用')
  }
}

/**
 * 启用所有性能监控
 */
export function enablePerformanceMonitoring() {
  if (process.env.NODE_ENV === 'development') {
    monitorPageLoad()
    monitorLongTasks()
    measureFCP()
    
    // 每30秒监控一次内存
    setInterval(monitorMemory, 30000)
  }
}
