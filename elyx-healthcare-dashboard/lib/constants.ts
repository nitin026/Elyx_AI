// Constants and sample data for Elyx Life
import type { MemberProfile, TeamMember } from "./types"

export const MEMBER_PROFILE: MemberProfile = {
  name: "Ananya Mehta",
  age: 39,
  location: "Bangalore, India",
  job: "Senior Product Manager",
  conditions: ["Prediabetes", "Migraines", "Sleep Issues"],
}

export const CARE_TEAM: TeamMember[] = [
  { name: "Ruby", role: "Concierge", color: "#F59E0B" },
  { name: "Dr. Warren", role: "Medical", color: "#3B82F6" },
  { name: "Advik", role: "Performance", color: "#10B981" },
  { name: "Carla", role: "Nutrition", color: "#8B5CF6" },
  { name: "Rachel", role: "Physio", color: "#EF4444" },
  { name: "Neel", role: "Lead Concierge", color: "#6B7280" },
]

export const SAMPLE_METRICS = {
  hba1c_baseline: 6.1,
  hba1c_month3: 5.8,
  hba1c_target: 5.6,
  hrv_baseline: 46,
  hrv_current: 49,
  sleep_latency_baseline: 30,
  sleep_latency_current: 18,
}

export const JOURNEY_DATES = {
  start: "Feb 2025",
  end: "Sep 2025",
  duration: "8-Month Health Transformation",
}
