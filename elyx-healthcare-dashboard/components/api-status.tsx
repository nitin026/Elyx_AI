"use client"

import { useApiHealth } from "@/hooks/use-api"
import { Badge } from "@/components/ui/badge"
import { Wifi, WifiOff, Loader2 } from "lucide-react"

export function ApiStatus() {
  const isHealthy = useApiHealth()

  if (isHealthy === null) {
    return (
      <Badge variant="secondary" className="gap-1">
        <Loader2 className="w-3 h-3 animate-spin" />
        Checking API...
      </Badge>
    )
  }

  return (
    <Badge variant={isHealthy ? "default" : "secondary"} className="gap-1">
      {isHealthy ? (
        <>
          <Wifi className="w-3 h-3" />
          API Connected
        </>
      ) : (
        <>
          <WifiOff className="w-3 h-3" />
          Using Sample Data
        </>
      )}
    </Badge>
  )
}
