# Elyx Healthcare - Prompt Engineering Guide

## Overview
This document compiles all the prompt engineering techniques and LLM prompts used in the Elyx Healthcare project for generating realistic healthcare conversations, datasets, and analytics.

## Table of Contents
1. [Chat Generation Prompts](#chat-generation-prompts)
2. [RLHF (Reinforcement Learning from Human Feedback) Loop](#rlhf-loop)
3. [Dynamic Month Generation](#dynamic-month-generation)
4. [Chat Analysis & Critique](#chat-analysis--critique)
5. [Internal Metrics Generation](#internal-metrics-generation)
6. [Autonomous Journey Progression](#autonomous-journey-progression)
7. [Few-Shot Learning Examples](#few-shot-learning-examples)
8. [Prompt Engineering Techniques](#prompt-engineering-techniques)

---

## Chat Generation Prompts

### 1. Main Chat Generator (`prompts/generator_week.txt`)

**Purpose**: Generate realistic WhatsApp-style conversations between healthcare team and patient

**Key Techniques**:
- **Context Injection**: Multiple context layers (YAML state, month skeleton, wearable data)
- **Role-Specific Voice**: Each team member has distinct personality and expertise
- **Constraint-Based Generation**: Specific requirements for adherence, travel, Singapore context
- **PDF Attachment Integration**: Mandatory inclusion of relevant documents
- **Few-Shot Learning**: Real conversation examples for pattern matching

```prompt
You produce realistic WhatsApp-style chats between Ananya Mehta and the Elyx team:
Ruby (Concierge), Dr. Warren (Medical), Advik (Performance), Carla (Nutrition), Rachel (Physio), Neel (Lead Concierge).
Format: [MM/DD/YY, HH:MM AM] Name (Role): Message
1–3 sentences per message. Role-true tone.

FEW-SHOTS:
{few_shots_md}

CONTEXT - State memory (YAML):
{yaml_summary}

CONTEXT - Month skeleton:
{month_skeleton_text}

CONTEXT - Wearable data (daily metrics with travel_week flag):
{wearables_snippet_csv_or_bullets}

CONTEXT - Singapore & Travel Context:
- Member lives in Singapore, travels weekly for business (KL, Jakarta, Bangkok, etc.)
- Heat adaptation challenges, hawker food navigation, late US client calls
- Travel weeks show increased stress, disrupted sleep, lower HRV
- Include specific Singapore references (MRT, hawker centers, climate)

RLHF GUIDANCE (Current Scores - Chat Quality: {chat_quality_score}/10, Engagement: {member_engagement_score}/10, Adherence Realism: {adherence_realism_score}/10):
{rlhf_guidance}

Generate chats for week: {start_date} to {end_date} in {period}

Rules:
🔗 CRITICAL: MUST include 1-2 PDF attachments using exact format: *Attachment: filename.pdf*
   PDF Examples: Singapore_Hawker_Guide.pdf, Zone2_Workouts_Week{week}.pdf, Travel_Meal_Plan.pdf, Sleep_Hygiene_Guide.pdf, Prediabetes_Progress_Report.pdf, HRV_Tracking_Tips.pdf

- 20–30 messages this week
- At least 5 member-initiated messages (research questions, progress updates)
- Reference specific wearable data: "HRV dropped to 42ms during travel", "Sleep latency 18min - magnesium working!"
- At least 1 explicit reference to progression: compare current vs previous metrics
- At least 1 logistics thread (scheduling/travel)  
- Maintain realistic adherence based on month progression (Month 1: ~48%, Month 8: ~80%)
- Include Singapore context: hawker centers, MRT commute, client calls with US
- Travel week disruptions: mention specific destinations, hotel gyms, local food
- Keep role-specific voice: Ruby (warm logistics), Dr. Warren (clinical precision), Advik (data-driven performance), Carla (practical nutrition), Rachel (movement expertise), Neel (leadership support)
- Include realistic missed sessions with context: "Missed Zone 2 due to Jakarta client dinner", "HRV down - late call with SF team"

Output only the chats in WhatsApp format.
```

---

## RLHF (Reinforcement Learning from Human Feedback) Loop

### 2. Chat Critic (`prompts/critic.txt`)

**Purpose**: Evaluate generated chats against specific criteria and provide structured feedback

**Key Techniques**:
- **Structured Evaluation**: 10-point scoring system with specific criteria
- **JSON Output Format**: Structured response for programmatic processing
- **Quantitative Metrics**: Count-based evaluation (member-initiated messages, data references)
- **Constraint Validation**: Check against hackathon requirements

```prompt
SYSTEM
You are a strict evaluator of hackathon chat logs. You must be thorough and precise in your evaluation.

USER
Evaluate the transcript against these requirements:
1) Format regex: ^\[\d{2}\/\d{2}\/\d{2}, \d{1,2}:\d{2} (AM|PM)\] .+ \(.+\): .+$
2) Role correctness (team members stay in character)
3) ≥5 member-initiated messages
4) ≥1 reference to prior data (e.g., "HbA1c 6.1", "HRV median 46 ms", specific metrics from YAML)
5) ≥1 logistics/attachment thread
6) 1–3 sentences per message
7) Adherence ~50–60% (realistic misses with reasons)
8) Traceability: decisions cite data/events from YAML context
9) 20–30 total messages for the week
10) Timestamps are realistic for the specified week period

Scoring:
+1 Format compliance (≥95% of messages)
+1 Role correctness (team members in character)
+1 Member-initiated messages (≥5)
+2 Data references (≥1 explicit prior metric)
+1 Logistics/attachment thread (≥1)
+1 Message length (≤10% exceed 3 sentences)
+1 Adherence realism (50–60% with reasons)
+2 Traceability (clear data→decision→rationale chains)
-1 if total messages <20 or >30
-1 if timestamps are unrealistic for the week

Return JSON:
{
  "score": 0-10,
  "fail_reasons": [...],
  "suggested_edits": [...],
  "missing_requirements": [...],
  "metrics": {
    "member_initiated": int,
    "data_references": int,
    "logistics_threads": int,
    "format_pass_rate_pct": float,
    "total_messages": int,
    "adherence_realism": bool,
    "traceability_examples": [...]
  }
}

Transcript:
{week_chat_text}
```

### 3. Chat Regeneration (`prompts/regen.txt`)

**Purpose**: Improve failed chats based on critic feedback

**Key Techniques**:
- **Targeted Improvement**: Address specific missing requirements
- **Constraint Preservation**: Maintain original format and context
- **Incremental Enhancement**: Build on existing content rather than complete rewrite

```prompt
SYSTEM
You are an expert editor specializing in healthcare conversation quality improvement.

USER
Rewrite the transcript to satisfy these requirements:
{missing_requirements}

Additional edits needed:
{suggested_edits}

Constraints: 
- Keep original dates/roles where possible
- 1–3 sentences per message
- Maintain 50–60% adherence with realistic reasons for misses
- Add explicit data references where missing (cite specific metrics from YAML)
- Preserve WhatsApp format: [MM/DD/YY, HH:MM AM] Name (Role): Message
- Keep role-specific voices and expertise areas
- Ensure traceability: every recommendation should reference prior data/events
- Include human elements: work stress, travel disruptions, family commitments

Original transcript to fix:
{chat_text}

Return only the corrected transcript in WhatsApp format.
```

---

## Dynamic Month Generation

### 4. Month Data Generator (`src/dynamic_month_generator.py`)

**Purpose**: Generate comprehensive month-by-month health journey data

**Key Techniques**:
- **Progressive Complexity**: Month-specific constraints and expectations
- **Comprehensive Test Panels**: Detailed diagnostic requirements for months 1, 4, 7
- **Realistic Adherence Patterns**: Gradual improvement with setbacks
- **Singapore Context Integration**: Local lifestyle and business travel patterns

```prompt
You are generating Month {target_month} ({month_names[target_month]} 2025) health journey data for Ananya Mehta in Singapore.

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
```

---

## Chat Analysis & Critique

### 5. Chat Analyzer (`src/chat_analyzer.py`)

**Purpose**: Deep analysis of generated chats to understand decision-making and quality

**Key Techniques**:
- **Multi-Dimensional Analysis**: Decision rationale, data influences, constraint compliance
- **Context Integration**: Previous months, wearable data, persona information
- **Singapore-Specific Evaluation**: Local context and cultural adaptation
- **Progression Logic**: How chats build on previous interactions

```prompt
You are analyzing why a specific health coaching chat was generated. Provide deep insights into the decision-making process.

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

Be specific and reference actual data points from the context.
```

---

## Internal Metrics Generation

### 6. Provider Interaction Generator (`src/dynamic_month_generator.py`)

**Purpose**: Generate realistic internal metrics for healthcare provider interactions

**Key Techniques**:
- **Progressive Complexity**: Month-based interaction patterns
- **Provider-Specific Logic**: Different interaction types and durations per provider
- **Adherence-Based Adjustment**: More support when adherence is low
- **Realistic Scheduling**: Business hours, weekly distribution

**Algorithm**:
```python
# Base interaction patterns per provider based on month progression
base_interactions = {
    1: {"Dr. Warren": 12, "Advik": 16, "Carla": 14, "Rachel": 10, "Ruby": 18, "Neel": 6},
    2: {"Dr. Warren": 14, "Advik": 18, "Carla": 16, "Rachel": 12, "Ruby": 20, "Neel": 8}, 
    # ... progressive increase
    8: {"Dr. Warren": 18, "Advik": 22, "Carla": 20, "Rachel": 16, "Ruby": 24, "Neel": 10}
}

# Provider-specific interaction types and durations
provider_configs = {
    "Dr. Warren": {
        "types": ["chat_response", "consultation", "plan_review"],
        "durations": [8, 45, 30]
    },
    "Ruby": {
        "types": ["chat_response", "consultation", "plan_review"], 
        "durations": [3, 15, 10]
    }
    # ... other providers
}

# Adherence-based adjustment
adherence_multiplier = 1.2 if adherence_pct < 55 else 1.0
```

---

## Autonomous Journey Progression

### 7. Baseline Metrics Generator (`src/autonomous_journey.py`)

**Purpose**: Generate realistic baseline health metrics based on persona

**Key Techniques**:
- **Persona-Driven Generation**: Age, condition, and lifestyle-based metrics
- **JSON Output Format**: Structured response for programmatic use
- **Realistic Ranges**: Age-appropriate and condition-specific values

```prompt
Generate realistic baseline health metrics for this member:

Profile: {yaml.dump(persona, default_flow_style=False)}

Consider their conditions, age, lifestyle, and goals.

Return JSON with:
{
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
}

Make values realistic for a {persona.get('age', 39)}-year-old with {persona.get('conditions', {}).get('primary', 'no major conditions')}.
```

### 8. Month Progression Generator (`src/autonomous_journey.py`)

**Purpose**: Generate autonomous health journey progression for specific months

**Key Techniques**:
- **State-Based Generation**: Build on previous month's outcomes
- **Constraint Integration**: Diagnostic schedules, travel patterns, adherence rates
- **Predictive Modeling**: Expected metric changes based on interventions
- **Decision Rationale**: Explain why specific interventions were chosen

```prompt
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
{
    "month": {month},
    "period": "Month {month} (Date range)",
    "tests_scheduled": [list of tests if applicable],
    "interventions": {
        "exercise": [list],
        "nutrition": [list], 
        "supplements": [list],
        "lifestyle": [list]
    },
    "predicted_metrics": {
        "HbA1c": float or null,
        "HRV_median": int,
        "sleep_latency": int,
        // ... other metrics
    },
    "decision_rationale": [list of explanations]
}
```

---

## Few-Shot Learning Examples

### 9. Conversation Examples (`data/few_shots.md`)

**Purpose**: Provide realistic conversation patterns for the LLM to learn from

**Key Techniques**:
- **Role-Specific Examples**: Each team member's communication style
- **Data Integration**: How to reference specific metrics naturally
- **Logistics Handling**: Travel planning and resource sharing
- **Medical Follow-up**: Results discussion and next steps

**Example 1: Data Reference + Decision Making**
```
[02/15/25, 9:23 AM] Ananya Mehta (Member): Morning! HRV was 42ms yesterday, should I still do the interval session today?

[02/15/25, 9:31 AM] Advik (Performance): Morning Ananya! Good check-in. With HRV at 42ms, I'd recommend sticking to Zone 2 today.

[02/15/25, 9:32 AM] Advik (Performance): We're looking for a 7-day median ≥45ms before adding intervals. Your recovery comes first.

[02/15/25, 9:45 AM] Ananya Mehta (Member): Makes sense. Will do 30min Zone 2 walk instead. Thanks for the guidance!
```

**Example 2: Logistics + Travel Planning**
```
[02/22/25, 6:15 PM] Ananya Mehta (Member): Flying to Delhi tomorrow for 3 days. Any quick meal prep tips?

[02/22/25, 6:22 PM] Ruby (Concierge): Safe travels! I'm sending you our Travel Meal Hacks PDF right now.

[02/22/25, 6:23 PM] Ruby (Concierge): *Attachment: Travel Meal Hacks.pdf*

[02/22/25, 6:24 PM] Carla (Nutrition): Focus on protein at each meal - airport options include Greek yogurt, nuts, grilled chicken salads.

[02/22/25, 6:35 AM] Ananya Mehta (Member): Perfect timing! Downloaded and will pack some backup snacks too.
```

**Example 3: Medical Follow-up + Results Discussion**
```
[02/28/25, 2:45 PM] Dr. Warren (Medical): Your HbA1c results came in at 6.1%. This confirms prediabetes, but it's very manageable.

[02/28/25, 2:46 PM] Dr. Warren (Medical): With our Zone 2 training and nutrition changes, we're targeting <5.6% within 6-8 months.

[02/28/25, 3:12 PM] Ananya Mehta (Member): That's higher than I hoped but at least we have a clear target. What's our next step?

[02/28/25, 3:18 PM] Dr. Warren (Medical): Continue current protocol. We'll retest at Month 3 to track progress. The interventions we've started are evidence-based.

[02/28/25, 3:20 PM] Ananya Mehta (Member): Got it. Will stick to the plan. When do we add intervals?

[02/28/25, 3:25 PM] Advik (Performance): Once your HRV median hits 45ms for a full week. Your recovery will guide our progression.
```

**Example 4: Educational Support + Resource Sharing**
```
[03/05/25, 11:20 AM] Ananya Mehta (Member): Can someone explain the Zone 2 heart rate calculation again? I want to make sure I'm getting it right.

[03/05/25, 11:25 AM] Advik (Performance): Absolutely! For you it's roughly 135-145 bpm. I'm sending you our detailed guide now. *Attachment: Zone2_Heart_Rate_Guide.pdf*

[03/05/25, 11:30 AM] Rachel (Physio): I'm also sharing the mobility routine we discussed yesterday. *Attachment: Singapore_Climate_Mobility_Routine.pdf*

[03/05/25, 11:45 AM] Ananya Mehta (Member): Perfect! Having these PDFs will help me stay on track when traveling.
```

---

## Prompt Engineering Techniques

### 10. Key Techniques Used

#### **A. Context Layering**
- **Multiple Context Sources**: YAML state, month skeleton, wearable data, Singapore context
- **Progressive Context**: Previous months' outcomes influence current generation
- **Real-time Data Integration**: Current metrics drive conversation topics

#### **B. Constraint-Based Generation**
- **Specific Requirements**: 20-30 messages, 5 member-initiated, 1-3 sentences per message
- **Adherence Realism**: 50-60% adherence with realistic reasons for misses
- **Travel Integration**: 1 week/month business travel with specific destinations
- **Singapore Context**: Local lifestyle, food, climate, work culture

#### **C. Role-Specific Voice Engineering**
- **Distinct Personalities**: Each team member has unique communication style
- **Expertise Areas**: Medical precision, data-driven performance, practical nutrition
- **Consistent Characterization**: Maintain role authenticity across all interactions

#### **D. RLHF (Reinforcement Learning from Human Feedback)**
- **Structured Evaluation**: 10-point scoring with specific criteria
- **Quantitative Metrics**: Count-based assessment of requirements
- **Iterative Improvement**: Regenerate based on specific feedback
- **Quality Tracking**: Monitor scores across months

#### **E. Few-Shot Learning**
- **Pattern Examples**: Real conversation snippets for style matching
- **Scenario Coverage**: Data reference, logistics, medical follow-up, education
- **Format Consistency**: WhatsApp-style formatting with timestamps

#### **F. Structured Output Formats**
- **JSON Responses**: For evaluation and analysis
- **YAML Generation**: For month data and configuration
- **WhatsApp Format**: For chat conversations
- **PDF Integration**: Document attachments in conversations

#### **G. Progressive Complexity**
- **Month-Based Evolution**: Different expectations and constraints per month
- **Adherence Progression**: Gradual improvement with realistic setbacks
- **Test Panel Scheduling**: Comprehensive diagnostics at months 1, 4, 7
- **Exercise Progression**: Realistic advancement based on recovery metrics

#### **H. Realism Engineering**
- **Human Elements**: Work stress, travel disruptions, family commitments
- **Singapore Context**: Local references, climate adaptation, business culture
- **Medical Accuracy**: Evidence-based interventions and realistic outcomes
- **Time Constraints**: Business hours, realistic scheduling, travel impacts

#### **I. Data-Driven Generation**
- **Wearable Integration**: HRV, sleep, activity metrics drive conversations
- **Progression Tracking**: Compare current vs previous metrics
- **Adherence Patterns**: Realistic success and failure rates
- **Travel Impact**: Specific destination effects on health metrics

#### **J. Quality Assurance**
- **Multi-Stage Validation**: Generation → Critique → Regeneration
- **Constraint Checking**: Verify all requirements are met
- **Context Verification**: Ensure consistency with previous data
- **Realism Assessment**: Check for authentic human behavior patterns

---

## Summary

The Elyx Healthcare project demonstrates sophisticated prompt engineering techniques for generating realistic healthcare conversations and datasets. Key innovations include:

1. **Multi-layered context integration** for realistic conversation generation
2. **RLHF loop implementation** for continuous quality improvement
3. **Progressive complexity modeling** for month-by-month health journey evolution
4. **Singapore-specific cultural adaptation** for local relevance
5. **Structured evaluation systems** for consistent quality assessment
6. **Few-shot learning integration** for authentic communication patterns
7. **Constraint-based generation** for hackathon requirement compliance
8. **Data-driven conversation flow** based on wearable metrics and health progression

These techniques create a comprehensive system for generating realistic, engaging, and medically accurate healthcare conversations that reflect real-world patient-provider interactions.
