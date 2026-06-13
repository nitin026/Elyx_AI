"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { MetricChart } from "./metric-chart"
import { ChartSkeleton, DashboardCardSkeleton } from "./loading-skeleton"
import { DashboardEmptyState } from "./empty-state"
import { api } from "@/lib/api"
import { 
  Loader2, RefreshCw, Clock, DollarSign, Users, TrendingUp, 
  Stethoscope, Dumbbell, Apple, Activity, HeadphonesIcon, UserCheck
} from "lucide-react"
import type { InternalMetricsData } from "@/lib/types"

// Sample internal metrics data for development
const SAMPLE_INTERNAL_METRICS: InternalMetricsData = {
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
}

const PROVIDER_ICONS = {
  "Dr. Warren": Stethoscope,
  "Advik": Dumbbell,
  "Carla": Apple,
  "Rachel": Activity,
  "Ruby": HeadphonesIcon,
  "Neel": UserCheck
}

const PROVIDER_COLORS = {
  "Dr. Warren": "text-red-600 bg-red-50",
  "Advik": "text-blue-600 bg-blue-50", 
  "Carla": "text-green-600 bg-green-50",
  "Rachel": "text-purple-600 bg-purple-50",
  "Ruby": "text-orange-600 bg-orange-50",
  "Neel": "text-indigo-600 bg-indigo-50"
}

export function InternalMetricsDashboard() {
  const [metricsData, setMetricsData] = useState<InternalMetricsData | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [selectedMonth, setSelectedMonth] = useState<string>("all")
  const [filteredData, setFilteredData] = useState<InternalMetricsData | null>(null)

  const loadSampleData = () => {
    setMetricsData(SAMPLE_INTERNAL_METRICS)
  }

  const loadInternalMetrics = async () => {
    setLoading(true)
    setError(null)

    try {
      const data = await api.getInternalMetrics()
      setMetricsData(data)
    } catch (err) {
      console.error("API call failed, using sample data:", err)
      loadSampleData()
      setError("Using sample data - API not available")
    } finally {
      setLoading(false)
    }
  }

  // Load metrics data on mount
  useEffect(() => {
    loadInternalMetrics()
  }, [])

  // Filter data when month selection changes
  useEffect(() => {
    if (!metricsData) {
      setFilteredData(null)
      return
    }

    if (selectedMonth === "all") {
      setFilteredData(metricsData)
    } else {
      const monthNum = parseInt(selectedMonth)
      const monthMetrics = metricsData.monthly_metrics.filter(m => m.month === monthNum)
      
      if (monthMetrics.length === 0) {
        // No data for this month
        setFilteredData({
          monthly_metrics: [],
          provider_utilization: {
            providers: {},
            total_hours: 0,
            total_cost: 0,
            average_utilization: 0
          },
          cost_trends: [],
          hours_trends: [],
          utilization_trends: []
        })
      } else {
        const monthData = monthMetrics[0]
        
        // Calculate providers for this month only
        const monthProviders: Record<string, { hours: number; cost: number; interactions: number }> = {}
        let totalHours = 0
        let totalCost = 0
        
        monthData.provider_metrics.forEach(pm => {
          if (!monthProviders[pm.provider_name]) {
            monthProviders[pm.provider_name] = { hours: 0, cost: 0, interactions: 0 }
          }
          monthProviders[pm.provider_name].hours += pm.total_hours
          monthProviders[pm.provider_name].interactions += pm.total_interactions
          totalHours += pm.total_hours
        })
        
        // Calculate costs
        Object.entries(monthData.cost_breakdown).forEach(([provider, cost]) => {
          if (monthProviders[provider]) {
            monthProviders[provider].cost = cost
            totalCost += cost
          }
        })
        
        setFilteredData({
          monthly_metrics: monthMetrics,
          provider_utilization: {
            providers: monthProviders,
            total_hours: totalHours,
            total_cost: totalCost,
            average_utilization: monthData.utilization_rate
          },
          cost_trends: metricsData.cost_trends.filter(t => t.month === monthNum),
          hours_trends: metricsData.hours_trends.filter(t => t.month === monthNum),
          utilization_trends: metricsData.utilization_trends.filter(t => t.month === monthNum)
        })
      }
    }
  }, [metricsData, selectedMonth])

  if (loading) {
    return (
      <div className="space-y-6">
        {/* Controls Skeleton */}
        <Card>
          <CardHeader className="pb-4">
            <CardTitle className="text-lg">Internal Metrics Controls</CardTitle>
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

        {/* Provider Cards Skeleton */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {Array.from({ length: 6 }).map((_, i) => (
            <DashboardCardSkeleton key={i} />
          ))}
        </div>

        {/* Charts Skeleton */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {Array.from({ length: 3 }).map((_, i) => (
            <ChartSkeleton key={i} />
          ))}
        </div>
      </div>
    )
  }

  if (!filteredData) {
    return <DashboardEmptyState onRefresh={loadInternalMetrics} />
  }

  const utilization = filteredData.provider_utilization
  const currentCost = filteredData.cost_trends[filteredData.cost_trends.length - 1]?.value || 0
  const currentHours = filteredData.hours_trends[filteredData.hours_trends.length - 1]?.value || 0
  const currentUtilization = filteredData.utilization_trends[filteredData.utilization_trends.length - 1]?.value || 0

  return (
    <div className="space-y-6">
      {/* Controls */}
      <Card>
        <CardHeader className="pb-4">
          <CardTitle className="text-lg">Internal Metrics Dashboard</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <p className="text-sm text-slate-600">
                Track provider hours, costs, and utilization across all care team members.
              </p>
              <div className="flex items-center gap-2">
                <span className="text-sm font-medium text-slate-700">Filter by Month:</span>
                <Select value={selectedMonth} onValueChange={setSelectedMonth}>
                  <SelectTrigger className="w-40">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All Months</SelectItem>
                    {metricsData?.monthly_metrics.map((month) => (
                      <SelectItem key={month.month} value={month.month.toString()}>
                        Month {month.month} ({month.period?.split(' - ')[0] || `Month ${month.month}`})
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            </div>
            <Button onClick={loadInternalMetrics} disabled={loading} className="transition-all hover:scale-105">
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                  Loading...
                </>
              ) : (
                <>
                  <RefreshCw className="w-4 h-4 mr-2" />
                  Refresh Metrics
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
            title: "Total Hours",
            value: `${utilization.total_hours.toFixed(1)}h`,
            change: `${currentHours.toFixed(1)}h this month`,
            color: "text-blue-600",
            icon: Clock,
          },
          {
            title: "Total Cost",
            value: `$${utilization.total_cost.toLocaleString()}`,
            change: `$${currentCost.toLocaleString()} this month`,
            color: "text-green-600",
            icon: DollarSign,
          },
          {
            title: "Active Providers",
            value: Object.keys(utilization.providers).length.toString(),
            change: "All specialties covered",
            color: "text-purple-600",
            icon: Users,
          },
          {
            title: "Utilization Rate",
            value: `${currentUtilization.toFixed(1)}%`,
            change: `Avg: ${utilization.average_utilization.toFixed(1)}%`,
            color: "text-orange-600",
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
                </div>
              </div>
              <p className="text-xs text-slate-500 mt-1">{metric.change}</p>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Provider Breakdown Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {Object.entries(utilization.providers).map(([providerName, data], index) => {
          const Icon = PROVIDER_ICONS[providerName as keyof typeof PROVIDER_ICONS] || Users
          const colorClass = PROVIDER_COLORS[providerName as keyof typeof PROVIDER_COLORS] || "text-gray-600 bg-gray-50"
          
          return (
            <Card
              key={providerName}
              className="animate-in slide-in-from-bottom duration-500 hover:shadow-lg transition-shadow"
              style={{ animationDelay: `${(index + 4) * 100}ms` }}
            >
              <CardHeader className="pb-3">
                <div className="flex items-center gap-3">
                  <div className={`p-2 rounded-lg ${colorClass}`}>
                    <Icon className="w-5 h-5" />
                  </div>
                  <div>
                    <CardTitle className="text-sm font-semibold">{providerName}</CardTitle>
                    <p className="text-xs text-slate-500">Healthcare Provider</p>
                  </div>
                </div>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="flex justify-between items-center">
                  <span className="text-xs text-slate-600">Hours:</span>
                  <span className="font-semibold text-sm">{data.hours.toFixed(1)}h</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-xs text-slate-600">Cost:</span>
                  <span className="font-semibold text-sm">${data.cost.toLocaleString()}</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-xs text-slate-600">Interactions:</span>
                  <span className="font-semibold text-sm">{data.interactions}</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-xs text-slate-600">Cost/Hour:</span>
                  <span className="font-semibold text-sm">
                    ${data.hours > 0 ? (data.cost / data.hours).toFixed(0) : 0}
                  </span>
                </div>
              </CardContent>
            </Card>
          )
        })}
      </div>

      {/* Trend Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="animate-in slide-in-from-bottom duration-700" style={{ animationDelay: "1000ms" }}>
          <MetricChart
            title={selectedMonth === "all" ? "Monthly Care Hours" : `Month ${selectedMonth} Care Hours`}
            data={filteredData.hours_trends}
            type="line"
            color="#3b82f6"
            unit="h"
            targetLabel={selectedMonth === "all" ? "Total provider hours per month" : "Provider hours for this month"}
            yAxisDomain={selectedMonth === "all" ? [0, 300] : [0, 300]}
          />
        </div>
        
        <div className="animate-in slide-in-from-bottom duration-700" style={{ animationDelay: "1100ms" }}>
          <MetricChart
            title={selectedMonth === "all" ? "Monthly Care Costs" : `Month ${selectedMonth} Care Costs`}
            data={filteredData.cost_trends}
            type="bar"
            color="#10b981"
            unit="$"
            targetLabel={selectedMonth === "all" ? "Total care costs per month" : "Care costs for this month"}
            yAxisDomain={selectedMonth === "all" ? [0, 9000] : [0, 9000]}
          />
        </div>
      </div>

      {/* Utilization Chart */}
      <div className="animate-in slide-in-from-bottom duration-700" style={{ animationDelay: "1200ms" }}>
        <MetricChart
          title={selectedMonth === "all" ? "Provider Utilization Rate" : `Month ${selectedMonth} Utilization Rate`}
          data={filteredData.utilization_trends}
          type="line"
          color="#f59e0b"
          unit="%"
          target={80}
          targetLabel="Target: 80% utilization for optimal efficiency"
          yAxisDomain={selectedMonth === "all" ? [0, 30] : [0, 30]}
        />
      </div>
    </div>
  )
}
