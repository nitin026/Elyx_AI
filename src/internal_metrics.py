#!/usr/bin/env python3
"""
Internal Metrics Tracker - Tracks provider hours, consultations, and care costs
"""

import os
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import defaultdict
import pandas as pd

from .models import (
    ProviderInteraction, WeeklyProviderMetrics, MonthlyProviderMetrics, 
    InternalMetricsTracker, ChatMessage
)

class InternalMetricsService:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.metrics_dir = os.path.join(data_dir, "internal_metrics")
        os.makedirs(self.metrics_dir, exist_ok=True)
        
        # Provider hourly rates (SGD)
        self.provider_rates = {
            "Dr. Warren": 180.0,  # Medical specialist
            "Advik": 120.0,       # Performance coach
            "Carla": 100.0,       # Nutritionist
            "Rachel": 110.0,      # Physiotherapist
            "Ruby": 80.0,         # Concierge
            "Neel": 150.0         # Lead concierge
        }
        
        # Complexity multipliers for different interaction types
        self.complexity_multipliers = {
            "emergency": 2.0,
            "consultation": 1.5,
            "plan_review": 1.3,
            "chat_response": 1.0,
            "follow_up": 0.8
        }
    
    def track_chat_interaction(self, messages: List[ChatMessage], month: int, week: int) -> List[ProviderInteraction]:
        """Track provider interactions from generated chat messages"""
        interactions = []
        
        for message in messages:
            if message.name != "Ananya Mehta":  # Skip member messages
                provider_name = message.name
                provider_role = message.role.replace("(", "").replace(")", "")
                
                # Estimate duration based on message complexity
                duration = self._estimate_message_duration(message.message)
                complexity = self._calculate_message_complexity(message.message)
                
                interaction = ProviderInteraction(
                    provider_name=provider_name,
                    provider_role=provider_role,
                    interaction_type="chat_response",
                    duration_minutes=duration,
                    timestamp=self._parse_timestamp(message.timestamp),
                    member_id="ananya_mehta",
                    month=month,
                    week=week,
                    complexity_score=complexity,
                    follow_up_required=self._detect_follow_up_needed(message.message)
                )
                
                interactions.append(interaction)
        
        return interactions
    
    def track_consultation(self, provider_name: str, provider_role: str, 
                          duration_minutes: float, consultation_type: str,
                          month: int, week: Optional[int] = None) -> ProviderInteraction:
        """Track a consultation or longer interaction"""
        return ProviderInteraction(
            provider_name=provider_name,
            provider_role=provider_role,
            interaction_type=consultation_type,
            duration_minutes=duration_minutes,
            timestamp=datetime.now(),
            member_id="ananya_mehta",
            month=month,
            week=week,
            complexity_score=4 if consultation_type == "consultation" else 3,
            follow_up_required=consultation_type in ["consultation", "plan_review"]
        )
    
    def calculate_weekly_metrics(self, interactions: List[ProviderInteraction], 
                               week_start: str, week_end: str) -> List[WeeklyProviderMetrics]:
        """Calculate weekly metrics for all providers"""
        provider_data = defaultdict(list)
        
        # Group interactions by provider
        for interaction in interactions:
            provider_data[interaction.provider_name].append(interaction)
        
        weekly_metrics = []
        
        for provider_name, provider_interactions in provider_data.items():
            if not provider_interactions:
                continue
                
            total_minutes = sum(i.duration_minutes for i in provider_interactions)
            total_hours = total_minutes / 60.0
            
            # Break down by interaction type
            type_breakdown = defaultdict(float)
            for interaction in provider_interactions:
                type_breakdown[interaction.interaction_type] += interaction.duration_minutes / 60.0
            
            # Calculate averages
            avg_complexity = sum(i.complexity_score for i in provider_interactions) / len(provider_interactions)
            follow_up_rate = sum(1 for i in provider_interactions if i.follow_up_required) / len(provider_interactions)
            
            metrics = WeeklyProviderMetrics(
                week_start=week_start,
                week_end=week_end,
                provider_name=provider_name,
                provider_role=provider_interactions[0].provider_role,
                total_hours=total_hours,
                total_interactions=len(provider_interactions),
                member_interactions=1,  # Single member for now
                consultation_hours=type_breakdown.get("consultation", 0.0),
                chat_response_hours=type_breakdown.get("chat_response", 0.0),
                plan_review_hours=type_breakdown.get("plan_review", 0.0),
                emergency_hours=type_breakdown.get("emergency", 0.0),
                average_complexity=avg_complexity,
                follow_up_rate=follow_up_rate
            )
            
            weekly_metrics.append(metrics)
        
        return weekly_metrics
    
    def calculate_monthly_summary(self, month: int, period: str) -> MonthlyProviderMetrics:
        """Calculate monthly summary of all provider metrics"""
        # Load all interactions for the month
        interactions = self.load_monthly_interactions(month)
        
        if not interactions:
            return self._create_empty_monthly_metrics(month, period)
        
        # Calculate weekly breakdowns
        weekly_metrics = []
        month_start = datetime(2025, month + 1, 1)  # Month 1 = Feb = 2
        
        for week in range(4):
            week_start = month_start + timedelta(weeks=week)
            week_end = week_start + timedelta(days=6)
            
            week_interactions = [
                i for i in interactions 
                if week_start.date() <= i.timestamp.date() <= week_end.date()
            ]
            
            if week_interactions:
                week_metrics = self.calculate_weekly_metrics(
                    week_interactions,
                    week_start.strftime("%Y-%m-%d"),
                    week_end.strftime("%Y-%m-%d")
                )
                weekly_metrics.extend(week_metrics)
        
        # Calculate totals
        total_hours = sum(wm.total_hours for wm in weekly_metrics)
        
        # Calculate costs
        cost_breakdown = {}
        for metric in weekly_metrics:
            provider_rate = self.provider_rates.get(metric.provider_name, 100.0)
            cost_breakdown[metric.provider_name] = metric.total_hours * provider_rate
        
        # Calculate utilization (assuming 40 hours/week available per provider)
        available_hours = len(set(wm.provider_name for wm in weekly_metrics)) * 40 * 4  # 4 weeks
        utilization_rate = (total_hours / available_hours * 100) if available_hours > 0 else 0
        
        return MonthlyProviderMetrics(
            month=month,
            period=period,
            provider_metrics=weekly_metrics,
            total_provider_hours=total_hours,
            cost_breakdown=cost_breakdown,
            utilization_rate=utilization_rate,
            member_satisfaction_score=self._calculate_satisfaction_score(weekly_metrics)
        )
    
    def save_interaction(self, interaction: ProviderInteraction):
        """Save a single interaction to storage"""
        interactions_file = os.path.join(self.metrics_dir, f"m{interaction.month:02d}_interactions.json")
        
        # Load existing interactions
        if os.path.exists(interactions_file):
            with open(interactions_file, 'r') as f:
                data = json.load(f)
        else:
            data = {"interactions": []}
        
        # Add new interaction
        interaction_dict = interaction.dict()
        interaction_dict['timestamp'] = interaction_dict['timestamp'].isoformat()
        data["interactions"].append(interaction_dict)
        
        # Save back
        with open(interactions_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def save_monthly_metrics(self, metrics: MonthlyProviderMetrics):
        """Save monthly metrics summary"""
        metrics_file = os.path.join(self.metrics_dir, f"m{metrics.month:02d}_summary.json")
        
        metrics_dict = metrics.dict()
        
        with open(metrics_file, 'w') as f:
            json.dump(metrics_dict, f, indent=2)
    
    def load_monthly_interactions(self, month: int) -> List[ProviderInteraction]:
        """Load all interactions for a month"""
        interactions_file = os.path.join(self.metrics_dir, f"m{month:02d}_interactions.json")
        
        if not os.path.exists(interactions_file):
            return []
        
        with open(interactions_file, 'r') as f:
            data = json.load(f)
        
        interactions = []
        for item in data.get("interactions", []):
            item['timestamp'] = datetime.fromisoformat(item['timestamp'])
            interactions.append(ProviderInteraction(**item))
        
        return interactions
    
    def load_monthly_metrics(self, month: int) -> Optional[MonthlyProviderMetrics]:
        """Load monthly metrics summary"""
        metrics_file = os.path.join(self.metrics_dir, f"m{month:02d}_summary.json")
        
        if not os.path.exists(metrics_file):
            return None
        
        with open(metrics_file, 'r') as f:
            data = json.load(f)
        
        return MonthlyProviderMetrics(**data)
    
    def get_provider_utilization_report(self) -> Dict[str, Any]:
        """Generate provider utilization report across all months"""
        report = {
            "providers": {},
            "total_hours": 0,
            "total_cost": 0,
            "average_utilization": 0
        }
        
        all_metrics = []
        for month in range(1, 9):
            monthly_metrics = self.load_monthly_metrics(month)
            if monthly_metrics:
                all_metrics.append(monthly_metrics)
        
        if not all_metrics:
            return report
        
        # Aggregate by provider
        provider_totals = defaultdict(lambda: {"hours": 0, "cost": 0, "interactions": 0})
        
        for monthly in all_metrics:
            report["total_hours"] += monthly.total_provider_hours
            
            for provider_name, cost in monthly.cost_breakdown.items():
                provider_totals[provider_name]["cost"] += cost
                report["total_cost"] += cost
            
            for weekly in monthly.provider_metrics:
                provider_totals[weekly.provider_name]["hours"] += weekly.total_hours
                provider_totals[weekly.provider_name]["interactions"] += weekly.total_interactions
        
        report["providers"] = dict(provider_totals)
        report["average_utilization"] = sum(m.utilization_rate for m in all_metrics) / len(all_metrics)
        
        return report
    
    # Helper methods
    def _estimate_message_duration(self, message: str) -> float:
        """Estimate time to compose a message based on complexity"""
        word_count = len(message.split())
        
        # Base duration
        if word_count < 10:
            return 2.0  # 2 minutes for short responses
        elif word_count < 30:
            return 5.0  # 5 minutes for medium responses
        else:
            return 8.0  # 8 minutes for detailed responses
    
    def _calculate_message_complexity(self, message: str) -> int:
        """Calculate complexity score 1-5 based on message content"""
        complexity_indicators = [
            "attachment", "test", "result", "lab", "medication",
            "analysis", "review", "consultation", "emergency"
        ]
        
        score = 1
        message_lower = message.lower()
        
        for indicator in complexity_indicators:
            if indicator in message_lower:
                score += 1
        
        return min(5, score)
    
    def _detect_follow_up_needed(self, message: str) -> bool:
        """Detect if message requires follow-up"""
        follow_up_indicators = [
            "will follow up", "check back", "monitor", "track", 
            "next week", "review in", "schedule"
        ]
        
        return any(indicator in message.lower() for indicator in follow_up_indicators)
    
    def _parse_timestamp(self, timestamp_str: str) -> datetime:
        """Parse timestamp from chat format to datetime"""
        try:
            # Remove brackets and parse: "[02/15/25, 9:23 AM]"
            clean_ts = timestamp_str.strip("[]")
            return datetime.strptime(clean_ts, "%m/%d/%y, %I:%M %p")
        except:
            return datetime.now()
    
    def _create_empty_monthly_metrics(self, month: int, period: str) -> MonthlyProviderMetrics:
        """Create empty metrics for months with no data"""
        return MonthlyProviderMetrics(
            month=month,
            period=period,
            provider_metrics=[],
            total_provider_hours=0.0,
            cost_breakdown={},
            utilization_rate=0.0
        )
    
    def _calculate_satisfaction_score(self, weekly_metrics: List[WeeklyProviderMetrics]) -> float:
        """Calculate member satisfaction based on response quality"""
        if not weekly_metrics:
            return 0.0
        
        # Base score on complexity and follow-up rates
        avg_complexity = sum(wm.average_complexity for wm in weekly_metrics) / len(weekly_metrics)
        avg_follow_up = sum(wm.follow_up_rate for wm in weekly_metrics) / len(weekly_metrics)
        
        # Higher complexity and appropriate follow-up = higher satisfaction
        satisfaction = (avg_complexity / 5.0) * 0.6 + (avg_follow_up * 0.4)
        return min(10.0, satisfaction * 10)
