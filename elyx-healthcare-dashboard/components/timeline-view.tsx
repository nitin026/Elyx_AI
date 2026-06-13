"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { MonthCard } from "./month-card"
import { TimelineCardSkeleton } from "./loading-skeleton"
import { TimelineEmptyState } from "./empty-state"
import { api } from "@/lib/api"
import { Loader2, RefreshCw, RotateCcw } from "lucide-react"
import { useRouter } from "next/navigation"
import type { MonthCard as MonthCardType } from "@/lib/types"

// Sample timeline data for development
const SAMPLE_TIMELINE_DATA: MonthCardType[] = [
  {
    month: 1,
    period: "Feb 2025",
    adherence_pct: 45,
    key_metrics: {
      HbA1c: 6.1,
      HRV_median: 46,
      sleep_latency: 32,
    },
    events: [
      "Initial health assessment completed",
      "Prediabetes diagnosis confirmed",
      "Care team introductions",
      "Baseline wearable data collection started",
    ],
    mood: "Motivated",
  },
  {
    month: 2,
    period: "Mar 2025",
    adherence_pct: 52,
    key_metrics: {
      HbA1c: 6.0,
      HRV_median: 47,
      sleep_latency: 28,
    },
    events: ["First nutrition plan adjustments", "Sleep routine optimization", "Exercise program introduction"],
    mood: "Improving",
  },
  {
    month: 3,
    period: "Apr 2025",
    adherence_pct: 58,
    key_metrics: {
      HbA1c: 5.8,
      HRV_median: 48,
      sleep_latency: 25,
    },
    events: [
      "First major HbA1c improvement",
      "Migraine frequency reduction noted",
      "Stress management techniques introduced",
    ],
    mood: "Great",
  },
  {
    month: 4,
    period: "May 2025",
    adherence_pct: 61,
    key_metrics: {
      HbA1c: 5.7,
      HRV_median: 49,
      sleep_latency: 22,
    },
    events: ["Consistent sleep pattern established", "Work-life balance improvements", "Advanced nutrition coaching"],
    mood: "Excellent",
  },
  {
    month: 5,
    period: "Jun 2025",
    adherence_pct: 55,
    key_metrics: {
      HbA1c: 5.8,
      HRV_median: 48,
      sleep_latency: 24,
    },
    events: [
      "Work stress spike - travel season",
      "Adaptation strategies implemented",
      "Remote coaching sessions increased",
    ],
    mood: "Stable",
  },
  {
    month: 6,
    period: "Jul 2025",
    adherence_pct: 63,
    key_metrics: {
      HbA1c: 5.7,
      HRV_median: 50,
      sleep_latency: 20,
    },
    events: ["Recovery from stress period", "New exercise routine integration", "Mindfulness practice consistency"],
    mood: "Good",
  },
  {
    month: 7,
    period: "Aug 2025",
    adherence_pct: 67,
    key_metrics: {
      HbA1c: 5.6,
      HRV_median: 51,
      sleep_latency: 18,
    },
    events: ["Target HbA1c achieved!", "Sleep quality optimization complete", "Migraine episodes minimal"],
    mood: "Excellent",
  },
  {
    month: 8,
    period: "Sep 2025",
    adherence_pct: 70,
    key_metrics: {
      HbA1c: 5.6,
      HRV_median: 52,
      sleep_latency: 17,
    },
    events: ["Graduation preparation", "Long-term maintenance plan created", "Success celebration with team"],
    mood: "Excellent",
  },
]

export function TimelineView() {
  const [timelineData, setTimelineData] = useState<MonthCardType[]>([])
  const [loading, setLoading] = useState(false)
  const [resetting, setResetting] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const router = useRouter()

  const loadSampleData = () => {
    setTimelineData(SAMPLE_TIMELINE_DATA)
  }

  const loadTimelineData = async () => {
    setLoading(true)
    setError(null)

    try {
      // Try to load data for all 8 months
      const promises = Array.from({ length: 8 }, (_, i) => api.getMonthSummary(i + 1).catch(() => null))

      const results = await Promise.all(promises)
      const validData = results.filter(Boolean)

      if (validData.length > 0) {
        setTimelineData(validData)
      } else {
        throw new Error("No valid data from API")
      }
    } catch (err) {
      console.error("API call failed, using sample data:", err)
      loadSampleData()
      setError("Using sample data - API not available")
    } finally {
      setLoading(false)
    }
  }

  const handleMonthClick = (month: number) => {
    // Navigate to chat viewer with the selected month
    router.push(`/chat?month=${month}&week=1`)
  }

  const resetToMonth1 = async () => {
    setResetting(true)
    setError(null)

    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/reset_to_month1`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      })

      const data = await response.json()

      if (data.success) {
        // Reset to only Month 1 data
        setTimelineData(SAMPLE_TIMELINE_DATA.slice(0, 1))
        setError(`✅ Reset successful! ${data.message}`)
      } else {
        throw new Error(data.detail || "Reset failed")
      }
    } catch (err) {
      console.error("Reset failed:", err)
      setError(`❌ Reset failed: ${err instanceof Error ? err.message : "Unknown error"}`)
    } finally {
      setResetting(false)
    }
  }

  // Load sample data on mount
  useEffect(() => {
    loadSampleData()
  }, [])

  return (
    <div className="space-y-6">
      {/* Controls */}
      <Card>
        <CardHeader className="pb-4">
          <CardTitle className="text-lg">Timeline Controls</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-between">
            <p className="text-sm text-slate-600">
              Click on any month card to view detailed conversations from that period.
            </p>
            <div className="flex gap-2">
              <Button
                onClick={resetToMonth1}
                disabled={resetting}
                variant="destructive"
                size="sm"
                className="transition-all hover:scale-105"
              >
                {resetting ? (
                  <>
                    <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                    Resetting...
                  </>
                ) : (
                  <>
                    <RotateCcw className="w-4 h-4 mr-2" />
                    Reset to Month 1
                  </>
                )}
              </Button>
              
              <Button onClick={loadTimelineData} disabled={loading} className="transition-all hover:scale-105">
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
          </div>

          {error && (
            <div className="mt-3 p-3 bg-amber-50 border border-amber-200 rounded-lg animate-in fade-in duration-300">
              <p className="text-sm text-amber-700">{error}</p>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Timeline */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">8-Month Health Journey Timeline</CardTitle>
          <p className="text-sm text-slate-600">February 2025 - September 2025 • Health Transformation Progress</p>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="overflow-x-auto pb-4">
              <div className="flex gap-6 min-w-max">
                {Array.from({ length: 8 }).map((_, i) => (
                  <TimelineCardSkeleton key={i} />
                ))}
              </div>
            </div>
          ) : timelineData.length === 0 ? (
            <TimelineEmptyState onRefresh={loadTimelineData} />
          ) : (
            <div className="overflow-x-auto pb-4">
              <div className="flex gap-6 min-w-max">
                {timelineData.map((monthData, index) => (
                  <div
                    key={monthData.month}
                    className="animate-in slide-in-from-right duration-500"
                    style={{ animationDelay: `${index * 100}ms` }}
                  >
                    <MonthCard monthData={monthData} onClick={() => handleMonthClick(monthData.month)} />
                  </div>
                ))}
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Legend */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Timeline Legend</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 text-sm">
            <div className="space-y-2">
              <h4 className="font-medium text-slate-700">Adherence Colors</h4>
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 bg-emerald-600 rounded-full" />
                  <span className="text-slate-600">70%+ - Excellent</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 bg-amber-600 rounded-full" />
                  <span className="text-slate-600">50-69% - Good</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 bg-red-600 rounded-full" />
                  <span className="text-slate-600">&lt;50% - Needs Focus</span>
                </div>
              </div>
            </div>

            <div className="space-y-2">
              <h4 className="font-medium text-slate-700">Key Metrics</h4>
              <div className="space-y-1 text-slate-600">
                <div>HbA1c: Target &lt;5.6%</div>
                <div>HRV: Higher is better</div>
                <div>Sleep Latency: Target &lt;20min</div>
              </div>
            </div>

            <div className="space-y-2">
              <h4 className="font-medium text-slate-700">Interaction</h4>
              <div className="text-slate-600">
                Click any month card to view detailed conversations and progress from that period.
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
