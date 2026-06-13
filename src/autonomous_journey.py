"""
Autonomous Member Journey Generator
- LLM decides test schedules, interventions, and progressions
- Generates realistic health evolution over 8 months
- Tracks decision rationale for visualization
"""

import yaml
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from src.llm_client import LLMClient
from src.models import load_yaml_file

class AutonomousJourney:
    """Generates autonomous member health journey over 8 months"""
    
    def __init__(self, llm_client: Optional[LLMClient] = None):
        self.llm_client = llm_client or LLMClient(model="llama3-70b-8192")
        self.journey_state = {}
        self.decision_log = []  # Track why decisions were made
        
    def initialize_member(self, persona_path: str) -> Dict[str, Any]:
        """Load member persona and create initial state"""
        persona = load_yaml_file(persona_path)
        
        # Initial state based on persona
        self.journey_state = {
            "member": persona,
            "month": 0,
            "current_conditions": persona.get("conditions", {}).get("primary", ""),
            "baseline_metrics": self._generate_baseline_metrics(persona),
            "current_plan": {},
            "upcoming_tests": [],
            "intervention_history": [],
            "decision_rationale": []
        }
        
        return self.journey_state
    
    def _generate_baseline_metrics(self, persona: Dict[str, Any]) -> Dict[str, Any]:
        """Generate realistic baseline metrics based on persona"""
        
        baseline_prompt = f"""
        Generate realistic baseline health metrics for this member:
        
        Profile: {yaml.dump(persona, default_flow_style=False)}
        
        Consider their conditions, age, lifestyle, and goals.
        
        Return JSON with:
        {{
            "HbA1c": float,  // Based on prediabetes condition
            "LDL": float,
            "HDL": float, 
            "triglycerides": float,
            "HRV_median": int,  // Heart rate variability
            "RHR": int,  // Resting heart rate
            "sleep_latency": int,  // Minutes to fall asleep
            "sleep_duration": float,  // Hours per night
            "stress_score": int,  // 1-10 scale
            "weight": float,
            "body_fat_pct": float
        }}
        
        Make values realistic for a {persona.get('age', 39)}-year-old with {persona.get('conditions', {}).get('primary', 'no major conditions')}.
        """
        
        response = self.llm_client.generate_chat(
            baseline_prompt, {}, temperature=0.3
        )
        
        try:
            return json.loads(response)
        except:
            # Fallback if JSON parsing fails
            return {
                "HbA1c": 6.1, "LDL": 145, "HDL": 55, "triglycerides": 120,
                "HRV_median": 45, "RHR": 72, "sleep_latency": 35, 
                "sleep_duration": 6.5, "stress_score": 6, "weight": 68.0, "body_fat_pct": 28.0
            }
    
    def generate_month_progression(self, month: int) -> Dict[str, Any]:
        """Generate autonomous progression for a specific month"""
        
        progression_prompt = f"""
        You are Elyx's AI Health Orchestrator. Generate the health journey progression for Month {month}.
        
        MEMBER PROFILE:
        {yaml.dump(self.journey_state["member"], default_flow_style=False)}
        
        CURRENT STATE (End of Month {month-1 if month > 1 else 0}):
        {yaml.dump(self.journey_state.get("baseline_metrics" if month == 1 else "current_metrics", {}), default_flow_style=False)}
        
        PREVIOUS INTERVENTIONS:
        {yaml.dump(self.journey_state.get("intervention_history", []), default_flow_style=False)}
        
        CONSTRAINTS:
        - Diagnostic tests every 3 months (Month 1, 4, 7)
        - Exercise plan updates every 2 weeks
        - Member travels 1 week out of 4
        - 50% adherence rate (realistic setbacks)
        - Member has {self.journey_state.get('current_conditions', 'prediabetes')}
        
        Generate Month {month} plan with:
        
        1. TESTS SCHEDULED (if Month 1, 4, or 7):
           - Which biomarkers to test and why
           - Expected results based on previous interventions
        
        2. INTERVENTIONS FOR THIS MONTH:
           - Exercise plan (specific to their progress)
           - Nutrition adjustments
           - Supplements/medications
           - Lifestyle modifications
        
        3. PREDICTED METRICS (based on adherence):
           - How metrics should change this month
           - Account for 50% adherence + travel disruptions
        
        4. DECISION RATIONALE:
           - Why each intervention was chosen
           - What data/trends drove decisions
        
        Return JSON:
        {{
            "month": {month},
            "period": "Month {month} (Date range)",
            "tests_scheduled": [list of tests if applicable],
            "interventions": {{
                "exercise": [list],
                "nutrition": [list], 
                "supplements": [list],
                "lifestyle": [list]
            }},
            "predicted_metrics": {{
                "HbA1c": float or null,
                "HRV_median": int,
                "sleep_latency": int,
                // other relevant metrics
            }},
            "events": [list of major events this month],
            "adherence_pct": int,
            "decision_rationale": [
                "Why X was prescribed: based on Y data showing Z trend"
            ]
        }}
        """
        
        response = self.llm_client.generate_chat(
            progression_prompt, {}, temperature=0.4
        )
        
        try:
            month_data = json.loads(response)
            
            # Log decisions for traceability
            for rationale in month_data.get("decision_rationale", []):
                self.decision_log.append({
                    "month": month,
                    "decision": rationale,
                    "timestamp": datetime.now().isoformat()
                })
            
            # Update journey state
            self.journey_state["month"] = month
            self.journey_state["current_metrics"] = month_data.get("predicted_metrics", {})
            self.journey_state["current_plan"] = month_data.get("interventions", {})
            self.journey_state["intervention_history"].append(month_data)
            
            return month_data
            
        except Exception as e:
            print(f"Error parsing month {month} progression: {e}")
            return self._fallback_month_data(month)
    
    def _fallback_month_data(self, month: int) -> Dict[str, Any]:
        """Fallback month data if LLM fails"""
        return {
            "month": month,
            "period": f"Month {month}",
            "tests_scheduled": [] if month not in [1, 4, 7] else ["HbA1c", "Lipid Panel"],
            "interventions": {
                "exercise": ["Zone 2 cardio 30min 3x/week"],
                "nutrition": ["Protein 1.2g/kg bodyweight"],
                "supplements": ["Vitamin D3 2000 IU"],
                "lifestyle": ["Sleep hygiene routine"]
            },
            "predicted_metrics": {"HRV_median": 45 + month, "sleep_latency": max(15, 35 - month*2)},
            "events": [f"Month {month} progression"],
            "adherence_pct": 50 + (month * 2),  # Gradual improvement
            "decision_rationale": [f"Month {month} interventions based on baseline assessment"]
        }
    
    def save_month_summary(self, month_data: Dict[str, Any], output_dir: str = "data/months"):
        """Save generated month data as YAML"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        filename = f"m{month_data['month']:02d}_summary.yaml"
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w') as f:
            yaml.dump(month_data, f, default_flow_style=False, sort_keys=False)
        
        print(f"✅ Generated {filepath}")
    
    def generate_full_journey(self, persona_path: str, months: int = 8) -> List[Dict[str, Any]]:
        """Generate complete 8-month autonomous journey"""
        
        print("🚀 Initializing autonomous member journey...")
        self.initialize_member(persona_path)
        
        journey = []
        for month in range(1, months + 1):
            print(f"🧠 Generating Month {month} progression...")
            month_data = self.generate_month_progression(month)
            self.save_month_summary(month_data)
            journey.append(month_data)
            
        # Save decision log for traceability
        with open("data/decision_log.json", 'w') as f:
            json.dump(self.decision_log, f, indent=2)
        
        print(f"✅ Generated complete {months}-month journey!")
        print(f"📊 Decision log saved to data/decision_log.json")
        
        return journey
    
    def get_decision_rationale(self, month: int, intervention: str) -> List[str]:
        """Get decision rationale for visualization/chat agent"""
        rationales = []
        for log in self.decision_log:
            if log["month"] == month and intervention.lower() in log["decision"].lower():
                rationales.append(log["decision"])
        return rationales

if __name__ == "__main__":
    # Example usage
    journey = AutonomousJourney()
    journey.generate_full_journey("data/personas/ananya.yaml", months=8)
