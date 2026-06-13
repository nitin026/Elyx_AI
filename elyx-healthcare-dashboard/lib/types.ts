// TypeScript interfaces for Elyx Life healthcare data
export interface ChatMessage {
  timestamp: string // "[02/15/25, 9:23 AM]"
  name: string // "Ananya Mehta" | "Dr. Warren" etc.
  role: string // "(Member)" | "(Medical)" etc.
  message: string
}

export interface WeekInfo {
  month: number
  week: number
  start_date: string
  end_date: string
}

export interface ChatResponse {
  success: boolean
  chat: string
  week_info: WeekInfo
}

export interface MonthCard {
  month: number
  period: string // "Feb 2025"
  status?: string
  adherence: number
  metrics: {
    hba1c?: number
    hrv?: number
    sleep_latency?: number
  }
  events: string[]
  mood?: string
  generated?: boolean
}

export interface DashboardData {
  member_name: string
  hba1c_trend: Array<{ month: number; period: string; value: number }>
  hrv_trend: Array<{ month: number; period: string; value: number }>
  adherence_trend: Array<{ month: number; period: string; value: number }>
  sleep_latency_trend: Array<{ month: number; period: string; value: number }>
  migraine_frequency: Array<{ month: number; period: string; value: number }>
}

export interface TeamMember {
  name: string
  role: string
  color: string
}

export interface MemberProfile {
  name: string
  age: number
  location: string
  job: string
  conditions: string[]
}

// Internal Metrics Types
export interface ProviderInteraction {
  provider_name: string
  provider_role: string
  interaction_type: string
  duration_minutes: number
  timestamp: string
  member_id: string
  month: number
  week?: number
  complexity_score: number
  follow_up_required: boolean
}

export interface WeeklyProviderMetrics {
  week_start: string
  week_end: string
  provider_name: string
  provider_role: string
  total_hours: number
  total_interactions: number
  member_interactions: number
  consultation_hours: number
  chat_response_hours: number
  plan_review_hours: number
  emergency_hours: number
  average_complexity: number
  follow_up_rate: number
}

export interface MonthlyProviderMetrics {
  month: number
  period: string
  provider_metrics: WeeklyProviderMetrics[]
  total_provider_hours: number
  cost_breakdown: Record<string, number>
  utilization_rate: number
  member_satisfaction_score?: number
}

export interface InternalMetricsData {
  monthly_metrics: MonthlyProviderMetrics[]
  provider_utilization: {
    providers: Record<string, {
      hours: number
      cost: number
      interactions: number
    }>
    total_hours: number
    total_cost: number
    average_utilization: number
  }
  cost_trends: Array<{ month: number; period: string; value: number }>
  hours_trends: Array<{ month: number; period: string; value: number }>
  utilization_trends: Array<{ month: number; period: string; value: number }>
}
