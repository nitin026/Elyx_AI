from pydantic import BaseModel
from typing import List, Dict, Optional, Any
from datetime import datetime
import yaml

class PersonaConfig(BaseModel):
    name: str
    age: int
    gender: str
    location: str
    family: str
    job: str
    travel_pattern: str
    conditions: Dict[str, Any]
    wearables: List[str]
    personality: str
    goals_12_months: List[str]
    elyx_team: Dict[str, Dict[str, str]]

class KeyMetrics(BaseModel):
    HbA1c: Optional[float] = None
    LDL: Optional[float] = None
    HRV_median: Optional[float] = None
    RHR: Optional[int] = None
    sleep_latency: Optional[float] = None

class MonthlyState(BaseModel):
    month: int
    period: str
    persona: Dict[str, Any]
    conditions: List[str]
    key_metrics: KeyMetrics
    events: List[str]
    issues: List[str]
    interventions: Dict[str, List[str]]
    adherence_pct: int
    mood: str
    decisions_and_rationale: List[str]
    promises_next_month: List[str]
    attachments_sent: List[str]

class WearableData(BaseModel):
    date: str
    hrv: float
    rhr: int
    steps: int
    sleep_latency: float
    travel: int  # 0 or 1
    strain: float

class ChatMessage(BaseModel):
    timestamp: str
    name: str
    role: str
    message: str

class WeekData(BaseModel):
    week_number: int
    start_date: str
    end_date: str
    messages: List[ChatMessage]

class CritiqueReport(BaseModel):
    score: float
    fail_reasons: List[str]
    suggested_edits: List[str]
    missing_requirements: List[str]
    metrics: Dict[str, Any]

class GenerationResult(BaseModel):
    chat_text: str
    critique_report: CritiqueReport
    iterations: int
    final_score: float

def load_yaml_file(file_path: str) -> Dict[str, Any]:
    """Load YAML file and return as dictionary"""
    with open(file_path, 'r') as file:
        return yaml.safe_load(file)

def save_yaml_file(data: Dict[str, Any], file_path: str) -> None:
    """Save dictionary as YAML file"""
    with open(file_path, 'w') as file:
        yaml.dump(data, file, default_flow_style=False, sort_keys=False)

# Internal Metrics Models
class ProviderInteraction(BaseModel):
    provider_name: str
    provider_role: str  # "Medical", "Performance", "Nutrition", "Physio", "Concierge"
    interaction_type: str  # "chat_response", "consultation", "plan_review", "emergency"
    duration_minutes: float
    timestamp: datetime
    member_id: str
    month: int
    week: Optional[int] = None
    complexity_score: int = 1  # 1-5 scale for complexity
    follow_up_required: bool = False

class WeeklyProviderMetrics(BaseModel):
    week_start: str
    week_end: str
    provider_name: str
    provider_role: str
    total_hours: float
    total_interactions: int
    member_interactions: int
    consultation_hours: float
    chat_response_hours: float
    plan_review_hours: float
    emergency_hours: float
    average_complexity: float
    follow_up_rate: float

class MonthlyProviderMetrics(BaseModel):
    month: int
    period: str
    provider_metrics: List[WeeklyProviderMetrics]
    total_provider_hours: float
    cost_breakdown: Dict[str, float]  # provider_name -> total_cost
    utilization_rate: float  # percentage of available hours used
    member_satisfaction_score: Optional[float] = None

class InternalMetricsTracker(BaseModel):
    member_id: str
    interactions: List[ProviderInteraction]
    monthly_summaries: List[MonthlyProviderMetrics]
    total_care_hours: float
    total_care_cost: float
    
    def add_interaction(self, interaction: ProviderInteraction):
        """Add a new provider interaction"""
        self.interactions.append(interaction)
        self.total_care_hours += interaction.duration_minutes / 60.0
    
    def get_monthly_metrics(self, month: int) -> Optional[MonthlyProviderMetrics]:
        """Get metrics for a specific month"""
        for summary in self.monthly_summaries:
            if summary.month == month:
                return summary
        return None
