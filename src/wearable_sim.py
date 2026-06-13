import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
import random

class WearableSimulator:
    """Simulate realistic wearable data patterns"""
    
    def __init__(self):
        # Baseline ranges for Ananya
        self.baseline_hrv = 46  # ms
        self.baseline_rhr = 71  # bpm
        self.baseline_steps = 6500
        self.baseline_sleep_latency = 25  # minutes
        
        # Variation ranges
        self.hrv_range = (40, 52)
        self.rhr_range = (68, 76)
        self.steps_range = (3500, 9500)
        self.sleep_latency_range = (15, 45)
        
    def generate_month_data(self, 
                          month: int, 
                          year: int = 2025,
                          travel_days: List[int] = None,
                          stress_days: List[int] = None,
                          adherence_pct: float = 55.0) -> pd.DataFrame:
        """Generate wearable data for a full month"""
        
        # Get number of days in month
        if month == 2:
            days_in_month = 28  # Simplified for 2025
        elif month in [4, 6, 9, 11]:
            days_in_month = 30
        else:
            days_in_month = 31
            
        travel_days = travel_days or []
        stress_days = stress_days or []
        
        data = []
        
        for day in range(1, days_in_month + 1):
            date_str = f"{year}-{month:02d}-{day:02d}"
            
            # Base values with daily variation
            hrv = self._generate_hrv(day, travel_days, stress_days, adherence_pct)
            rhr = self._generate_rhr(day, travel_days, stress_days)
            steps = self._generate_steps(day, travel_days, adherence_pct)
            sleep_latency = self._generate_sleep_latency(day, travel_days, stress_days, adherence_pct)
            
            # Travel flag
            travel = 1 if day in travel_days else 0
            
            # Strain calculation (0-20 scale, Whoop-like)
            strain = self._calculate_strain(steps, hrv, travel)
            
            data.append({
                'date': date_str,
                'hrv': round(hrv, 1),
                'rhr': rhr,
                'steps': steps,
                'sleep_latency': round(sleep_latency, 1),
                'travel': travel,
                'strain': round(strain, 1)
            })
            
        return pd.DataFrame(data)
    
    def _generate_hrv(self, day: int, travel_days: List[int], stress_days: List[int], adherence_pct: float) -> float:
        """Generate HRV with realistic patterns"""
        base_hrv = self.baseline_hrv
        
        # Trend improvement with adherence
        trend_factor = (adherence_pct - 50) / 100 * 0.1  # Slow improvement
        base_hrv += trend_factor * day
        
        # Travel impact: -4 to -8 ms
        if day in travel_days:
            base_hrv -= random.uniform(4, 8)
        
        # Stress impact: -2 to -5 ms
        if day in stress_days:
            base_hrv -= random.uniform(2, 5)
        
        # Daily variation: ±3 ms
        daily_variation = random.uniform(-3, 3)
        
        # Weekly pattern (slight recovery on weekends)
        day_of_week = day % 7
        if day_of_week in [0, 6]:  # Weekend
            base_hrv += random.uniform(0, 2)
        
        final_hrv = base_hrv + daily_variation
        return max(self.hrv_range[0], min(self.hrv_range[1], final_hrv))
    
    def _generate_rhr(self, day: int, travel_days: List[int], stress_days: List[int]) -> int:
        """Generate resting heart rate"""
        base_rhr = self.baseline_rhr
        
        # Travel impact: +1 to +3 bpm
        if day in travel_days:
            base_rhr += random.randint(1, 3)
        
        # Stress impact: +1 to +2 bpm
        if day in stress_days:
            base_rhr += random.randint(1, 2)
        
        # Daily variation: ±2 bpm
        daily_variation = random.randint(-2, 2)
        
        final_rhr = base_rhr + daily_variation
        return max(self.rhr_range[0], min(self.rhr_range[1], final_rhr))
    
    def _generate_steps(self, day: int, travel_days: List[int], adherence_pct: float) -> int:
        """Generate step count based on adherence and travel"""
        base_steps = self.baseline_steps
        
        # Adherence impact on activity
        adherence_factor = adherence_pct / 100
        if adherence_factor > 0.6:
            base_steps += random.randint(1000, 2500)
        elif adherence_factor < 0.4:
            base_steps -= random.randint(500, 1500)
        
        # Travel days can be variable (airport walking vs. long flights)
        if day in travel_days:
            travel_type = random.choice(['airport_day', 'flight_day'])
            if travel_type == 'airport_day':
                base_steps += random.randint(2000, 4000)
            else:  # flight_day
                base_steps -= random.randint(1000, 3000)
        
        # Weekend patterns
        day_of_week = day % 7
        if day_of_week in [0, 6]:  # Weekend
            base_steps += random.randint(-1000, 1500)  # More variable
        
        # Daily variation
        daily_variation = random.randint(-1000, 1000)
        
        final_steps = base_steps + daily_variation
        return max(self.steps_range[0], min(self.steps_range[1], final_steps))
    
    def _generate_sleep_latency(self, day: int, travel_days: List[int], stress_days: List[int], adherence_pct: float) -> float:
        """Generate sleep latency with improvement trends"""
        base_latency = self.baseline_sleep_latency
        
        # Improvement with adherence (magnesium, sleep hygiene)
        improvement_factor = (adherence_pct - 50) / 100 * 0.3
        base_latency -= improvement_factor * day
        
        # Travel impact: +6 to +12 minutes
        if day in travel_days:
            base_latency += random.uniform(6, 12)
        
        # Stress impact: +3 to +8 minutes
        if day in stress_days:
            base_latency += random.uniform(3, 8)
        
        # Daily variation: ±5 minutes
        daily_variation = random.uniform(-5, 5)
        
        final_latency = base_latency + daily_variation
        return max(self.sleep_latency_range[0], min(self.sleep_latency_range[1], final_latency))
    
    def _calculate_strain(self, steps: int, hrv: float, travel: int) -> float:
        """Calculate Whoop-like strain score (0-20)"""
        # Base strain from steps
        step_strain = min(15, steps / 1000)
        
        # HRV impact (lower HRV = higher strain)
        hrv_strain = max(0, (50 - hrv) / 10)
        
        # Travel adds strain
        travel_strain = 2 if travel else 0
        
        # Random variation
        variation = random.uniform(-1, 1)
        
        total_strain = step_strain + hrv_strain + travel_strain + variation
        return max(0, min(20, total_strain))
    
    def get_month_travel_days(self, month: int) -> List[int]:
        """Get realistic travel days for each month"""
        travel_patterns = {
            1: [20, 21, 22],  # Feb: 3-day Delhi trip
            2: [25, 26, 27, 28],  # Mar: 4-day Jakarta trip
            3: [],  # Apr: No major travel
            4: [15, 16],  # May: Weekend trip
            5: [8, 9, 10, 11, 12],  # Jun: 5-day family trip
            6: [],  # Jul: No major travel
            7: [5, 6, 7],  # Aug: Short business trip
            8: [18, 19]  # Sep: Final trip
        }
        return travel_patterns.get(month, [])
    
    def get_month_stress_days(self, month: int) -> List[int]:
        """Get high-stress days for each month"""
        stress_patterns = {
            1: [14, 15],  # Launch preparation
            2: [22, 23],  # Sprint deadline
            3: [10, 11, 12],  # Major release
            4: [18, 19, 20],  # Sprint crunch
            5: [25, 26],  # Product review
            6: [15, 16],  # Half-year planning
            7: [1, 2, 3, 4, 5],  # Major launch week
            8: [20, 21]  # Final quarter planning
        }
        return stress_patterns.get(month, [])
