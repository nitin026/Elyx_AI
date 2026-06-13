import os
import yaml
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List, Tuple, Optional
import pandas as pd

from .models import MonthlyState, GenerationResult, CritiqueReport, load_yaml_file, save_yaml_file
from .llm_client import LLMClient
from .qc import QualityController
from .wearable_sim import WearableSimulator
from .internal_metrics import InternalMetricsService

class ChatOrchestrator:
    """Main orchestrator for the RLHF-lite chat generation loop"""
    
    def __init__(self, 
                 data_dir: str = "data",
                 prompts_dir: str = "prompts", 
                 outputs_dir: str = "outputs",
                 llm_client: Optional[LLMClient] = None):
        self.data_dir = data_dir
        self.prompts_dir = prompts_dir
        self.outputs_dir = outputs_dir
        
        # Initialize components
        self.llm_client = llm_client or LLMClient(model="llama3-70b-8192")
        self.qc = QualityController()
        self.wearable_sim = WearableSimulator()
        self.internal_metrics = InternalMetricsService()
        
        # Load prompts
        self.prompts = self._load_prompts()
        
        # Load persona and few-shots
        self.persona = self._load_persona()
        self.few_shots = self._load_few_shots()
        
        # Month skeletons for context
        self.month_skeletons = self._get_month_skeletons()
    
    def _load_prompts(self) -> Dict[str, str]:
        """Load all prompt templates"""
        prompts = {}
        
        prompt_files = {
            'generator': 'generator_week.txt',
            'critic': 'critic.txt', 
            'regen': 'regen.txt'
        }
        
        for name, filename in prompt_files.items():
            filepath = os.path.join(self.prompts_dir, filename)
            if os.path.exists(filepath):
                with open(filepath, 'r') as f:
                    prompts[name] = f.read()
            else:
                print(f"Warning: Prompt file {filepath} not found")
                prompts[name] = ""
        
        return prompts
    
    def _load_persona(self) -> Dict[str, Any]:
        """Load member persona configuration"""
        persona_path = os.path.join(self.data_dir, "personas", "ananya.yaml")
        if os.path.exists(persona_path):
            return load_yaml_file(persona_path)
        return {}
    
    def _load_few_shots(self) -> str:
        """Load few-shot examples"""
        few_shots_path = os.path.join(self.data_dir, "few_shots.md")
        if os.path.exists(few_shots_path):
            with open(few_shots_path, 'r') as f:
                return f.read()
        return ""
    
    def _get_month_skeletons(self) -> Dict[int, str]:
        """Get month-by-month skeleton descriptions"""
        return {
            1: """Month 1 (Feb 2025) — Onboarding & Baseline
Week 1: onboarding, wearable sync, baseline orders (fasting glucose, HbA1c, lipids, Vit D)
Week 2: labs return (HbA1c ~6.1), start Zone 2, dinner timing, no late-night snacks
Week 3: sleep hygiene (blue light, wind-down), magnesium-rich foods, neck mobility
Week 4: 3-day Delhi trip → HRV dip; travel meal PDF; month review (55–60% adherence)""",
            
            2: """Month 2 (Mar 2025) — Consistency + Intervals Gate
Week 1: monitor HRV median; consider intervals if ≥45ms 7-day median
Week 2: add 1× intervals; physio pre/post routine
Week 3: migraines trigger → hydration/electrolytes; screen breaks
Week 4: 4-day Jakarta trip; hotel routine; prep for Month 3 labs""",
            
            3: """Month 3 (Apr 2025) — First Diagnostics & Adjustments
Week 1–2: fasting labs (HbA1c, lipids), wearable trends
Week 3: results discussion; if LDL high → EPA/DHA + niacin (tolerability guidance)
Week 4: adjust macros (protein ↑, refined carbs ↓), adherence coaching""",
            
            4: """Month 4 (May 2025) — Stabilize & Sleep/Migraine Control
Week 1: enforce sleep window, caffeine cutoff
Week 2: stress spike (sprint launch); HRV variability; recovery protocol
Week 3: migraine auras reduced? check patterns; physio neck program
Week 4: domestic travel; "food ordering scripts" for late calls""",
            
            5: """Month 5 (Jun 2025) — Travel-Heavy + Habit Safeguards
Week 1: family weekend; adherence drops → "minimum viable plan"
Week 2: hotel resistance band set; intervals only if HRV gate met
Week 3: prep Month 6 diagnostics
Week 4: experiment with time-restricted eating (if medically appropriate)""",
            
            6: """Month 6 (Jul 2025) — Second Diagnostics & Course Correct
Week 1–2: labs; compare with Month 3
Week 3: adjust supplements/meds based on deltas
Week 4: training block shift (progression or deload), migraine frequency check""",
            
            7: """Month 7 (Aug 2025) — Launch Peak + Stress Management
Week 1: launch week → high strain; protect sleep; light training
Week 2: coaching on meetings/eating windows; concierge reschedules
Week 3: HRV recovery; reintroduce intervals
Week 4: plan final Month 8 labs""",
            
            8: """Month 8 (Sep 2025) — Final Diagnostics & Wrap-Up
Week 1–2: labs; sleep metrics review
Week 3: results: target HbA1c < 5.6, migraine frequency ↓, sleep latency < 20 min
Week 4: graduation report + next-year plan"""
        }
    
    def generate_week(self, 
                     month: int, 
                     week: int,
                     yaml_state: Dict[str, Any],
                     start_date: str,
                     end_date: str) -> str:
        """Generate chat for a single week"""
        
        # Get wearable data snippet for context
        wearable_data = self._get_wearable_snippet(month, start_date, end_date)
        
        # Get RLHF scores to influence generation
        rlhf_scores = yaml_state.get('rlhf_scores', {})
        chat_quality = rlhf_scores.get('chat_quality', 7.0)
        member_engagement = rlhf_scores.get('member_engagement', 7.0)
        adherence_realism = rlhf_scores.get('adherence_realism', 7.0)
        
        # Prepare template variables with RLHF influence
        template_vars = {
            'MEMBER': yaml_state.get('persona', {}).get('name', 'Ananya Mehta'),
            'few_shots_md': self.few_shots,
            'yaml_summary': yaml.dump(yaml_state, default_flow_style=False),
            'month_skeleton_text': self.month_skeletons.get(month, ''),
            'wearables_snippet_csv_or_bullets': wearable_data,
            'start_date': start_date,
            'end_date': end_date,
            'period': yaml_state.get('period', f'Month {month}'),
            'rlhf_guidance': self._get_rlhf_guidance(chat_quality, member_engagement, adherence_realism),
            'chat_quality_score': chat_quality,
            'member_engagement_score': member_engagement,
            'adherence_realism_score': adherence_realism
        }
        
        chat_text = self.llm_client.generate_chat(
            self.prompts['generator'],
            template_vars,
            temperature=0.7
        )
        
        # Automatically track provider interactions from generated chat
        try:
            self._track_chat_interactions(chat_text, month, week)
        except Exception as e:
            print(f"Warning: Could not track provider interactions: {e}")
        
        # Ensure PDF attachments are included
        chat_text = self._ensure_pdf_attachments(chat_text, month, week)
        
        return chat_text
    
    def _ensure_pdf_attachments(self, chat_text: str, month: int, week: int) -> str:
        """Ensure PDF attachments are included in the chat - add them if missing"""
        import re
        
        # Check if attachments already exist
        if '*Attachment:' in chat_text and '.pdf' in chat_text:
            print(f"✅ PDF attachments already present in M{month}W{week}")
            return chat_text
        
        # PDF attachment examples based on context
        pdf_options = [
            f"Zone2_Workouts_Week{week}.pdf",
            "Singapore_Hawker_Guide.pdf", 
            "Travel_Meal_Plan.pdf",
            "Sleep_Hygiene_Guide.pdf",
            f"Prediabetes_Progress_M{month}.pdf",
            "HRV_Tracking_Tips.pdf",
            "Stress_Management_Guide.pdf",
            "Mobility_Routine_Singapore.pdf"
        ]
        
        # Select appropriate PDF based on month/week
        selected_pdf = pdf_options[week % len(pdf_options)]
        
        # Find team member messages to add attachment after
        lines = chat_text.split('\n')
        chat_lines = [line for line in lines if line.strip()]
        
        # Look for a team member message to add attachment after
        attachment_added = False
        for i, line in enumerate(chat_lines):
            if any(name in line for name in ['Ruby', 'Carla', 'Advik', 'Dr. Warren', 'Rachel', 'Neel']) and not attachment_added:
                # Parse the timestamp and sender from the line
                try:
                    # Extract timestamp and sender info
                    timestamp_part = line.split(']')[0] + ']'
                    sender_part = line.split('] ')[1].split(':')[0]
                    
                    # Create attachment message
                    attachment_line = f"{timestamp_part} {sender_part}: *Attachment: {selected_pdf}*"
                    
                    # Insert after this message
                    chat_lines.insert(i + 1, "")
                    chat_lines.insert(i + 2, attachment_line)
                    attachment_added = True
                    print(f"📎 Added PDF attachment: {selected_pdf} to M{month}W{week}")
                    break
                except:
                    continue
        
        if not attachment_added:
            # Fallback: add at the end
            chat_lines.append("")
            chat_lines.append(f"[{month:02d}/0{week}/25, 11:30 AM] Ruby (Concierge): *Attachment: {selected_pdf}*")
            print(f"📎 Added fallback PDF attachment: {selected_pdf} to M{month}W{week}")
        
        return '\n'.join(chat_lines)
    
    def _get_rlhf_guidance(self, chat_quality: float, member_engagement: float, adherence_realism: float) -> str:
        """Generate RLHF-based guidance for chat generation"""
        guidance = []
        
        # Chat quality improvements
        if chat_quality < 8.0:
            guidance.append("FOCUS: Improve chat quality - add more specific health data references, clearer medical context")
        elif chat_quality >= 9.0:
            guidance.append("MAINTAIN: Excellent chat quality - continue sophisticated health discussions")
        
        # Member engagement improvements  
        if member_engagement < 8.0:
            guidance.append("FOCUS: Increase member engagement - add more member-initiated research questions, curiosity-driven conversations")
        elif member_engagement >= 9.0:
            guidance.append("MAINTAIN: Excellent engagement - continue high-level research and implementation discussions")
            
        # Adherence realism improvements
        if adherence_realism < 8.0:
            guidance.append("FOCUS: Improve adherence realism - include more travel disruptions, work stress, realistic setbacks")
        elif adherence_realism >= 9.0:
            guidance.append("MAINTAIN: Excellent adherence realism - continue realistic struggle and success patterns")
            
        return " | ".join(guidance) if guidance else "MAINTAIN: All RLHF scores are good - continue current quality level"
    
    def critique_week(self, chat_text: str) -> Dict[str, Any]:
        """Critique generated chat and return structured feedback"""
        return self.llm_client.critique_chat(
            self.prompts['critic'],
            chat_text,
            temperature=0.3
        )
    
    def regenerate_week(self, 
                       chat_text: str, 
                       missing_requirements: List[str],
                       suggested_edits: List[str]) -> str:
        """Regenerate chat based on critique feedback"""
        return self.llm_client.regenerate_chat(
            self.prompts['regen'],
            chat_text,
            missing_requirements,
            suggested_edits,
            temperature=0.7
        )
    
    def rl_loop(self, 
               month: int,
               week: int,
               yaml_state: Dict[str, Any],
               start_date: str,
               end_date: str,
               samples: int = 2,
               max_iterations: int = 3,
               target_score: float = 8.0) -> GenerationResult:
        """Run the RLHF-lite loop: generate → critique → regenerate"""
        
        print(f"Starting RL loop for Month {month}, Week {week}")
        
        # Multi-sample bandit: try N variants, keep best
        candidates = []
        for i in range(samples):
            print(f"  Generating candidate {i+1}/{samples}")
            chat = self.generate_week(month, week, yaml_state, start_date, end_date)
            critique = self.critique_week(chat)
            score = critique.get('score', 0)
            candidates.append((chat, critique, score))
            print(f"    Candidate {i+1} score: {score}")
        
        # Select best candidate
        best_chat, best_critique, best_score = max(candidates, key=lambda x: x[2])
        print(f"  Best initial candidate score: {best_score}")
        
        iterations = 0
        while best_score < target_score and iterations < max_iterations:
            iterations += 1
            print(f"  Iteration {iterations}: Improving (current score: {best_score})")
            
            # Regenerate based on critique
            missing_reqs = best_critique.get('missing_requirements', [])
            suggested_edits = best_critique.get('suggested_edits', [])
            
            improved_chat = self.regenerate_week(best_chat, missing_reqs, suggested_edits)
            improved_critique = self.critique_week(improved_chat)
            improved_score = improved_critique.get('score', 0)
            
            print(f"    Improved score: {improved_score}")
            
            # Keep improvement if better
            if improved_score > best_score:
                best_chat = improved_chat
                best_critique = improved_critique
                best_score = improved_score
            
            # Early exit if target reached
            if best_score >= target_score:
                print(f"    Target score {target_score} reached!")
                break
        
        print(f"  Final score: {best_score} after {iterations} iterations")
        
        return GenerationResult(
            chat_text=best_chat,
            critique_report=CritiqueReport(**best_critique),
            iterations=iterations,
            final_score=best_score
        )
    
    def generate_month(self, month: int) -> Dict[str, Any]:
        """Generate all weeks for a month"""
        
        print(f"\n=== Generating Month {month} ===")
        
        # Load or create monthly state
        yaml_state = self._load_or_create_monthly_state(month)
        
        # Generate wearable data for the month
        wearable_data = self._generate_month_wearables(month, yaml_state)
        
        # Get week boundaries for the month
        week_boundaries = self._get_week_boundaries(month, 2025)
        
        month_chats = []
        week_reports = []
        
        for week in range(1, 5):  # 4 weeks per month
            if week <= len(week_boundaries):
                start_date, end_date = week_boundaries[week-1]
                
                print(f"\nGenerating Week {week} ({start_date} to {end_date})")
                
                # Run RL loop for this week
                result = self.rl_loop(
                    month=month,
                    week=week,
                    yaml_state=yaml_state,
                    start_date=start_date,
                    end_date=end_date
                )
                
                month_chats.append(result.chat_text)
                week_reports.append({
                    'week': week,
                    'start_date': start_date,
                    'end_date': end_date,
                    'final_score': result.final_score,
                    'iterations': result.iterations,
                    'critique': result.critique_report.dict()
                })
                
                # Save individual week file
                week_filename = f"m{month:02d}_wk{week}.txt"
                week_filepath = os.path.join(self.outputs_dir, week_filename)
                with open(week_filepath, 'w') as f:
                    f.write(result.chat_text)
                
                print(f"Saved: {week_filename} (score: {result.final_score})")
        
        # Combine all weeks into monthly file
        full_month_chat = "\n\n".join(month_chats)
        month_filename = f"m{month:02d}_full.txt"
        month_filepath = os.path.join(self.outputs_dir, month_filename)
        with open(month_filepath, 'w') as f:
            f.write(full_month_chat)
        
        # Update monthly state based on generated content
        updated_state = self._update_monthly_state(yaml_state, month_chats, month)
        
        # Save updated state
        state_filename = f"m{month:02d}_summary.yaml"
        state_filepath = os.path.join(self.data_dir, "months", state_filename)
        save_yaml_file(updated_state, state_filepath)
        
        # Save wearable data
        wearable_filename = f"2025-{month:02d}.csv"
        wearable_filepath = os.path.join(self.data_dir, "wearables", wearable_filename)
        wearable_data.to_csv(wearable_filepath, index=False)
        
        print(f"\nMonth {month} complete!")
        print(f"  - Chat file: {month_filename}")
        print(f"  - State file: {state_filename}")
        print(f"  - Wearable file: {wearable_filename}")
        
        return {
            'month': month,
            'chat_file': month_filepath,
            'state_file': state_filepath,
            'wearable_file': wearable_filepath,
            'week_reports': week_reports,
            'monthly_state': updated_state
        }
    
    def _load_or_create_monthly_state(self, month: int) -> Dict[str, Any]:
        """Load existing monthly state or create from template"""
        state_filepath = os.path.join(self.data_dir, "months", f"m{month:02d}_summary.yaml")
        
        if os.path.exists(state_filepath):
            return load_yaml_file(state_filepath)
        else:
            # Create from template or previous month
            if month == 1:
                # Use the template we created
                template_path = os.path.join(self.data_dir, "months", "m01_summary.yaml")
                if os.path.exists(template_path):
                    return load_yaml_file(template_path)
            else:
                # Evolve from previous month
                prev_state_path = os.path.join(self.data_dir, "months", f"m{month-1:02d}_summary.yaml")
                if os.path.exists(prev_state_path):
                    return self._evolve_monthly_state(load_yaml_file(prev_state_path), month)
            
            # Fallback: create minimal state
            return self._create_minimal_state(month)
    
    def _evolve_monthly_state(self, prev_state: Dict[str, Any], month: int) -> Dict[str, Any]:
        """Evolve state from previous month"""
        new_state = prev_state.copy()
        new_state['month'] = month
        new_state['period'] = f"{self._get_month_name(month)} 2025"
        
        # Update key metrics with realistic progression
        if 'key_metrics' in new_state:
            metrics = new_state['key_metrics']
            
            # HRV improvement
            if metrics.get('HRV_median'):
                metrics['HRV_median'] += np.random.uniform(0.5, 2.0)
            
            # Sleep latency improvement
            if metrics.get('sleep_latency'):
                metrics['sleep_latency'] = max(15, metrics['sleep_latency'] - np.random.uniform(1, 3))
        
        # Clear previous month events
        new_state['events'] = []
        new_state['issues'] = []
        new_state['attachments_sent'] = []
        
        return new_state
    
    def _create_minimal_state(self, month: int) -> Dict[str, Any]:
        """Create minimal state for a month"""
        return {
            'month': month,
            'period': f"{self._get_month_name(month)} 2025",
            'persona': {
                'name': 'Ananya Mehta',
                'age': 39,
                'location': 'Bangalore, IN'
            },
            'conditions': ['prediabetes', 'migraines', 'neck stiffness'],
            'key_metrics': {
                'HbA1c': None,
                'LDL': None,
                'HRV_median': 46,
                'RHR': 71,
                'sleep_latency': 25
            },
            'events': [],
            'issues': [],
            'interventions': {
                'exercise': ['Zone 2, 30m, 4x/wk'],
                'nutrition': ['protein ≥1.4 g/kg', 'no late-night snacks'],
                'supplements': ['magnesium glycinate 200 mg nightly']
            },
            'adherence_pct': 55,
            'mood': 'motivated but time-pressed',
            'decisions_and_rationale': [],
            'promises_next_month': [],
            'attachments_sent': []
        }
    
    def _get_month_name(self, month: int) -> str:
        """Get month name from number"""
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        # Month 1 = Feb, Month 2 = Mar, etc.
        return months[(month % 12) + 1]
    
    def _generate_month_wearables(self, month: int, yaml_state: Dict[str, Any]) -> pd.DataFrame:
        """Generate wearable data for the month"""
        travel_days = self.wearable_sim.get_month_travel_days(month)
        stress_days = self.wearable_sim.get_month_stress_days(month)
        adherence_pct = yaml_state.get('adherence_pct', 55)
        
        # Adjust month number for calendar (month 1 = Feb = 2)
        calendar_month = month + 1
        
        return self.wearable_sim.generate_month_data(
            month=calendar_month,
            year=2025,
            travel_days=travel_days,
            stress_days=stress_days,
            adherence_pct=adherence_pct
        )
    
    def _get_wearable_snippet(self, month: int, start_date: str, end_date: str) -> str:
        """Get wearable data snippet for context"""
        # This would load actual wearable data if available
        # For now, return summary bullets
        travel_days = self.wearable_sim.get_month_travel_days(month)
        stress_days = self.wearable_sim.get_month_stress_days(month)
        
        snippets = []
        
        if travel_days:
            snippets.append(f"Travel days this month: {travel_days}")
        
        if stress_days:
            snippets.append(f"High-stress days: {stress_days}")
        
        snippets.append("HRV median tracking for interval gate (target: ≥45ms)")
        snippets.append("Sleep latency improving with magnesium supplementation")
        
        return "\n".join(f"• {snippet}" for snippet in snippets)
    
    def _get_week_boundaries(self, month: int, year: int) -> List[Tuple[str, str]]:
        """Get start/end dates for each week in the month"""
        # Month 1 = Feb, Month 2 = Mar, etc.
        calendar_month = month + 1
        
        # Start from first day of month
        month_start = datetime(year, calendar_month, 1)
        
        weeks = []
        current_date = month_start
        
        for week in range(4):  # 4 weeks per month
            week_start = current_date
            week_end = week_start + timedelta(days=6)
            
            # Ensure we don't go past month end
            if calendar_month == 12:
                next_month_start = datetime(year + 1, 1, 1)
            else:
                next_month_start = datetime(year, calendar_month + 1, 1)
            
            if week_end >= next_month_start:
                week_end = next_month_start - timedelta(days=1)
            
            weeks.append((
                week_start.strftime('%Y-%m-%d'),
                week_end.strftime('%Y-%m-%d')
            ))
            
            current_date = week_end + timedelta(days=1)
            
            # Stop if we've reached the next month
            if current_date >= next_month_start:
                break
        
        return weeks
    
    def _update_monthly_state(self, 
                            current_state: Dict[str, Any], 
                            month_chats: List[str], 
                            month: int) -> Dict[str, Any]:
        """Update monthly state based on generated chats"""
        # This would analyze the chats and extract key events, decisions, etc.
        # For now, return the current state with minimal updates
        
        updated_state = current_state.copy()
        
        # Add some realistic events based on month
        month_events = {
            1: ["Baseline lab results received", "Started Zone 2 training", "Delhi business trip"],
            2: ["Added interval training", "Jakarta trip planned", "Migraine pattern analysis"],
            3: ["Month 3 lab work ordered", "Nutrition macro adjustments", "HRV trending upward"],
            # Add more as needed
        }
        
        if month in month_events:
            updated_state['events'] = month_events[month]
        
        return updated_state
    
    def _track_chat_interactions(self, chat_text: str, month: int, week: int):
        """Track provider interactions from generated chat"""
        import re
        from .models import ChatMessage
        
        # Parse chat into messages for metrics tracking
        message_regex = r'\[([^\]]+)\] ([^(]+) \(([^)]+)\): ([\s\S]*?)(?=\n\[|$)'
        
        chat_messages = []
        for match in re.finditer(message_regex, chat_text):
            chat_messages.append(ChatMessage(
                timestamp=match.group(1),
                name=match.group(2).strip(),
                role=f"({match.group(3)})",
                message=match.group(4).strip()
            ))
        
        # Track provider interactions
        interactions = self.internal_metrics.track_chat_interaction(chat_messages, month, week)
        
        # Save each interaction
        for interaction in interactions:
            self.internal_metrics.save_interaction(interaction)
        
        if interactions:
            total_minutes = sum(i.duration_minutes for i in interactions)
            print(f"📊 Tracked {len(interactions)} provider interactions ({total_minutes:.1f} min)")

# Import numpy for the evolution function
import numpy as np
