/**
 * 前端缓存 Hook
 * 用于在前端实现简单的内存缓存
 */
import { ref } from 'vue'

// 全局缓存存储
const cacheStore = new Map()

export function useCache() {
  /**
   * 获取缓存数据
   * @param {string} key - 缓存键
   * @param {Function} fetchFn - 获取数据的函数
   * @param {number} ttl - 缓存时间（毫秒），默认5分钟
   */
  const getCachedData = async (key, fetchFn, ttl = 5 * 60 * 1000) => {
    const now = Date.now()
    const cached = cacheStore.get(key)
    
    // 检查缓存是否存在且未过期
    if (cached && now - cached.timestamp < ttl) {
      console.log(`[Cache] 命中缓存: ${key}`)
      return cached.data
    }
    
    // 缓存未命中或已过期，重新获取数据
    console.log(`[Cache] 缓存未命中: ${key}`)
    const data = await fetchFn()
    
    // 存入缓存
    cacheStore.set(key, {
      data,
      timestamp: now
    })
    
    return data
  }
  
  /**
   * 清除指定缓存
   */
  const clearCache = (key) => {
    if (key) {
      cacheStore.delete(key)
      console.log(`[Cache] 清除缓存: ${key}`)
    } else {
      cacheStore.clear()
      console.log('[Cache] 清除所有缓存')
    }
  }
  
  /**
   * 获取缓存信息
   */
  const getCacheInfo = () => {
    const info = []
    const now = Date.now()
    
    cacheStore.forEach((value, key) => {
      const age = Math.floor((now - value.timestamp) / 1000)
      info.push({
        key,
        age: `${age}秒前`,
        size: JSON.stringify(value.data).length
      })
    })
    
    return info
  }
  
  return {
    getCachedData,
    clearCache,
    getCacheInfo
  }
}

/**
 * 防抖函数
 */
export function useDebounce(fn, delay = 300) {
  let timer = null
  
  return function (...args) {
    if (timer) clearTimeout(timer)
    timer = setTimeout(() => {
      fn.apply(this, args)
    }, delay)
  }
}

/**
 * 节流函数
 */
export function useThrottle(fn, delay = 300) {
  let lastTime = 0
  
  return function (...args) {
    const now = Date.now()
    if (now - lastTime >= delay) {
      fn.apply(this, args)
      lastTime = now
    }
  }
}
