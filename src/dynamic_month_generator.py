#!/usr/bin/env python3
"""
Dynamic Month Generator - Generates months and wearable data on-demand only when user clicks
"""

import os
import yaml
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from src.llm_client import LLMClient
from src.internal_metrics import InternalMetricsService
import calendar

class DynamicMonthGenerator:
    def __init__(self):
        self.llm_client = LLMClient(model="llama3-70b-8192")
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.internal_metrics = InternalMetricsService()
        
    def month_exists(self, month: int) -> bool:
        """Check if month data already exists (including internal metrics + comprehensive test panel for diagnostic months)"""
        month_file = f"{self.base_dir}/data/months/m{month:02d}_summary.yaml"
        csv_file = f"{self.base_dir}/data/wearables/2025-{month:02d}.csv"
        metrics_file = f"{self.base_dir}/data/internal_metrics/m{month:02d}_summary.json"
        
        basic_exists = (os.path.exists(month_file) and 
                       os.path.exists(csv_file) and 
                       os.path.exists(metrics_file))
        
        # For diagnostic months (1, 4, 7), also check if comprehensive test panel exists
        if month in [1, 4, 7] and basic_exists:
            try:
                with open(month_file, 'r') as f:
                    month_data = yaml.safe_load(f)
                    # Check if comprehensive test panel exists
                    diagnostic_tests = month_data.get('diagnostic_tests_this_month', {})
                    has_comprehensive_panel = (
                        'lipid_profile' in diagnostic_tests or
                        'thyroid_function' in diagnostic_tests or
                        'micronutrients' in diagnostic_tests or
                        f'specialized_tests_month_{month}' in diagnostic_tests
                    )
                    return has_comprehensive_panel
            except:
                return False
        
        return basic_exists
    
    def generate_month_on_demand(self, target_month: int) -> Dict[str, Any]:
        """Generate month data only when requested, using all previous months as context"""
        
        if target_month == 1:
            # Month 1 is always hardcoded
            return self._load_month_data(1)
        
        if self.month_exists(target_month):
            # Already exists, load it
            return self._load_month_data(target_month)
        
        print(f"🔄 Generating Month {target_month} on-demand...")
        
        # Ensure all previous months exist first
        for prev_month in range(1, target_month):
            if not self.month_exists(prev_month):
                self.generate_month_on_demand(prev_month)
        
        # Generate this month using all previous context
        month_data = self._generate_month_with_context(target_month)
        
        # Generate corresponding wearable data
        self._generate_wearable_data(target_month, month_data)
        
        # Generate internal metrics for this month
        self._generate_internal_metrics_for_month(target_month, month_data)
        
        print(f"✅ Month {target_month} generated successfully!")
        return month_data
    
    def _load_month_data(self, month: int) -> Dict[str, Any]:
        """Load existing month data"""
        month_file = f"{self.base_dir}/data/months/m{month:02d}_summary.yaml"
        with open(month_file, 'r') as f:
            return yaml.safe_load(f)
    
    def _generate_month_with_context(self, target_month: int) -> Dict[str, Any]:
        """Generate month using comprehensive context from all previous months"""
        
        # Load all previous months as context
        previous_months = []
        for prev_month in range(1, target_month):
            if self.month_exists(prev_month):
                prev_data = self._load_month_data(prev_month)
                previous_months.append(prev_data)
        
        # Load persona
        persona_file = f"{self.base_dir}/data/personas/ananya.yaml"
        with open(persona_file, 'r') as f:
            persona = yaml.safe_load(f)
        
        # Create comprehensive prompt for LLM
        prompt = self._create_month_generation_prompt(target_month, previous_months, persona)
        
        # Generate with LLM
        response = self.llm_client.client.chat.completions.create(
            model=self.llm_client.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=4000
        )
        
        # Parse response
        llm_response = response.choices[0].message.content.strip()
        
        # Clean markdown artifacts and LLM preamble text
        if '```yaml' in llm_response:
            llm_response = llm_response.split('```yaml')[1].split('```')[0].strip()
        elif '```' in llm_response:
            llm_response = llm_response.split('```')[1].split('```')[0].strip()
        
        # Remove common LLM preamble text
        preamble_patterns = [
            "Here is the generated YAML data for Month",
            "Here is the generated Month",
            "Here's the generated YAML",
            "Here is the YAML data",
            "Generated YAML for Month"
        ]
        
        lines = llm_response.split('\n')
        cleaned_lines = []
        skip_first = False
        
        for line in lines:
            # Skip lines that contain preamble text
            if any(pattern in line for pattern in preamble_patterns):
                skip_first = True
                continue
            # Skip the first line if it's just introductory text
            if not cleaned_lines and line.strip() and not line.strip().startswith('month:'):
                if skip_first or ':' not in line:
                    continue
            cleaned_lines.append(line)
        
        llm_response = '\n'.join(cleaned_lines).strip()
        
        try:
            month_data = yaml.safe_load(llm_response)
            
            # Add comprehensive test panel if it's a diagnostic month
            if target_month in [1, 4, 7]:
                print(f"🔬 Adding comprehensive test panel for Month {target_month}...")
                month_data = self._add_comprehensive_test_panel(month_data, target_month)
                print(f"✅ Test panel added: {len(month_data.get('diagnostic_tests_this_month', {}))} test categories")
            
            # Validate and save
            month_file = f"{self.base_dir}/data/months/m{target_month:02d}_summary.yaml"
            with open(month_file, 'w') as f:
                yaml.dump(month_data, f, default_flow_style=False, sort_keys=False)
            
            return month_data
            
        except Exception as e:
            print(f"❌ Error generating month {target_month}: {e}")
            print(f"LLM Response: {llm_response[:500]}...")
            return self._create_fallback_month(target_month)
    
    def _create_month_generation_prompt(self, target_month: int, previous_months: List[Dict], persona: Dict) -> str:
        """Create comprehensive prompt for month generation"""
        
        month_names = ["", "February", "March", "April", "May", "June", "July", "August", "September"]
        
        # Calculate progression patterns
        baseline_adherence = 48
        adherence_targets = {2: 52, 3: 49, 4: 58, 5: 54, 6: 51, 7: 62, 8: 57}
        
        # Build context from previous months
        context_summary = ""
        if previous_months:
            last_month = previous_months[-1]
            context_summary = f"""
PREVIOUS MONTH OUTCOMES:
- Adherence: {last_month.get('adherence_pct', 50)}%
- Key challenges: {', '.join(last_month.get('plan_modifications_needed', [])[:2])}
- RLHF scores: {last_month.get('rlhf_scores', {})}
- Exercise progression: {last_month.get('exercise_updates_week3_4', {}).get('zone2_cardio', 'Unknown')}
- Travel destinations: {last_month.get('travel_schedule_month' + str(target_month-1), {}).get('week2', 'None')}
"""
        
        prompt = f"""You are generating Month {target_month} ({month_names[target_month]} 2025) health journey data for Ananya Mehta in Singapore.

CRITICAL CONSTRAINTS TO FOLLOW:
✅ Adherence must be ~{adherence_targets.get(target_month, 55)}% (realistic struggle patterns)
✅ Include 3-4 specific plan modifications due to 50% adherence constraint
✅ Business travel: 1 week to specific Asian destination (KL, Jakarta, Bangkok, Hong Kong)
✅ Exercise updates every 2 weeks with realistic progression
✅ Include 4-5 member research topics per week (curiosity-driven)
✅ Comprehensive diagnostic test panel every 3 months (months 1,4,7) - none in month {target_month}
✅ Singapore context: hawker centers, MRT, heat, humidity, work culture
✅ Prediabetes management focus throughout
✅ RLHF scores that improve gradually (start 7.5, reach 9.0+ by month 8)
✅ Include realistic setbacks, travel disruptions, work stress

{context_summary}

PERSONA CONTEXT:
- Name: {persona.get('name')}
- Age: {persona.get('age')}
- Job: {persona.get('job')} 
- Location: {persona.get('location')}
- Condition: {persona.get('chronic_condition')}

PROGRESSION EXPECTATIONS FOR MONTH {target_month}:
- If month 2-3: Early struggles, heat adaptation, travel challenges
- If month 4: Diagnostic milestone, renewed motivation 
- If month 5-6: Mid-journey plateau, work pressures
- If month 7: Major breakthrough month, diagnostic success
- If month 8: Sustainable maintenance patterns

COMPREHENSIVE TEST PANEL REQUIREMENTS (Months 1,4,7 only):
- Month 1 Baseline: HbA1c, fasting glucose, OGTT+insulin, full lipid panel (LDL/HDL/TG/ApoB), thyroid (TSH/T3/T4), micronutrients (VitD/B12/Mg), CRP/ESR, DEXA scan, ECG, VO2 max, genetic testing (ApoE4)
- Month 4 Cardiovascular: All baseline tests + coronary calcium score, CIMT scan, advanced lipids, cancer screening (mammogram, cervical smear, FIT test), stress testing
- Month 7 Advanced: All baseline tests + full body MRI, brain MRI, gut microbiome, complete hormone panel, TruAge biological age, VISIA skin analysis, cognitive testing, spirometry

Generate ONLY pure YAML (no markdown blocks) in this EXACT format:

month: {target_month}
period: {month_names[target_month]} 2025 - [Descriptive subtitle]
location: Singapore
persona:
  name: Ananya Mehta
  age: 39
  residence: Singapore
  job: Senior Product Manager
  chronic_condition: Prediabetes (HbA1c [realistic value])
  travel_pattern: 1 week out of every 4 for business
test_results_this_month:
  HRV_median: [realistic progression value]
  sleep_latency: [realistic improvement value]
  weight_kg: [gradual change]
  body_fat_pct: [gradual improvement]
diagnostic_tests_this_month: [Include comprehensive test panel if month {target_month} is 1,4,7 - see requirements]
weekly_time_commitment:
  exercise: 2.5 hours
  meal_prep: 1.5 hours  
  health_education: 1 hour
  total_committed: 5 hours/week
exercise_plan_week1_2:
  zone2_cardio: [specific progression with duration/frequency]
  strength: [realistic progression]
  mobility: [adapted for Singapore climate]
intervention_adjustments:
  exercise:
  - [Specific exercise modifications based on previous month results]
  - [Travel adaptations needed]
  nutrition:
  - [Dietary adjustments based on adherence patterns]
  - [Singapore-specific food guidance]
  supplements:
  - [Continue/modify current regimen]
  lifestyle:
  - [Sleep/stress management adjustments]
  - [Work-life balance improvements]
travel_schedule_month{target_month}:
  week1: [Singapore/travel details]
  week2: [Business trip destination with specific city]
  week3: [Singapore]
  week4: [Singapore]
member_research_topics_this_month:
  week1: [4-5 specific health questions]
  week2: [4-5 travel/business related questions] 
  week3: [4-5 progression/results questions]
  week4: [4-5 optimization questions]
adherence_pct: {adherence_targets.get(target_month, 55)}
adherence_breakdown:
  exercise: [percentage with specific context]
  nutrition: [percentage with specific challenges]
  supplements: [percentage - usually most consistent]
  lifestyle: [percentage with travel/work impacts]
plan_modifications_this_month:
- [Specific modification due to adherence challenges]
- [Another realistic modification based on test results]
- [Third modification based on member feedback]
modification_reason: "50% adherence constraint - plan adjustments needed based on member feedback and logistics"
key_events:
- [Major health/fitness events this month]
- [Travel disruptions and impacts]
- [Work/stress milestones]
- [Plan adjustment decisions]
rlhf_scores:
  chat_quality: [7.5-9.5 range, gradual improvement]
  member_engagement: [7.5-9.5 range]
  adherence_realism: [7.5-9.5 range]
decision_rationale:
- [Why specific interventions chosen based on results]
- [How travel/work constraints influenced plans]
- [Member preference adaptations]
- [Test result interpretation and response]
tests_prescribed_for_month{target_month + 1}: []
exercise_updates_week3_4:
  zone2_cardio: [progression from week1-2 with specific targets]
  strength: [realistic advancement with specific exercises]
  mobility: [enhanced routine based on month results]

Remember: 
- NO comprehensive diagnostic panels except months 1,4,7 (implement full test panel per requirements)
- Include realistic test_results_this_month showing gradual progression
- intervention_adjustments must be specific and actionable
- Focus on realistic struggles and adaptive planning based on data"""

        return prompt
    
    def _add_comprehensive_test_panel(self, month_data: dict, target_month: int) -> dict:
        """Add comprehensive diagnostic test panel for months 1, 4, 7"""
        
        base_tests = {
            "HbA1c": round(6.1 - (target_month - 1) * 0.15, 1),  # Progressive improvement
            "fasting_glucose": round(112 - (target_month - 1) * 3, 0),
            "OGTT_2hr": round(155 - (target_month - 1) * 8, 0),
            "insulin_fasting": round(18 - (target_month - 1) * 2, 1),
            "lipid_profile": {
                "total_cholesterol": round(220 - (target_month - 1) * 8, 0),
                "LDL": round(145 - (target_month - 1) * 10, 0),
                "HDL": round(52 + (target_month - 1) * 2, 0),
                "triglycerides": round(135 - (target_month - 1) * 8, 0),
                "ApoB": round(95 - (target_month - 1) * 5, 0),
                "Lp_a": 22  # Genetic marker, doesn't change
            },
            "inflammatory_markers": {
                "CRP": round(3.2 - (target_month - 1) * 0.4, 1),
                "ESR": round(15 - (target_month - 1) * 1, 0)
            },
            "thyroid_function": {
                "TSH": round(2.8 - (target_month - 1) * 0.2, 1),
                "T3": round(95 + (target_month - 1) * 3, 0),
                "T4": round(7.2 + (target_month - 1) * 0.3, 1)
            },
            "micronutrients": {
                "vitamin_D": round(28 + (target_month - 1) * 8, 0),
                "B12": round(380 + (target_month - 1) * 40, 0),
                "magnesium": round(1.8 + (target_month - 1) * 0.1, 1),
                "iron": round(85 + (target_month - 1) * 5, 0)
            },
            "liver_function": {
                "ALT": round(32 - (target_month - 1) * 2, 0),
                "AST": round(28 - (target_month - 1) * 1, 0)
            },
            "kidney_function": {
                "creatinine": 0.9,
                "eGFR": ">90"
            }
        }
        
        # Month-specific additional tests
        if target_month == 1:
            specialized_tests = {
                "onboarding_baseline_assessments": {
                    "DEXA_scan": "Baseline bone density T-score: -0.2, body fat: 29.5%",
                    "ECG": "Normal sinus rhythm, no abnormalities",
                    "VO2_max": "32 ml/kg/min (good for age group)",
                    "genetic_testing": "ApoE4: negative, pharmacogenomics panel completed",
                    "grip_strength": "28 kg (average for age/gender)",
                    "technology_setup": "Wearables configured, app access established",
                    "care_team_introduction": "Healthcare team introductions completed",
                    "singapore_adaptation_plan": "Climate and lifestyle customization"
                }
            }
        elif target_month == 4:
            specialized_tests = {
                "cardiovascular_assessment": {
                    "coronary_calcium_score": "15 (low risk, 25th percentile for age)",
                    "CIMT_scan": "0.6mm (normal, <75th percentile)",
                    "stress_test": "Negative for ischemia, good exercise tolerance"
                },
                "cancer_screening": {
                    "mammogram": "BI-RADS 1 (normal)",
                    "cervical_screening": "Normal cytology, HPV negative",
                    "FIT_test": "Negative for occult blood"
                }
            }
        elif target_month == 7:
            specialized_tests = {
                "advanced_screening": {
                    "full_body_MRI": "No significant abnormalities detected",
                    "brain_MRI": "Normal, no signs of small vessel disease",
                    "gut_microbiome": "Improved diversity, beneficial bacteria increased",
                    "TruAge": f"Biological age: {38 - (target_month - 1)} (chronological: 39)",
                    "VISIA_skin": "Significant improvement in UV damage, hydration"
                },
                "cognitive_assessment": {
                    "memory_testing": "Above average for age group",
                    "executive_function": "Excellent, no concerns",
                    "processing_speed": "Normal range"
                }
            }
        
        # Add to month data
        month_data["diagnostic_tests_this_month"] = {
            **base_tests,
            f"specialized_tests_month_{target_month}": specialized_tests
        }
        
        # Add test commentary
        month_data["diagnostic_commentary"] = self._get_diagnostic_commentary(target_month)
        
        return month_data
    
    def _get_diagnostic_commentary(self, month: int) -> str:
        """Generate commentary about diagnostic results"""
        if month == 1:
            return "ONBOARDING MONTH: Comprehensive baseline panel establishes prediabetic profile with metabolic syndrome markers. This foundational assessment creates the roadmap for personalized care. Key focus areas: glucose management, lipid optimization, and lifestyle intervention foundation adapted for Singapore environment and business travel demands."
        elif month == 4:
            return "Mid-program cardiovascular assessment shows positive trends. Glucose metabolism improving, lipid profile responding to interventions. Cancer screening current and normal."
        elif month == 7:
            return "Advanced screening demonstrates significant improvements across all biomarkers. Biological age younger than chronological, excellent response to comprehensive lifestyle program."
        return ""
    
    def _generate_wearable_data(self, target_month: int, month_data: Dict[str, Any]):
        """Generate wearable CSV data for the month"""
        
        # Calculate month parameters
        year = 2025
        days_in_month = calendar.monthrange(year, target_month)[1]
        start_date = datetime(year, target_month, 1)
        
        # Load previous month data for progression
        baseline_hrv = 46
        baseline_rhr = 72
        baseline_sleep = 35
        
        if target_month > 1 and self.month_exists(target_month - 1):
            prev_csv = f"{self.base_dir}/data/wearables/2025-{target_month-1:02d}.csv"
            if os.path.exists(prev_csv):
                prev_df = pd.read_csv(prev_csv)
                baseline_hrv = prev_df['hrv_ms'].iloc[-5:].mean()  # Last 5 days average
                baseline_rhr = prev_df['rhr_bpm'].iloc[-5:].mean()
                baseline_sleep = prev_df['sleep_latency_min'].iloc[-5:].mean()
        
        # Generate progressive improvements
        hrv_improvement = (target_month - 1) * 1.2  # 1.2ms improvement per month
        rhr_improvement = (target_month - 1) * 0.8   # 0.8bpm improvement per month  
        sleep_improvement = (target_month - 1) * 1.5  # 1.5min improvement per month
        
        target_hrv = baseline_hrv + hrv_improvement
        target_rhr = baseline_rhr - rhr_improvement
        target_sleep = max(15, baseline_sleep - sleep_improvement)  # Don't go below 15min
        
        # Create daily data
        dates = []
        hrv_data = []
        rhr_data = []
        sleep_data = []
        steps_data = []
        stress_data = []
        workout_data = []
        travel_data = []
        
        # Determine travel week from month data
        travel_schedule = month_data.get(f'travel_schedule_month{target_month}', {})
        travel_week = 2  # Default to week 2
        for week, location in travel_schedule.items():
            if 'trip' in location.lower() or any(city in location for city in ['KL', 'Jakarta', 'Bangkok', 'Hong Kong']):
                travel_week = int(week[-1]) if week[-1].isdigit() else 2
        
        # Generate adherence pattern
        target_adherence = month_data.get('adherence_pct', 55) / 100.0
        workout_base_prob = target_adherence * 1.1  # Slightly higher than overall adherence
        
        np.random.seed(target_month * 42)  # Consistent randomness
        
        for day in range(days_in_month):
            current_date = start_date + timedelta(days=day)
            week_num = (day // 7) + 1
            
            # Travel week impacts
            is_travel_week = (week_num == travel_week)
            travel_multiplier = 0.6 if is_travel_week else 1.0
            
            # Weekend boost
            is_weekend = current_date.weekday() >= 5
            weekend_multiplier = 1.3 if is_weekend else 1.0
            
            # Generate workout (binary)
            workout_prob = workout_base_prob * travel_multiplier * weekend_multiplier
            workout = 1 if np.random.random() < workout_prob else 0
            
            # HRV (influenced by workout, travel, stress)
            hrv_base = target_hrv
            if workout == 0:
                hrv_base *= 0.95  # Lower HRV on non-workout days
            if is_travel_week:
                hrv_base *= 0.92  # Travel stress impact
            hrv = max(35, hrv_base + np.random.normal(0, 2))
            
            # RHR (inverse relationship with fitness)
            rhr_base = target_rhr
            if workout == 0:
                rhr_base *= 1.02  # Higher RHR on non-workout days
            if is_travel_week:
                rhr_base *= 1.05  # Travel stress
            rhr = max(55, rhr_base + np.random.normal(0, 1.5))
            
            # Sleep latency (affected by travel, stress)
            sleep_base = target_sleep
            if is_travel_week:
                sleep_base *= 1.5  # Travel disrupts sleep
            if workout == 1:
                sleep_base *= 0.9  # Exercise helps sleep
            sleep_latency = max(10, sleep_base + np.random.normal(0, 3))
            
            # Steps (higher on workout days, affected by travel)
            if workout == 1:
                steps_base = np.random.normal(12000, 2000)
            else:
                steps_base = np.random.normal(8000, 1500)
            if is_travel_week:
                steps_base *= 1.2  # More walking when traveling
            steps = max(3000, int(steps_base))
            
            # Stress score (higher during travel, lower on workout days)
            stress_base = 5.0
            if is_travel_week:
                stress_base += 2.0
            if workout == 1:
                stress_base -= 1.0
            stress = max(1, min(10, stress_base + np.random.normal(0, 1)))
            
            # Append data
            dates.append(current_date.strftime('%Y-%m-%d'))
            hrv_data.append(round(hrv, 1))
            rhr_data.append(round(rhr))
            sleep_data.append(round(sleep_latency))
            steps_data.append(steps)
            stress_data.append(round(stress, 1))
            workout_data.append(workout)
            travel_data.append(1 if is_travel_week else 0)
        
        # Create DataFrame
        df = pd.DataFrame({
            'date': dates,
            'hrv_ms': hrv_data,
            'rhr_bpm': rhr_data,
            'sleep_latency_min': sleep_data,
            'steps': steps_data,
            'stress_score': stress_data,
            'workout': workout_data,
            'travel_week': travel_data
        })
        
        # Save CSV
        csv_file = f"{self.base_dir}/data/wearables/2025-{target_month:02d}.csv"
        df.to_csv(csv_file, index=False)
        
        print(f"📊 Generated wearable data: HRV {df['hrv_ms'].mean():.1f}ms, RHR {df['rhr_bpm'].mean():.0f}bpm, Workouts {df['workout'].mean()*100:.0f}%")
    
    def _create_fallback_month(self, target_month: int) -> Dict[str, Any]:
        """Create fallback month data if LLM generation fails"""
        return {
            'month': target_month,
            'period': f'Month {target_month} - Generated Fallback',
            'location': 'Singapore',
            'adherence_pct': 50,
            'rlhf_scores': {'chat_quality': 7.5, 'member_engagement': 7.5, 'adherence_realism': 7.5}
        }

    def get_all_available_months(self) -> List[int]:
        """Get list of all months that exist (either hardcoded or generated)"""
        available = []
        for month in range(1, 9):
            if self.month_exists(month):
                available.append(month)
        return available

    def cleanup_future_months(self, from_month: int):
        """Clean up months from a certain point (for regeneration)"""
        for month in range(from_month, 9):
            month_file = f"{self.base_dir}/data/months/m{month:02d}_summary.yaml"
            csv_file = f"{self.base_dir}/data/wearables/2025-{month:02d}.csv"
            
            if os.path.exists(month_file):
                os.remove(month_file)
            if os.path.exists(csv_file):
                os.remove(csv_file)
        
        print(f"🧹 Cleaned up months {from_month}-8 for fresh generation")
    
    def _generate_internal_metrics_for_month(self, target_month: int, month_data: Dict[str, Any]):
        """Generate realistic internal metrics data for the month"""
        
        print(f"📊 Generating internal metrics for Month {target_month}...")
        
        # Generate realistic provider interactions based on month data
        interactions = self._generate_monthly_provider_interactions(target_month, month_data)
        
        # Save all interactions
        for interaction in interactions:
            self.internal_metrics.save_interaction(interaction)
        
        # Calculate and save monthly summary
        period = month_data.get('period', f'Month {target_month}')
        monthly_metrics = self.internal_metrics.calculate_monthly_summary(target_month, period)
        self.internal_metrics.save_monthly_metrics(monthly_metrics)
        
        total_hours = sum(wm.total_hours for wm in monthly_metrics.provider_metrics)
        total_cost = sum(monthly_metrics.cost_breakdown.values())
        
        print(f"📈 Generated {len(interactions)} provider interactions ({total_hours:.1f}h, ${total_cost:.0f})")
    
    def _generate_monthly_provider_interactions(self, target_month: int, month_data: Dict[str, Any]) -> List:
        """Generate realistic provider interactions for the month"""
        from src.models import ProviderInteraction
        
        interactions = []
        
        # Base interaction patterns per provider based on month progression
        base_interactions = {
            1: {"Dr. Warren": 12, "Advik": 16, "Carla": 14, "Rachel": 10, "Ruby": 18, "Neel": 6},
            2: {"Dr. Warren": 14, "Advik": 18, "Carla": 16, "Rachel": 12, "Ruby": 20, "Neel": 8}, 
            3: {"Dr. Warren": 16, "Advik": 20, "Carla": 18, "Rachel": 14, "Ruby": 22, "Neel": 7},
            4: {"Dr. Warren": 18, "Advik": 22, "Carla": 20, "Rachel": 16, "Ruby": 24, "Neel": 9},
            5: {"Dr. Warren": 15, "Advik": 19, "Carla": 17, "Rachel": 13, "Ruby": 21, "Neel": 8},
            6: {"Dr. Warren": 17, "Advik": 21, "Carla": 19, "Rachel": 15, "Ruby": 23, "Neel": 10},
            7: {"Dr. Warren": 20, "Advik": 24, "Carla": 22, "Rachel": 18, "Ruby": 26, "Neel": 12},
            8: {"Dr. Warren": 18, "Advik": 22, "Carla": 20, "Rachel": 16, "Ruby": 24, "Neel": 10}
        }
        
        provider_roles = {
            "Dr. Warren": "Medical",
            "Advik": "Performance", 
            "Carla": "Nutrition",
            "Rachel": "Physio",
            "Ruby": "Concierge",
            "Neel": "Lead Concierge"
        }
        
        month_interactions = base_interactions.get(target_month, base_interactions[1])
        adherence_pct = month_data.get('adherence_pct', 55)
        
        # Adjust interactions based on adherence (lower adherence = more provider support)
        adherence_multiplier = 1.2 if adherence_pct < 55 else 1.0
        
        # Generate interactions for each provider
        for provider_name, base_count in month_interactions.items():
            provider_role = provider_roles[provider_name]
            adjusted_count = int(base_count * adherence_multiplier)
            
            # Distribute across 4 weeks
            for week in range(1, 5):
                week_interactions = adjusted_count // 4
                if week <= (adjusted_count % 4):
                    week_interactions += 1
                
                # Generate individual interactions for this week
                for i in range(week_interactions):
                    # Different interaction types based on provider
                    if provider_name == "Dr. Warren":
                        interaction_types = ["chat_response", "consultation", "plan_review"]
                        durations = [8, 45, 30]
                    elif provider_name == "Ruby":
                        interaction_types = ["chat_response", "consultation", "plan_review"] 
                        durations = [3, 15, 10]
                    elif provider_name == "Neel":
                        interaction_types = ["consultation", "plan_review"]
                        durations = [30, 20]
                    else:
                        interaction_types = ["chat_response", "consultation", "plan_review"]
                        durations = [5, 30, 20]
                    
                    # Select interaction type
                    probabilities = self._get_interaction_probabilities(provider_name, len(interaction_types))
                    interaction_type = np.random.choice(interaction_types, p=probabilities)
                    duration = durations[interaction_types.index(interaction_type)]
                    
                    # Add some variation
                    duration *= np.random.uniform(0.8, 1.4)
                    
                    # Calculate complexity based on month and provider
                    complexity = self._calculate_complexity(target_month, provider_name, interaction_type)
                    
                    # Generate timestamp within the week
                    week_start = datetime(2025, target_month + 1, 1) + timedelta(weeks=week-1)
                    day_offset = np.random.randint(0, 7)
                    hour = np.random.randint(8, 18)  # Business hours
                    minute = np.random.randint(0, 60)
                    
                    timestamp = week_start + timedelta(days=day_offset, hours=hour, minutes=minute)
                    
                    interaction = ProviderInteraction(
                        provider_name=provider_name,
                        provider_role=provider_role,
                        interaction_type=interaction_type,
                        duration_minutes=duration,
                        timestamp=timestamp,
                        member_id="ananya_mehta",
                        month=target_month,
                        week=week,
                        complexity_score=complexity,
                        follow_up_required=np.random.random() < 0.3  # 30% need follow-up
                    )
                    
                    interactions.append(interaction)
        
        return interactions
    
    def _get_interaction_probabilities(self, provider_name: str, num_types: int) -> List[float]:
        """Get interaction type probabilities for each provider"""
        if provider_name == "Dr. Warren":
            probs = [0.6, 0.25, 0.15]  # Mostly chat, some consultations
        elif provider_name == "Ruby":
            probs = [0.8, 0.15, 0.05]  # Mostly chat, few consultations
        elif provider_name == "Neel":
            probs = [0.7, 0.3]         # No chat, mostly consultations (2 types only)
        else:
            probs = [0.7, 0.2, 0.1]    # Mostly chat, some consultations
        
        # Ensure the probabilities match the number of interaction types
        if len(probs) != num_types:
            if num_types == 2:
                # For 2 types, adjust to consultation/plan_review only
                return [0.7, 0.3]
            else:
                # For 3 types, use default distribution
                return [0.7, 0.2, 0.1]
        
        return probs
    
    def _calculate_complexity(self, month: int, provider_name: str, interaction_type: str) -> int:
        """Calculate complexity score based on month, provider, and type"""
        base_complexity = {
            "chat_response": 2,
            "consultation": 4, 
            "plan_review": 3,
            "emergency": 5
        }.get(interaction_type, 2)
        
        # Complexity increases with month progression
        month_bonus = min(1, (month - 1) // 2)
        
        # Medical interactions are generally more complex
        provider_bonus = 1 if provider_name == "Dr. Warren" else 0
        
        return min(5, base_complexity + month_bonus + provider_bonus)
