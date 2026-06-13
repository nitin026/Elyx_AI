"use client"

import { Card, CardContent, CardHeader } from "@/components/ui/card"
import { Progress } from "@/components/ui/progress"
import { Badge } from "@/components/ui/badge"
import { cn } from "@/lib/utils"
import { TrendingUp, TrendingDown, Minus, Calendar } from "lucide-react"
import type { MonthCard as MonthCardType } from "@/lib/types"

interface MonthCardProps {
  monthData: MonthCardType
  onClick: () => void
}

export function MonthCard({ monthData, onClick }: MonthCardProps) {
  const getTrendIcon = (value: number, target: number, isLowerBetter = false) => {
    const isImproving = isLowerBetter ? value < target : value > target
    if (isImproving) return <TrendingUp className="w-3 h-3 text-emerald-600" />
    if (Math.abs(value - target) < 0.1) return <Minus className="w-3 h-3 text-amber-600" />
    return <TrendingDown className="w-3 h-3 text-red-600" />
  }

  const getAdherenceColor = (percentage: number) => {
    if (percentage >= 70) return "text-emerald-600"
    if (percentage >= 50) return "text-amber-600"
    return "text-red-600"
  }

  const getMoodColor = (mood: string) => {
    switch (mood.toLowerCase()) {
      case "excellent":
      case "great":
        return "bg-emerald-100 text-emerald-700"
      case "good":
      case "improving":
        return "bg-blue-100 text-blue-700"
      case "stable":
      case "okay":
        return "bg-amber-100 text-amber-700"
      default:
        return "bg-slate-100 text-slate-700"
    }
  }

  return (
    <Card
      className="w-80 flex-shrink-0 cursor-pointer transition-all duration-300 hover:shadow-xl hover:scale-105 hover:-translate-y-1 border-2 hover:border-blue-200 group"
      onClick={onClick}
    >
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 bg-gradient-to-br from-blue-600 to-blue-700 rounded-full flex items-center justify-center shadow-lg group-hover:shadow-xl transition-shadow">
              <span className="text-white font-bold text-lg">{monthData.month}</span>
            </div>
            <div>
              <h3 className="font-semibold text-slate-900 group-hover:text-blue-700 transition-colors">
                {monthData.period}
              </h3>
              <Badge className={cn("text-xs transition-all", getMoodColor(monthData.mood))}>{monthData.mood}</Badge>
            </div>
          </div>
          <Calendar className="w-5 h-5 text-slate-400 group-hover:text-blue-500 transition-colors" />
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        {/* Adherence Progress */}
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-sm font-medium text-slate-700">Adherence</span>
            <span className={cn("text-sm font-bold transition-colors", getAdherenceColor(monthData.adherence_pct))}>
              {monthData.adherence_pct}%
            </span>
          </div>
          <Progress value={monthData.adherence_pct} className="h-2 transition-all" />
        </div>

        {/* Key Metrics */}
        <div className="space-y-3">
          <h4 className="text-sm font-medium text-slate-700">Key Metrics</h4>

          {monthData.key_metrics.HbA1c && (
            <div className="flex items-center justify-between text-sm">
              <span className="text-slate-600">HbA1c</span>
              <div className="flex items-center gap-1">
                <span className="font-medium">{monthData.key_metrics.HbA1c}%</span>
                {getTrendIcon(monthData.key_metrics.HbA1c, 5.6, true)}
              </div>
            </div>
          )}

          {monthData.key_metrics.HRV_median && (
            <div className="flex items-center justify-between text-sm">
              <span className="text-slate-600">HRV</span>
              <div className="flex items-center gap-1">
                <span className="font-medium">{monthData.key_metrics.HRV_median}ms</span>
                {getTrendIcon(monthData.key_metrics.HRV_median, 50)}
              </div>
            </div>
          )}

          {monthData.key_metrics.sleep_latency && (
            <div className="flex items-center justify-between text-sm">
              <span className="text-slate-600">Sleep Latency</span>
              <div className="flex items-center gap-1">
                <span className="font-medium">{monthData.key_metrics.sleep_latency}min</span>
                {getTrendIcon(monthData.key_metrics.sleep_latency, 20, true)}
              </div>
            </div>
          )}
        </div>

        {/* Events */}
        {monthData.events.length > 0 && (
          <div className="space-y-2">
            <h4 className="text-sm font-medium text-slate-700">Key Events</h4>
            <ul className="space-y-1">
              {monthData.events.slice(0, 3).map((event, index) => (
                <li key={index} className="text-xs text-slate-600 flex items-start gap-1">
                  <span className="w-1 h-1 bg-slate-400 rounded-full mt-1.5 flex-shrink-0" />
                  <span className="line-clamp-2">{event}</span>
                </li>
              ))}
              {monthData.events.length > 3 && (
                <li className="text-xs text-slate-500 italic">+{monthData.events.length - 3} more events</li>
              )}
            </ul>
          </div>
        )}
      </CardContent>
    </Card>
  )
}
