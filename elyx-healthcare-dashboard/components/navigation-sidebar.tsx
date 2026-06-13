"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { MessageCircle, TimerIcon as Timeline, BarChart3, DollarSign } from "lucide-react"
import { cn } from "@/lib/utils"
import { ApiStatus } from "./api-status"

const navigationItems = [
  {
    name: "Dashboard",
    href: "/",
    icon: BarChart3,
    description: "Health metrics and progress charts",
  },
  {
    name: "Chat Viewer",
    href: "/chat",
    icon: MessageCircle,
    description: "WhatsApp-style conversations with care team",
  },
  {
    name: "Timeline View",
    href: "/timeline",
    icon: Timeline,
    description: "8-month progress timeline with key milestones",
  },
  {
    name: "Internal Metrics",
    href: "/internal-metrics",
    icon: DollarSign,
    description: "Provider hours, costs, and utilization tracking",
  },
]

export function NavigationSidebar() {
  const pathname = usePathname()

  return (
    <div className="flex h-full w-64 flex-col bg-white border-r border-slate-200">
      {/* Logo/Brand Section */}
      <div className="flex h-16 items-center justify-between px-6 border-b border-slate-200">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
            <BarChart3 className="w-5 h-5 text-white" />
          </div>
          <span className="font-semibold text-slate-900">Elyx Life</span>
        </div>
        <ApiStatus />
      </div>

      {/* Navigation Items */}
      <nav className="flex-1 px-4 py-6">
        <div className="space-y-2">
          {navigationItems.map((item) => {
            const isActive = pathname === item.href
            const Icon = item.icon

            return (
              <Link
                key={item.name}
                href={item.href}
                className={cn(
                  "flex items-center gap-3 px-3 py-3 rounded-lg text-sm font-medium transition-colors",
                  isActive
                    ? "bg-blue-50 text-blue-700 border border-blue-200"
                    : "text-slate-600 hover:text-slate-900 hover:bg-slate-50",
                )}
              >
                <Icon className={cn("w-5 h-5", isActive ? "text-blue-600" : "text-slate-400")} />
                <div className="flex-1">
                  <div className={cn("font-medium", isActive ? "text-blue-700" : "text-slate-700")}>{item.name}</div>
                  <div className="text-xs text-slate-500 mt-0.5">{item.description}</div>
                </div>
              </Link>
            )
          })}
        </div>
      </nav>

      {/* Patient Info Section */}
      <div className="px-4 py-4 border-t border-slate-200">
        <div className="flex items-center gap-3 px-3 py-2">
          <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-emerald-500 rounded-full flex items-center justify-center">
            <span className="text-white font-medium text-sm">AM</span>
          </div>
          <div className="flex-1 min-w-0">
            <div className="font-medium text-slate-900 truncate">Ananya Mehta</div>
            <div className="text-xs text-slate-500">Senior Product Manager</div>
          </div>
        </div>
      </div>
    </div>
  )
}
