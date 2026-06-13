"use client"

import type React from "react"

import { Card, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { MessageCircle, TimerIcon as Timeline, BarChart3, RefreshCw } from "lucide-react"

interface EmptyStateProps {
  icon: React.ComponentType<{ className?: string }>
  title: string
  description: string
  action?: {
    label: string
    onClick: () => void
  }
}

export function EmptyState({ icon: Icon, title, description, action }: EmptyStateProps) {
  return (
    <Card>
      <CardContent className="flex flex-col items-center justify-center py-12">
        <div className="w-16 h-16 bg-slate-100 rounded-full flex items-center justify-center mb-4">
          <Icon className="w-8 h-8 text-slate-400" />
        </div>
        <h3 className="text-lg font-medium text-slate-900 mb-2">{title}</h3>
        <p className="text-sm text-slate-600 text-center max-w-sm mb-6">{description}</p>
        {action && (
          <Button onClick={action.onClick} variant="outline">
            <RefreshCw className="w-4 h-4 mr-2" />
            {action.label}
          </Button>
        )}
      </CardContent>
    </Card>
  )
}

export function ChatEmptyState({ onGenerate }: { onGenerate: () => void }) {
  return (
    <EmptyState
      icon={MessageCircle}
      title="No conversations yet"
      description="Click 'Generate Week' to load conversations between Ananya and her care team for the selected time period."
      action={{
        label: "Generate Conversations",
        onClick: onGenerate,
      }}
    />
  )
}

export function TimelineEmptyState({ onRefresh }: { onRefresh: () => void }) {
  return (
    <EmptyState
      icon={Timeline}
      title="Timeline data unavailable"
      description="Unable to load the health journey timeline. This might be due to API connectivity issues."
      action={{
        label: "Retry Loading",
        onClick: onRefresh,
      }}
    />
  )
}

export function DashboardEmptyState({ onRefresh }: { onRefresh: () => void }) {
  return (
    <EmptyState
      icon={BarChart3}
      title="Dashboard data unavailable"
      description="Unable to load health metrics and charts. Please check your connection and try again."
      action={{
        label: "Reload Dashboard",
        onClick: onRefresh,
      }}
    />
  )
}
