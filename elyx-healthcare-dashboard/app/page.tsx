import { DashboardOverview } from "@/components/dashboard-overview"
import { MEMBER_PROFILE, JOURNEY_DATES } from "@/lib/constants"

export default function DashboardPage() {
  return (
    <div className="min-h-full bg-slate-50">
      {/* Header */}
      <header className="bg-white border-b border-slate-200 px-6 py-4">
        <div className="max-w-7xl mx-auto">
          <h1 className="text-2xl font-semibold text-slate-900">{MEMBER_PROFILE.name}'s Elyx Journey</h1>
          <p className="text-slate-600 mt-1">
            [{JOURNEY_DATES.start} - {JOURNEY_DATES.end}] • {JOURNEY_DATES.duration}
          </p>
        </div>
      </header>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-6 py-8">
        <DashboardOverview />
      </div>
    </div>
  )
}
