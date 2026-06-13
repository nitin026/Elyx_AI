#!/usr/bin/env python3
"""
Chat Analyzer - Provides LLM-powered analysis of why specific chats were generated
"""

import os
import yaml
import json
import re
from typing import Dict, Any, List, Optional
from src.llm_client import LLMClient
from datetime import datetime

class ChatAnalyzer:
    def __init__(self):
        self.llm_client = LLMClient(model="llama3-70b-8192")
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
    def analyze_chat_decision(self, chat_content: str, month: int, week: int, chat_id: Optional[str] = None) -> Dict[str, Any]:
        """Analyze why a specific chat was generated this way"""
        
        # Gather comprehensive context
        context = self._gather_analysis_context(month, week)
        
        # Create analysis prompt
        prompt = self._create_analysis_prompt(chat_content, month, week, context)
        
        # Get LLM analysis
        try:
            response = self.llm_client.client.chat.completions.create(
                model=self.llm_client.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,  # Lower temperature for more focused analysis
                max_tokens=1500
            )
            
            analysis = response.choices[0].message.content.strip()
            
            # Structure the analysis
            structured_analysis = self._structure_analysis(analysis, chat_content, month, week)
            
            # Store analysis for future reference
            self._store_analysis(structured_analysis, month, week, chat_id)
            
            return structured_analysis
            
        except Exception as e:
            print(f"❌ Error analyzing chat: {e}")
            return self._create_fallback_analysis(chat_content, month, week)
    
    def _gather_analysis_context(self, month: int, week: int) -> Dict[str, Any]:
        """Gather all relevant context for analysis"""
        context = {
            'persona': self._load_persona(),
            'current_month': self._load_month_data(month) if self._month_exists(month) else None,
            'previous_months': [],
            'wearable_data': self._load_wearable_data(month) if self._month_exists(month) else None,
            'all_previous_chats': []
        }
        
        # Load all previous months
        for prev_month in range(1, month + 1):
            if self._month_exists(prev_month):
                month_data = self._load_month_data(prev_month)
                context['previous_months'].append(month_data)
        
        # Load previous chats if they exist
        context['all_previous_chats'] = self._load_previous_chats(month, week)
        
        return context
    
    def _create_analysis_prompt(self, chat_content: str, month: int, week: int, context: Dict[str, Any]) -> str:
        """Create comprehensive analysis prompt"""
        
        current_month_data = context.get('current_month', {})
        wearable_data = context.get('wearable_data', {})
        persona = context.get('persona', {})
        
        # Calculate week date range
        week_start = f"Week {week} of Month {month}"
        
        prompt = f"""You are analyzing why a specific health coaching chat was generated. Provide deep insights into the decision-making process.

CHAT TO ANALYZE:
{chat_content}

CONTEXT INFORMATION:

PERSONA:
- Name: {persona.get('name', 'Ananya Mehta')}
- Age: {persona.get('age', 39)}
- Condition: {persona.get('chronic_condition', 'Prediabetes')}
- Location: {persona.get('location', 'Singapore')}
- Job: {persona.get('job', 'Senior Product Manager')}

CURRENT MONTH ({month}) DATA:
- Adherence: {current_month_data.get('adherence_pct', 'Unknown')}%
- Key challenges: {current_month_data.get('plan_modifications_needed', [])}
- Travel schedule: {current_month_data.get(f'travel_schedule_month{month}', {})}
- Exercise plan: {current_month_data.get('exercise_plan_week1_2', {})}
- Member research topics: {current_month_data.get('member_research_topics_this_month', {})}
- RLHF scores: {current_month_data.get('rlhf_scores', {})}

WEARABLE DATA TRENDS:
{self._summarize_wearable_trends(wearable_data) if wearable_data else 'No data available'}

PREVIOUS MONTHS PROGRESSION:
{self._summarize_previous_months(context['previous_months'])}

ANALYSIS QUESTIONS TO ANSWER:

1. **Why this specific chat content?**
   - What data points influenced the conversation topics?
   - How do the wearable metrics drive the discussion?
   - Which constraints shaped the advice given?

2. **Adherence realism check:**
   - How does the ~50% adherence constraint appear in this chat?
   - What travel disruptions are referenced?
   - Are plan modifications realistically addressed?

3. **Singapore context integration:**
   - How is local context (hawker centers, MRT, heat, business travel) incorporated?
   - What Singapore-specific challenges are addressed?

4. **Health progression logic:**
   - How does this chat build on previous months' outcomes?
   - What member research topics are being addressed?
   - How do RLHF scores influence the conversation quality?

5. **Constraint compliance:**
   - Business travel impacts (1 week/month): ✓/✗
   - Member-initiated questions (5/week): ✓/✗  
   - Exercise updates (every 2 weeks): ✓/✗
   - 5 hours/week commitment: ✓/✗
   - Prediabetes focus: ✓/✗

Provide your analysis in this format:

**DECISION RATIONALE:**
[Why these specific conversation topics were chosen]

**DATA INFLUENCES:**
[Specific metrics/data points that shaped the chat]

**CONSTRAINT COMPLIANCE:**
[How the chat adheres to hackathon constraints]

**SINGAPORE CONTEXT:**
[Local relevance and cultural adaptation]

**PROGRESSION LOGIC:**
[How this builds on previous months/weeks]

**REALISM FACTORS:**
[Elements that make this conversation authentic]

**AREAS FOR IMPROVEMENT:**
[If any, based on RLHF scores]

Be specific and reference actual data points from the context."""

        return prompt
    
    def _structure_analysis(self, raw_analysis: str, chat_content: str, month: int, week: int) -> Dict[str, Any]:
        """Structure the LLM analysis into organized format"""
        
        # Parse sections from the analysis
        sections = {
            'decision_rationale': self._extract_section(raw_analysis, 'DECISION RATIONALE'),
            'data_influences': self._extract_section(raw_analysis, 'DATA INFLUENCES'),
            'constraint_compliance': self._extract_section(raw_analysis, 'CONSTRAINT COMPLIANCE'),
            'singapore_context': self._extract_section(raw_analysis, 'SINGAPORE CONTEXT'),
            'progression_logic': self._extract_section(raw_analysis, 'PROGRESSION LOGIC'),
            'realism_factors': self._extract_section(raw_analysis, 'REALISM FACTORS'),
            'improvement_areas': self._extract_section(raw_analysis, 'AREAS FOR IMPROVEMENT'),
        }
        
        # Calculate analysis metadata
        chat_length = len(chat_content.split())
        chat_messages = len([line for line in chat_content.split('\n') if '[' in line and ']' in line])
        
        return {
            'chat_metadata': {
                'month': month,
                'week': week,
                'word_count': chat_length,
                'message_count': chat_messages,
                'analyzed_at': datetime.now().isoformat()
            },
            'analysis_sections': sections,
            'raw_analysis': raw_analysis,
            'summary': f"Analysis of Month {month}, Week {week} chat - {chat_messages} messages, {chat_length} words"
        }
    
    def _extract_section(self, text: str, section_header: str) -> str:
        """Extract a specific section from the analysis"""
        pattern = rf'\*\*{section_header}:\*\*\s*(.*?)(?=\*\*[A-Z\s]+:\*\*|$)'
        match = re.search(pattern, text, re.DOTALL)
        if match:
            return match.group(1).strip()
        return "Section not found"
    
    def _summarize_wearable_trends(self, wearable_data: Dict) -> str:
        """Summarize key wearable data trends"""
        if not wearable_data:
            return "No wearable data available"
        
        return f"""
- Average HRV: {wearable_data.get('avg_hrv', 'N/A')}ms
- Average RHR: {wearable_data.get('avg_rhr', 'N/A')}bpm  
- Average Sleep Latency: {wearable_data.get('avg_sleep', 'N/A')}min
- Workout Rate: {wearable_data.get('workout_rate', 'N/A')}%
- Travel Week Impact: {wearable_data.get('travel_impact', 'N/A')}
        """.strip()
    
    def _summarize_previous_months(self, previous_months: List[Dict]) -> str:
        """Summarize progression from previous months"""
        if not previous_months:
            return "No previous months available"
        
        summary = "Month progression:\n"
        for month_data in previous_months:
            month_num = month_data.get('month', 'Unknown')
            adherence = month_data.get('adherence_pct', 'Unknown')
            summary += f"- Month {month_num}: {adherence}% adherence\n"
        
        return summary.strip()
    
    def _store_analysis(self, analysis: Dict[str, Any], month: int, week: int, chat_id: Optional[str]):
        """Store analysis for future reference"""
        analysis_dir = f"{self.base_dir}/data/analyses"
        os.makedirs(analysis_dir, exist_ok=True)
        
        analysis_id = chat_id or f"m{month:02d}_w{week:02d}_{datetime.now().strftime('%H%M%S')}"
        analysis_file = f"{analysis_dir}/{analysis_id}.json"
        
        with open(analysis_file, 'w') as f:
            json.dump(analysis, f, indent=2)
        
        print(f"💾 Stored analysis: {analysis_file}")
    
    def _create_fallback_analysis(self, chat_content: str, month: int, week: int) -> Dict[str, Any]:
        """Create fallback analysis if LLM fails"""
        return {
            'chat_metadata': {
                'month': month,
                'week': week,
                'analyzed_at': datetime.now().isoformat(),
                'status': 'fallback'
            },
            'analysis_sections': {
                'decision_rationale': 'Analysis unavailable - LLM generation failed',
                'data_influences': 'Unable to determine data influences',
                'constraint_compliance': 'Could not verify constraint compliance',
                'singapore_context': 'Singapore context analysis unavailable',
                'progression_logic': 'Progression logic could not be analyzed',
                'realism_factors': 'Realism assessment unavailable',
                'improvement_areas': 'Improvement recommendations unavailable'
            },
            'summary': f"Fallback analysis for Month {month}, Week {week} chat"
        }
    
    def get_stored_analysis(self, month: int, week: int, chat_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Retrieve previously stored analysis"""
        analysis_dir = f"{self.base_dir}/data/analyses"
        
        if chat_id:
            analysis_file = f"{analysis_dir}/{chat_id}.json"
        else:
            # Look for any analysis for this month/week
            analysis_file = f"{analysis_dir}/m{month:02d}_w{week:02d}_*.json"
            import glob
            files = glob.glob(analysis_file)
            if files:
                analysis_file = files[0]  # Get the most recent
            else:
                return None
        
        if os.path.exists(analysis_file):
            with open(analysis_file, 'r') as f:
                return json.load(f)
        
        return None
    
    # Helper methods
    def _load_persona(self) -> Dict[str, Any]:
        """Load persona data"""
        persona_file = f"{self.base_dir}/data/personas/ananya.yaml"
        if os.path.exists(persona_file):
            with open(persona_file, 'r') as f:
                return yaml.safe_load(f)
        return {}
    
    def _load_month_data(self, month: int) -> Dict[str, Any]:
        """Load month data"""
        month_file = f"{self.base_dir}/data/months/m{month:02d}_summary.yaml"
        if os.path.exists(month_file):
            with open(month_file, 'r') as f:
                return yaml.safe_load(f)
        return {}
    
    def _load_wearable_data(self, month: int) -> Dict[str, Any]:
        """Load and summarize wearable data"""
        csv_file = f"{self.base_dir}/data/wearables/2025-{month:02d}.csv"
        if os.path.exists(csv_file):
            import pandas as pd
            df = pd.read_csv(csv_file)
            return {
                'avg_hrv': round(df['hrv_ms'].mean(), 1),
                'avg_rhr': round(df['rhr_bpm'].mean()),
                'avg_sleep': round(df['sleep_latency_min'].mean(), 1),
                'workout_rate': round(df['workout'].mean() * 100),
                'travel_impact': f"HRV ↓{round(df[df['travel_week']==0]['hrv_ms'].mean() - df[df['travel_week']==1]['hrv_ms'].mean(), 1)}ms during travel"
            }
        return {}
    
    def _month_exists(self, month: int) -> bool:
        """Check if month data exists"""
        month_file = f"{self.base_dir}/data/months/m{month:02d}_summary.yaml"
        return os.path.exists(month_file)
    
    def _load_previous_chats(self, month: int, week: int) -> List[str]:
        """Load previous chat history (if stored)"""
        # This would require implementing chat storage
        # For now, return empty list
        return []
