"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { MetricChart } from "./metric-chart"
import { ChartSkeleton, DashboardCardSkeleton } from "./loading-skeleton"
import { DashboardEmptyState } from "./empty-state"
import { api } from "@/lib/api"
import { Loader2, RefreshCw, TrendingUp, TrendingDown } from "lucide-react"
import type { DashboardData } from "@/lib/types"

// Sample dashboard data for development
const SAMPLE_DASHBOARD_DATA: DashboardData = {
  member_name: "Ananya Mehta",
  hba1c_trend: [
    { month: 1, period: "Feb", value: 6.1 },
    { month: 2, period: "Mar", value: 6.0 },
    { month: 3, period: "Apr", value: 5.8 },
    { month: 4, period: "May", value: 5.7 },
    { month: 5, period: "Jun", value: 5.8 },
    { month: 6, period: "Jul", value: 5.7 },
    { month: 7, period: "Aug", value: 5.6 },
    { month: 8, period: "Sep", value: 5.6 },
  ],
  hrv_trend: [
    { month: 1, period: "Feb", value: 46 },
    { month: 2, period: "Mar", value: 47 },
    { month: 3, period: "Apr", value: 48 },
    { month: 4, period: "May", value: 49 },
    { month: 5, period: "Jun", value: 48 },
    { month: 6, period: "Jul", value: 50 },
    { month: 7, period: "Aug", value: 51 },
    { month: 8, period: "Sep", value: 52 },
  ],
  adherence_trend: [
    { month: 1, period: "Feb", value: 45 },
    { month: 2, period: "Mar", value: 52 },
    { month: 3, period: "Apr", value: 58 },
    { month: 4, period: "May", value: 61 },
    { month: 5, period: "Jun", value: 55 },
    { month: 6, period: "Jul", value: 63 },
    { month: 7, period: "Aug", value: 67 },
    { month: 8, period: "Sep", value: 70 },
  ],
  sleep_latency_trend: [
    { month: 1, period: "Feb", value: 32 },
    { month: 2, period: "Mar", value: 28 },
    { month: 3, period: "Apr", value: 25 },
    { month: 4, period: "May", value: 22 },
    { month: 5, period: "Jun", value: 24 },
    { month: 6, period: "Jul", value: 20 },
    { month: 7, period: "Aug", value: 18 },
    { month: 8, period: "Sep", value: 17 },
  ],
  migraine_frequency: [
    { month: 1, period: "Feb", value: 8 },
    { month: 2, period: "Mar", value: 6 },
    { month: 3, period: "Apr", value: 4 },
    { month: 4, period: "May", value: 3 },
    { month: 5, period: "Jun", value: 5 },
    { month: 6, period: "Jul", value: 2 },
    { month: 7, period: "Aug", value: 1 },
    { month: 8, period: "Sep", value: 1 },
  ],
}

export function DashboardOverview() {
  const [dashboardData, setDashboardData] = useState<DashboardData | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const loadSampleData = () => {
    setDashboardData(SAMPLE_DASHBOARD_DATA)
  }

  const loadDashboardData = async () => {
    setLoading(true)
    setError(null)

    try {
      const data = await api.getDashboardData()
      setDashboardData(data)
    } catch (err) {
      console.error("API call failed, using sample data:", err)
      loadSampleData()
      setError("Using sample data - API not available")
    } finally {
      setLoading(false)
    }
  }

  // Load sample data on mount
  useEffect(() => {
    loadSampleData()
  }, [])

  if (loading) {
    return (
      <div className="space-y-6">
        {/* Controls Skeleton */}
        <Card>
          <CardHeader className="pb-4">
            <CardTitle className="text-lg">Dashboard Controls</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center justify-between">
              <div className="h-4 bg-slate-200 rounded w-64 animate-pulse" />
              <div className="h-9 bg-slate-200 rounded w-32 animate-pulse" />
            </div>
          </CardContent>
        </Card>

        {/* Summary Cards Skeleton */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {Array.from({ length: 4 }).map((_, i) => (
            <DashboardCardSkeleton key={i} />
          ))}
        </div>

        {/* Charts Skeleton */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {Array.from({ length: 4 }).map((_, i) => (
            <ChartSkeleton key={i} />
          ))}
        </div>
        <ChartSkeleton />
      </div>
    )
  }

  if (!dashboardData) {
    return <DashboardEmptyState onRefresh={loadDashboardData} />
  }

  const currentHbA1c = dashboardData.hba1c_trend[dashboardData.hba1c_trend.length - 1]?.value || 0
  const currentHRV = dashboardData.hrv_trend[dashboardData.hrv_trend.length - 1]?.value || 0
  const currentSleep = dashboardData.sleep_latency_trend[dashboardData.sleep_latency_trend.length - 1]?.value || 0
  const currentAdherence = dashboardData.adherence_trend[dashboardData.adherence_trend.length - 1]?.value || 0

  const baselineHbA1c = dashboardData.hba1c_trend[0]?.value || 0
  const baselineHRV = dashboardData.hrv_trend[0]?.value || 0
  const baselineSleep = dashboardData.sleep_latency_trend[0]?.value || 0

  return (
    <div className="space-y-6">
      {/* Controls */}
      <Card>
        <CardHeader className="pb-4">
          <CardTitle className="text-lg">Dashboard Controls</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-between">
            <p className="text-sm text-slate-600">
              Interactive charts showing your 8-month health transformation journey.
            </p>
            <Button onClick={loadDashboardData} disabled={loading} className="transition-all hover:scale-105">
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                  Loading...
                </>
              ) : (
                <>
                  <RefreshCw className="w-4 h-4 mr-2" />
                  Refresh Data
                </>
              )}
            </Button>
          </div>

          {error && (
            <div className="mt-3 p-3 bg-amber-50 border border-amber-200 rounded-lg animate-in fade-in duration-300">
              <p className="text-sm text-amber-700">{error}</p>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {[
          {
            title: "Current HbA1c",
            value: `${currentHbA1c}%`,
            change: `-${(baselineHbA1c - currentHbA1c).toFixed(1)}%`,
            color: "text-emerald-600",
            icon: TrendingDown,
          },
          {
            title: "Current HRV",
            value: `${currentHRV}ms`,
            change: `+${currentHRV - baselineHRV}ms`,
            color: "text-blue-600",
            icon: TrendingUp,
          },
          {
            title: "Sleep Latency",
            value: `${currentSleep}min`,
            change: `-${baselineSleep - currentSleep}min`,
            color: "text-emerald-600",
            icon: TrendingDown,
          },
          {
            title: "Overall Adherence",
            value: `${currentAdherence}%`,
            change: "Improving",
            color: "text-emerald-600",
            icon: TrendingUp,
          },
        ].map((metric, index) => (
          <Card
            key={metric.title}
            className="animate-in slide-in-from-bottom duration-500 hover:shadow-lg transition-shadow"
            style={{ animationDelay: `${index * 100}ms` }}
          >
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-slate-600">{metric.title}</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex items-center gap-2">
                <div className={`text-2xl font-bold ${metric.color}`}>{metric.value}</div>
                <div className={`flex items-center ${metric.color}`}>
                  <metric.icon className="w-4 h-4" />
                  <span className="text-xs">{metric.change}</span>
                </div>
              </div>
              <p className="text-xs text-slate-500 mt-1">
                {metric.title === "Current HbA1c" && "Target: <5.6%"}
                {metric.title === "Current HRV" && "Recovery capacity"}
                {metric.title === "Sleep Latency" && "Target: <20min"}
                {metric.title === "Overall Adherence" && "Realistic progress"}
              </p>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {[
          {
            component: (
              <MetricChart
                title="HbA1c Progress"
                data={dashboardData.hba1c_trend}
                type="line"
                color="#10b981"
                unit="%"
                target={5.6}
                targetLabel="Target: <5.6% (Prediabetes reversal)"
                yAxisDomain={[5.4, 6.2]}
              />
            ),
          },
          {
            component: (
              <MetricChart
                title="Heart Rate Variability (HRV)"
                data={dashboardData.hrv_trend}
                type="line"
                color="#3b82f6"
                unit="ms"
                targetLabel="Higher values indicate better recovery capacity"
                yAxisDomain={[44, 54]}
              />
            ),
          },
          {
            component: (
              <MetricChart
                title="Sleep Latency"
                data={dashboardData.sleep_latency_trend}
                type="line"
                color="#8b5cf6"
                unit="min"
                target={20}
                targetLabel="Target: <20 minutes to fall asleep"
                yAxisDomain={[15, 35]}
              />
            ),
          },
          {
            component: (
              <MetricChart
                title="Monthly Adherence"
                data={dashboardData.adherence_trend}
                type="bar"
                color="#f59e0b"
                unit="%"
                target={70}
                targetLabel="Target: 70% adherence for sustainable results"
                yAxisDomain={[40, 75]}
              />
            ),
          },
        ].map((chart, index) => (
          <div
            key={index}
            className="animate-in slide-in-from-bottom duration-700"
            style={{ animationDelay: `${(index + 4) * 100}ms` }}
          >
            {chart.component}
          </div>
        ))}
      </div>

      {/* Additional Chart */}
      <div className="animate-in slide-in-from-bottom duration-700" style={{ animationDelay: "800ms" }}>
        <MetricChart
          title="Migraine Frequency"
          data={dashboardData.migraine_frequency}
          type="bar"
          color="#ef4444"
          unit=" episodes"
          targetLabel="Significant reduction in migraine frequency"
          yAxisDomain={[0, 10]}
        />
      </div>
    </div>
  )
}
