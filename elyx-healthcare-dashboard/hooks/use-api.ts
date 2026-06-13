"use client"

import { useState, useEffect, useCallback } from "react"
import { api, apiUtils, sampleData } from "@/lib/api"
import type { DashboardData } from "@/lib/types"

interface ApiState<T> {
  data: T | null
  loading: boolean
  error: string | null
}

// Generic hook for API calls with loading states
export function useApiCall<T>(apiCall: () => Promise<T>, fallbackData?: T, dependencies: any[] = []) {
  const [state, setState] = useState<ApiState<T>>({
    data: fallbackData || null,
    loading: false,
    error: null,
  })

  const execute = useCallback(async () => {
    setState((prev) => ({ ...prev, loading: true, error: null }))

    try {
      const data = await apiCall()
      setState({ data, loading: false, error: null })
    } catch (error) {
      const errorMessage = apiUtils.formatError(error)
      setState((prev) => ({
        data: fallbackData || prev.data,
        loading: false,
        error: errorMessage,
      }))
    }
  }, dependencies)

  useEffect(() => {
    execute()
  }, [execute])

  return { ...state, refetch: execute }
}

// Hook for dashboard data
export function useDashboardData() {
  return useApiCall(() => api.getDashboardData(), {
    member_name: "Ananya Mehta",
    hba1c_trend: [],
    hrv_trend: [],
    adherence_trend: [],
    sleep_latency_trend: [],
    migraine_frequency: [],
  } as DashboardData)
}

// Hook for timeline data
export function useTimelineData() {
  return useApiCall(
    () => api.loadAllMonthSummaries(),
    Array.from({ length: 8 }, (_, i) => sampleData.generateSampleMonthCard(i + 1)),
  )
}

// Hook for chat data
export function useChatData(month: number, week: number) {
  return useApiCall(() => api.generateWeek(month, week), sampleData.generateSampleChatResponse(month, week), [
    month,
    week,
  ])
}

// Hook for API health status
export function useApiHealth() {
  return null

  /* Uncomment when backend is ready:
  const [isHealthy, setIsHealthy] = useState<boolean | null>(null)

  useEffect(() => {
    const checkHealth = async () => {
      const healthy = await apiUtils.isApiAvailable()
      setIsHealthy(healthy)
    }

    checkHealth()

    // Check health every 30 seconds
    const interval = setInterval(checkHealth, 30000)
    return () => clearInterval(interval)
  }, [])

  return isHealthy
  */
}
