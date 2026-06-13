import { cn } from "@/lib/utils"

interface SkeletonProps {
  className?: string
}

export function Skeleton({ className }: SkeletonProps) {
  return <div className={cn("animate-pulse rounded-md bg-slate-200", className)} />
}

export function ChatMessageSkeleton() {
  return (
    <div className="space-y-4">
      {Array.from({ length: 5 }).map((_, i) => (
        <div key={i} className={cn("flex w-full", i % 2 === 0 ? "justify-start" : "justify-end")}>
          <div className="max-w-[70%] space-y-2">
            <Skeleton className="h-3 w-24" />
            <Skeleton className={cn("h-16 rounded-2xl", i % 2 === 0 ? "rounded-bl-md" : "rounded-br-md")} />
          </div>
        </div>
      ))}
    </div>
  )
}

export function TimelineCardSkeleton() {
  return (
    <div className="w-80 flex-shrink-0 p-6 bg-white rounded-lg border border-slate-200">
      <div className="flex items-center gap-3 mb-4">
        <Skeleton className="w-12 h-12 rounded-full" />
        <div className="space-y-2">
          <Skeleton className="h-4 w-20" />
          <Skeleton className="h-3 w-16" />
        </div>
      </div>
      <div className="space-y-3">
        <div className="space-y-2">
          <div className="flex justify-between">
            <Skeleton className="h-3 w-16" />
            <Skeleton className="h-3 w-8" />
          </div>
          <Skeleton className="h-2 w-full" />
        </div>
        <div className="space-y-2">
          <Skeleton className="h-3 w-20" />
          <Skeleton className="h-3 w-full" />
          <Skeleton className="h-3 w-3/4" />
        </div>
      </div>
    </div>
  )
}

export function ChartSkeleton() {
  return (
    <div className="p-6 bg-white rounded-lg border border-slate-200">
      <div className="space-y-4">
        <div className="space-y-2">
          <Skeleton className="h-5 w-32" />
          <Skeleton className="h-3 w-48" />
        </div>
        <Skeleton className="h-64 w-full" />
      </div>
    </div>
  )
}

export function DashboardCardSkeleton() {
  return (
    <div className="p-6 bg-white rounded-lg border border-slate-200">
      <div className="space-y-3">
        <Skeleton className="h-4 w-24" />
        <div className="flex items-center gap-2">
          <Skeleton className="h-8 w-16" />
          <Skeleton className="h-4 w-4" />
          <Skeleton className="h-3 w-8" />
        </div>
        <Skeleton className="h-3 w-20" />
      </div>
    </div>
  )
}
