import { ref, watch, onUnmounted } from 'vue'

/**
 * Composable for debouncing function calls
 * @param fn Function to debounce
 * @param delay Delay in milliseconds (default: 1000)
 * @returns Debounced function and cancel function
 */
export function useDebounce<T extends (...args: any[]) => any>(
  fn: T,
  delay: number = 1000
): {
  debouncedFn: T
  cancel: () => void
} {
  let timeoutId: ReturnType<typeof setTimeout> | null = null

  const debouncedFn = ((...args: Parameters<T>) => {
    // Cancel previous timeout if exists
    if (timeoutId !== null) {
      clearTimeout(timeoutId)
    }

    // Set new timeout
    timeoutId = setTimeout(() => {
      fn(...args)
      timeoutId = null
    }, delay)
  }) as T

  const cancel = () => {
    if (timeoutId !== null) {
      clearTimeout(timeoutId)
      timeoutId = null
    }
  }

  // Cleanup on unmount
  onUnmounted(() => {
    cancel()
  })

  return {
    debouncedFn,
    cancel
  }
}


