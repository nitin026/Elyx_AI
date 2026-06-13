import type { ChatResponse, MonthCard, DashboardData, InternalMetricsData } from "./types"

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

// Debug logging
console.log('🔍 Debug: API_BASE_URL:', API_BASE_URL)
console.log('🔍 Debug: NEXT_PUBLIC_API_URL env var:', process.env.NEXT_PUBLIC_API_URL)

class ApiError extends Error {
  constructor(
    message: string,
    public status?: number,
  ) {
    super(message)
    this.name = "ApiError"
  }
}

export const api = {
  generateWeek: async (month: number, week: number): Promise<ChatResponse> => {
    try {
      const response = await fetch(`${API_BASE_URL}/generate_week?month=${month}&week=${week}`)
      if (!response.ok) {
        throw new ApiError(`HTTP error! status: ${response.status}`, response.status)
      }
      const data = await response.json()
      return {
        success: data.success,
        chat: data.chat,
        week_info: {
          month: data.week_info.month,
          week: data.week_info.week,
          start_date: data.week_info.start_date,
          end_date: data.week_info.end_date,
        }
      }
    } catch (error) {
      console.warn("API call failed, using sample data:", error)
      return sampleData.generateSampleChatResponse(month, week)
    }
  },

  getMonthSummary: async (month: number): Promise<MonthCard> => {
    try {
      const response = await fetch(`${API_BASE_URL}/get_summary/${month}`)
      if (!response.ok) {
        throw new ApiError(`HTTP error! status: ${response.status}`, response.status)
      }
      const data = await response.json()
      
      return {
        month: data.summary.month,
        period: data.summary.period,
        adherence_pct: data.summary.adherence_pct,
        key_metrics: {
          HbA1c: data.summary.key_metrics.HbA1c,
          HRV_median: data.summary.key_metrics.HRV_median,
          sleep_latency: data.summary.key_metrics.sleep_latency,
        },
        events: data.summary.events || [],
        mood: data.summary.mood,
      }
    } catch (error) {
      console.warn("API call failed, using sample data:", error)
      return sampleData.generateSampleMonthCard(month)
    }
  },

  getDashboardData: async (): Promise<DashboardData> => {
    try {
      const response = await fetch(`${API_BASE_URL}/get_dashboard_data`)
      if (!response.ok) {
        throw new ApiError(`HTTP error! status: ${response.status}`, response.status)
      }
      const data = await response.json()
      
      return {
        member_name: data.member_name,
        hba1c_trend: data.hba1c_trend.map((item: any) => ({
          month: item.month,
          value: item.value
        })),
        hrv_trend: data.hrv_trend.map((item: any) => ({
          month: item.month,
          value: item.value
        })),
        adherence_trend: data.adherence_trend.map((item: any) => ({
          month: item.month,
          value: item.value
        })),
        sleep_latency_trend: data.sleep_latency_trend.map((item: any) => ({
          month: item.month,
          value: item.value
        })),
        migraine_frequency: data.migraine_frequency.map((item: any) => ({
          month: item.month,
          value: item.value
        })),
      }
    } catch (error) {
      console.warn("API call failed, using sample data:", error)
      return sampleData.generateSampleDashboardData()
    }
  },

  healthCheck: async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/health`)
      if (!response.ok) {
        throw new ApiError(`HTTP error! status: ${response.status}`, response.status)
      }
      return await response.json()
    } catch (error) {
      return { status: "offline", timestamp: new Date().toISOString() }
    }
  },

  loadAllMonthSummaries: async (): Promise<MonthCard[]> => {
    const summaries: MonthCard[] = []
    
    // Load months one by one, handling missing months gracefully
    for (let i = 1; i <= 8; i++) {
      try {
        const summary = await api.getMonthSummary(i)
        summaries.push(summary)
      } catch (error: any) {
        // If month doesn't exist (404), create a placeholder
        if (error.status === 404) {
          summaries.push({
            month: i,
            period: `Month ${i} - Not Generated`,
            status: "Not Available" as any,
            adherence: 0,
            metrics: {
              hba1c: 0,
              hrv: 0,
              sleep_latency: 0,
            },
            events: [],
            generated: false
          })
        } else {
          console.warn(`Failed to load month ${i}:`, error)
          // Use sample data only for unexpected errors
          summaries.push(sampleData.generateSampleMonthCard(i))
        }
      }
    }
    
    return summaries
  },

  getInternalMetrics: async (): Promise<InternalMetricsData> => {
    try {
      const response = await fetch(`${API_BASE_URL}/get_internal_metrics`)
      if (!response.ok) {
        throw new ApiError(`HTTP error! status: ${response.status}`, response.status)
      }
      const data = await response.json()
      
      return {
        monthly_metrics: data.monthly_metrics,
        provider_utilization: data.provider_utilization,
        cost_trends: data.cost_trends,
        hours_trends: data.hours_trends,
        utilization_trends: data.utilization_trends,
      }
    } catch (error) {
      console.warn("API call failed, using sample data:", error)
      return sampleData.generateSampleInternalMetrics()
    }
  },

  getProviderMetrics: async (month: number) => {
    try {
      const response = await fetch(`${API_BASE_URL}/get_provider_metrics/${month}`)
      if (!response.ok) {
        throw new ApiError(`HTTP error! status: ${response.status}`, response.status)
      }
      return await response.json()
    } catch (error) {
      console.warn("API call failed:", error)
      throw error
    }
  },

  getCostAnalysis: async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/get_cost_analysis`)
      if (!response.ok) {
        throw new ApiError(`HTTP error! status: ${response.status}`, response.status)
      }
      return await response.json()
    } catch (error) {
      console.warn("API call failed:", error)
      throw error
    }
  },

  trackConsultation: async (
    providerName: string,
    providerRole: string,
    durationMinutes: number,
    consultationType: string,
    month: number,
    week?: number
  ) => {
    try {
      const response = await fetch(`${API_BASE_URL}/track_consultation`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          provider_name: providerName,
          provider_role: providerRole,
          duration_minutes: durationMinutes,
          consultation_type: consultationType,
          month,
          week,
        }),
      })
      
      if (!response.ok) {
        throw new ApiError(`HTTP error! status: ${response.status}`, response.status)
      }
      return await response.json()
    } catch (error) {
      console.warn("API call failed:", error)
      throw error
    }
  },
}

export const apiUtils = {
  isApiAvailable: async (): Promise<boolean> => {
    try {
      const response = await fetch(`${API_BASE_URL}/health`, {
        method: 'GET',
        timeout: 5000
      } as any)
      return response.ok
    } catch (error) {
      console.warn("API health check failed:", error)
      return false
    }
  },

  formatError: (error: unknown): string => {
    if (error instanceof Error) return error.message
    return "An unexpected error occurred"
  },
}

export const sampleData = {
  generateSampleChatResponse: (month: number, week: number): ChatResponse => ({
    success: true,
    chat: `[02/0${week}/25, 8:05 AM] Ananya Mehta (Member): Hello! This is a sample message for month ${month}, week ${week}. I've been following my treatment plan and feeling much better.\n[02/0${week}/25, 8:15 AM] Dr. Warren (Medical): That's wonderful to hear, Ananya! Your progress has been remarkable. Keep up the great work with your medication adherence.\n[02/0${week}/25, 8:20 AM] Sarah Chen (Nutritionist): Your latest food logs show excellent improvement in your dietary choices. The Mediterranean diet is really working for you!`,
    week_info: {
      month,
      week,
      start_date: `2025-02-0${week}`,
      end_date: `2025-02-0${week + 6}`,
    },
  }),

  generateSampleMonthCard: (month: number): MonthCard => ({
    month,
    period: `Month ${month}`,
    adherence_pct: Math.min(45 + month * 3, 85),
    key_metrics: {
      HbA1c: Math.max(6.1 - month * 0.05, 5.6),
      HRV_median: 46 + month * 2,
      sleep_latency: Math.max(32 - month * 2, 15),
    },
    events: [
      `Started new medication protocol`,
      `Completed nutrition consultation`,
      `Achieved ${Math.min(45 + month * 3, 85)}% adherence target`,
    ],
    mood: month <= 2 ? "Improving" : month <= 5 ? "Good" : "Excellent",
  }),

  generateSampleDashboardData: (): DashboardData => ({
    member_name: "Ananya Mehta",
    hba1c_trend: [
      { month: 1, value: 6.1 },
      { month: 2, value: 6.0 },
      { month: 3, value: 5.9 },
      { month: 4, value: 5.8 },
      { month: 5, value: 5.7 },
      { month: 6, value: 5.7 },
      { month: 7, value: 5.6 },
      { month: 8, value: 5.6 },
    ],
    hrv_trend: [
      { month: 1, value: 46 },
      { month: 2, value: 48 },
      { month: 3, value: 50 },
      { month: 4, value: 52 },
      { month: 5, value: 54 },
      { month: 6, value: 56 },
      { month: 7, value: 58 },
      { month: 8, value: 60 },
    ],
    adherence_trend: [
      { month: 1, value: 48 },
      { month: 2, value: 51 },
      { month: 3, value: 54 },
      { month: 4, value: 57 },
      { month: 5, value: 60 },
      { month: 6, value: 63 },
      { month: 7, value: 66 },
      { month: 8, value: 69 },
    ],
    sleep_latency_trend: [
      { month: 1, value: 32 },
      { month: 2, value: 30 },
      { month: 3, value: 28 },
      { month: 4, value: 26 },
      { month: 5, value: 24 },
      { month: 6, value: 22 },
      { month: 7, value: 20 },
      { month: 8, value: 18 },
    ],
    migraine_frequency: [
      { month: 1, value: 12 },
      { month: 2, value: 10 },
      { month: 3, value: 8 },
      { month: 4, value: 6 },
      { month: 5, value: 4 },
      { month: 6, value: 3 },
      { month: 7, value: 2 },
      { month: 8, value: 1 },
    ],
  }),

  generateSampleInternalMetrics: (): InternalMetricsData => ({
    monthly_metrics: [],
    provider_utilization: {
      providers: {
        "Dr. Warren": { hours: 45.5, cost: 8190, interactions: 68 },
        "Advik": { hours: 38.2, cost: 4584, interactions: 92 },
        "Carla": { hours: 42.1, cost: 4210, interactions: 87 },
        "Rachel": { hours: 35.8, cost: 3938, interactions: 76 },
        "Ruby": { hours: 52.3, cost: 4184, interactions: 145 },
        "Neel": { hours: 28.9, cost: 4335, interactions: 42 }
      },
      total_hours: 242.8,
      total_cost: 29441,
      average_utilization: 75.6
    },
    cost_trends: [
      { month: 1, period: "Feb", value: 2850 },
      { month: 2, period: "Mar", value: 3120 },
      { month: 3, period: "Apr", value: 3450 },
      { month: 4, period: "May", value: 3280 },
      { month: 5, period: "Jun", value: 3680 },
      { month: 6, period: "Jul", value: 3950 },
      { month: 7, period: "Aug", value: 4100 },
      { month: 8, period: "Sep", value: 4011 },
    ],
    hours_trends: [
      { month: 1, period: "Feb", value: 22.5 },
      { month: 2, period: "Mar", value: 25.8 },
      { month: 3, period: "Apr", value: 28.2 },
      { month: 4, period: "May", value: 26.1 },
      { month: 5, period: "Jun", value: 30.5 },
      { month: 6, period: "Jul", value: 32.8 },
      { month: 7, period: "Aug", value: 35.2 },
      { month: 8, period: "Sep", value: 36.7 },
    ],
    utilization_trends: [
      { month: 1, period: "Feb", value: 65.2 },
      { month: 2, period: "Mar", value: 68.9 },
      { month: 3, period: "Apr", value: 72.1 },
      { month: 4, period: "May", value: 69.8 },
      { month: 5, period: "Jun", value: 75.3 },
      { month: 6, period: "Jul", value: 78.6 },
      { month: 7, period: "Aug", value: 81.2 },
      { month: 8, period: "Sep", value: 83.4 },
    ]
  }),
}
