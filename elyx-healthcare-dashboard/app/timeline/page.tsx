import { TimelineView } from "@/components/timeline-view"

export default function TimelinePage() {
  return (
    <div className="min-h-full bg-slate-50">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 px-6 py-4">
        <div className="max-w-7xl mx-auto">
          <h1 className="text-2xl font-semibold text-slate-900">Timeline View</h1>
          <p className="text-slate-600 mt-1">8-month progress timeline with key milestones</p>
        </div>
      </header>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-6 py-8">
        <TimelineView />
      </div>
    </div>
  )
}
