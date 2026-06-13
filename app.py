from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import os
import yaml
import pandas as pd
import json
from datetime import datetime

from src.orchestrator import ChatOrchestrator
from src.autonomous_journey import AutonomousJourney
from src.dynamic_month_generator import DynamicMonthGenerator
from src.chat_analyzer import ChatAnalyzer
from src.models import load_yaml_file, save_yaml_file
from src.wearable_sim import WearableSimulator
from src.internal_metrics import InternalMetricsService

app = FastAPI(
    title="Elyx Chat Generator API",
    description="Backend API for generating realistic healthcare chat conversations",
    version="1.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize all components
try:
    orchestrator = ChatOrchestrator(
        data_dir="data",
        prompts_dir="prompts",
        outputs_dir="outputs"
    )
    autonomous_journey = AutonomousJourney()
    dynamic_generator = DynamicMonthGenerator()
    chat_analyzer = ChatAnalyzer()
    internal_metrics = InternalMetricsService()
    print("✅ All components initialized successfully")
except Exception as e:
    print(f"❌ Error initializing components: {e}")
    print("Please check that GROQ_API_KEY environment variable is set")
    # Initialize with None to prevent crashes
    orchestrator = None
    autonomous_journey = None
    dynamic_generator = None
    chat_analyzer = None
    internal_metrics = None

# Response models
class GenerateWeekResponse(BaseModel):
    success: bool
    chat: str
    critique_report: Dict[str, Any]
    iterations: int
    final_score: float
    week_info: Dict[str, Any]

class MonthlySummaryResponse(BaseModel):
    success: bool
    month: int
    period: str
    summary: Dict[str, Any]

class DashboardDataResponse(BaseModel):
    success: bool
    member_name: str
    hba1c_trend: List[Dict[str, Any]]
    hrv_trend: List[Dict[str, Any]]
    adherence_trend: List[Dict[str, Any]]
    sleep_latency_trend: List[Dict[str, Any]]
    migraine_frequency: List[Dict[str, Any]]
    key_events: List[Dict[str, Any]]

class GenerateMonthResponse(BaseModel):
    success: bool
    month: int
    chat_file: str
    state_file: str
    wearable_file: str
    week_reports: List[Dict[str, Any]]

class ChatAnalysisResponse(BaseModel):
    success: bool
    analysis: Dict[str, Any]
    chat_metadata: Dict[str, Any]

class MonthGenerationResponse(BaseModel):
    success: bool
    month: int
    generated: bool
    summary: Dict[str, Any]
    message: str

class InternalMetricsResponse(BaseModel):
    success: bool
    monthly_metrics: List[Dict[str, Any]]
    provider_utilization: Dict[str, Any]
    cost_trends: List[Dict[str, Any]]
    hours_trends: List[Dict[str, Any]]
    utilization_trends: List[Dict[str, Any]]

# Health check
@app.get("/")
async def root():
    return {"message": "Elyx Chat Generator API is running", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/generate_autonomous_journey")
async def generate_autonomous_journey(months: int = Query(8, ge=1, le=12)):
    """Generate complete autonomous member journey"""
    try:
        journey = autonomous_journey.generate_full_journey(
            "data/personas/ananya.yaml", 
            months=months
        )
        return {
            "success": True,
            "message": f"Generated {months}-month autonomous journey",
            "months_created": len(journey),
            "decision_log_entries": len(autonomous_journey.decision_log)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating journey: {str(e)}")

@app.get("/get_decision_rationale")
async def get_decision_rationale(
    month: int = Query(..., ge=1, le=8),
    intervention: str = Query(None, description="Filter by intervention type")
):
    """Get decision rationale for specific month/intervention for visualization"""
    try:
        # Load decision log
        decision_log_path = "data/decision_log.json"
        if not os.path.exists(decision_log_path):
            return {
                "success": False,
                "message": "No decision log found. Generate autonomous journey first.",
                "rationales": []
            }
        
        with open(decision_log_path, 'r') as f:
            decision_log = json.load(f)
        
        # Filter decisions for the month
        month_decisions = [d for d in decision_log if d.get("month") == month]
        
        # Further filter by intervention if specified
        if intervention:
            month_decisions = [
                d for d in month_decisions 
                if intervention.lower() in d.get("decision", "").lower()
            ]
        
        return {
            "success": True,
            "month": month,
            "intervention_filter": intervention,
            "rationales": [d.get("decision", "") for d in month_decisions],
            "timestamps": [d.get("timestamp", "") for d in month_decisions]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting rationale: {str(e)}")

@app.get("/get_journey_timeline") 
async def get_journey_timeline():
    """Get complete journey timeline for visualization"""
    try:
        timeline = []
        
        # Load all month summaries
        for month in range(1, 9):
            file_path = f"data/months/m{month:02d}_summary.yaml"
            if os.path.exists(file_path):
                month_data = load_yaml_file(file_path)
                timeline.append({
                    "month": month,
                    "period": month_data.get("period", f"Month {month}"),
                    "tests_scheduled": month_data.get("tests_scheduled", []),
                    "key_events": month_data.get("events", []),
                    "adherence_pct": month_data.get("adherence_pct", 50),
                    "interventions": month_data.get("interventions", {}),
                    "metrics": month_data.get("predicted_metrics", {})
                })
        
        return {
            "success": True,
            "timeline": timeline,
            "total_months": len(timeline)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting timeline: {str(e)}")

# Core generation endpoints
@app.get("/generate_week", response_model=GenerateWeekResponse)
async def generate_week(
    month: int = Query(..., ge=1, le=8, description="Month number (1-8)"),
    week: int = Query(..., ge=1, le=4, description="Week number (1-4)")
):
    """Generate a week of chat conversations with on-demand month generation"""
    try:
        # Generate month on-demand if needed
        monthly_data = dynamic_generator.generate_month_on_demand(month)
        
        # Load monthly state
        state_file = f"data/months/m{month:02d}_summary.yaml"
        if not os.path.exists(state_file):
            raise HTTPException(status_code=404, detail=f"Monthly state file not found for month {month}")
        
        yaml_state = load_yaml_file(state_file)
        
        # Get week boundaries
        week_boundaries = orchestrator._get_week_boundaries(month, 2025)
        if week > len(week_boundaries):
            raise HTTPException(status_code=400, detail=f"Week {week} not available for month {month}")
        
        start_date, end_date = week_boundaries[week - 1]
        
        # Generate week directly (simpler than RL loop for testing)
        chat_text = orchestrator.generate_week(
            month=month,
            week=week,
            yaml_state=yaml_state,
            start_date=start_date,
            end_date=end_date
        )
        
        # Mock critique report for now
        mock_critique = {
            "score": 8.5,
            "fail_reasons": [],
            "suggested_edits": [],
            "missing_requirements": [],
            "metrics": {
                "member_initiated": 5,
                "data_references": 2,
                "format_pass_rate_pct": 95.0
            }
        }
        
        # Track provider interactions from generated chat
        try:
            from .models import ChatMessage
            
            # Parse chat into messages for metrics tracking
            message_regex = r'\[([^\]]+)\] ([^(]+) \(([^)]+)\): ([\s\S]*?)(?=\n\[|$)'
            import re
            
            chat_messages = []
            for match in re.finditer(message_regex, chat_text):
                chat_messages.append(ChatMessage(
                    timestamp=match.group(1),
                    name=match.group(2).strip(),
                    role=f"({match.group(3)})",
                    message=match.group(4).strip()
                ))
            
            # Track provider interactions
            interactions = internal_metrics.track_chat_interaction(chat_messages, month, week)
            for interaction in interactions:
                internal_metrics.save_interaction(interaction)
            
        except Exception as e:
            print(f"Warning: Could not track provider interactions: {e}")
        
        return GenerateWeekResponse(
            success=True,
            chat=chat_text,
            critique_report=mock_critique,
            iterations=1,
            final_score=8.5,
            week_info={
                "month": month,
                "week": week,
                "start_date": start_date,
                "end_date": end_date,
                "period": yaml_state.get("period", f"Month {month}")
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating week: {str(e)}")

@app.post("/generate_month", response_model=GenerateMonthResponse)
async def generate_month(month: int = Query(..., ge=1, le=8, description="Month number (1-8)")):
    """Generate all weeks for a complete month"""
    try:
        result = orchestrator.generate_month(month)
        
        return GenerateMonthResponse(
            success=True,
            month=month,
            chat_file=result['chat_file'],
            state_file=result['state_file'],
            wearable_file=result['wearable_file'],
            week_reports=result['week_reports']
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating month: {str(e)}")

# Data retrieval endpoints
@app.get("/get_summary/{month}", response_model=MonthlySummaryResponse)
async def get_monthly_summary(month: int, generate: bool = Query(False, description="Generate month on-demand if missing")):
    """Get monthly summary YAML data with optional on-demand generation"""
    if month < 1 or month > 8:
        raise HTTPException(status_code=400, detail="Month must be between 1 and 8")
    
    try:
        state_file = f"data/months/m{month:02d}_summary.yaml"
        
        # Check if month exists
        if not os.path.exists(state_file):
            if generate:
                # Generate month on-demand if requested
                summary = dynamic_generator.generate_month_on_demand(month)
            else:
                # Return empty response if month doesn't exist and generation not requested
                raise HTTPException(status_code=404, detail=f"Month {month} data not found. Use ?generate=true to create it.")
        else:
            # Load existing month data
            summary = load_yaml_file(state_file)
        
        return MonthlySummaryResponse(
            success=True,
            month=month,
            period=summary.get("period", f"Month {month}"),
            summary=summary
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions 
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading summary: {str(e)}")

@app.get("/get_chat/{month}")
async def get_monthly_chat(month: int):
    """Get full monthly chat transcript"""
    if month < 1 or month > 8:
        raise HTTPException(status_code=400, detail="Month must be between 1 and 8")
    
    try:
        chat_file = f"outputs/m{month:02d}_full.txt"
        if not os.path.exists(chat_file):
            raise HTTPException(status_code=404, detail=f"Chat not found for month {month}")
        
        with open(chat_file, 'r') as f:
            chat_content = f.read()
        
        return {
            "success": True,
            "month": month,
            "chat": chat_content,
            "file_path": chat_file
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading chat: {str(e)}")

@app.get("/get_wearable_data/{month}")
async def get_wearable_data(month: int):
    """Get wearable data for a month with on-demand generation"""
    if month < 1 or month > 8:
        raise HTTPException(status_code=400, detail="Month must be between 1 and 8")
    
    try:
        # Generate month on-demand if needed (includes CSV generation)
        dynamic_generator.generate_month_on_demand(month)
        
        # Load wearable data
        wearable_file = f"data/wearables/2025-{month:02d}.csv"
        
        if not os.path.exists(wearable_file):
            raise HTTPException(status_code=404, detail=f"Wearable data not found for month {month}")
        
        df = pd.read_csv(wearable_file)
        data = df.to_dict('records')
        
        return {
            "success": True,
            "month": month,
            "data": data,
            "summary": {
                "avg_hrv": df['hrv_ms'].mean(),
                "avg_rhr": df['rhr_bpm'].mean(),
                "avg_steps": df['steps'].mean(),
                "avg_sleep_latency": df['sleep_latency_min'].mean(),
                "travel_days": len(df[df['travel_week'] == 1])
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading wearable data: {str(e)}")

@app.get("/generate_all_chats_up_to/{target_month}")
async def generate_all_chats_up_to(target_month: int):
    """Generate chats for all months up to target month (cumulative context)"""
    if target_month < 1 or target_month > 8:
        raise HTTPException(status_code=400, detail="Month must be between 1 and 8")
    
    try:
        generated_chats = {}
        
        for month in range(1, target_month + 1):
            # Ensure month data exists (generates on-demand)
            monthly_data = dynamic_generator.generate_month_on_demand(month)
            
            # Generate chats for all weeks in this month
            month_chats = {}
            for week in range(1, 5):  # 4 weeks per month
                try:
                    # Get week boundaries
                    week_boundaries = orchestrator._get_week_boundaries(month, 2025)
                    if week <= len(week_boundaries):
                        start_date, end_date = week_boundaries[week - 1]
                        
                        # Generate chat using all previous context
                        chat_text = orchestrator.generate_week(
                            month=month,
                            week=week,
                            yaml_state=monthly_data,
                            start_date=start_date,
                            end_date=end_date
                        )
                        
                        month_chats[f"week_{week}"] = {
                            "chat": chat_text,
                            "start_date": start_date,
                            "end_date": end_date
                        }
                except Exception as e:
                    print(f"Warning: Could not generate week {week} for month {month}: {e}")
            
            generated_chats[f"month_{month}"] = month_chats
        
        return {
            "success": True,
            "target_month": target_month,
            "generated_months": list(range(1, target_month + 1)),
            "total_weeks_generated": sum(len(chats) for chats in generated_chats.values()),
            "chats": generated_chats,
            "message": f"Generated all chats for months 1-{target_month} with cumulative context"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating cumulative chats: {str(e)}")

@app.get("/get_dashboard_data", response_model=DashboardDataResponse)
async def get_dashboard_data():
    """Get aggregated data for dashboard charts with on-demand generation"""
    try:
        # Collect data from all available months (generate on-demand)
        hba1c_trend = []
        hrv_trend = []
        adherence_trend = []
        sleep_latency_trend = []
        migraine_frequency = []
        key_events = []
        
        member_name = "Ananya Mehta"
        
        for month in range(1, 9):
            # Generate month data on-demand if needed
            try:
                monthly_data = dynamic_generator.generate_month_on_demand(month)
                summary = monthly_data
                
                # HbA1c trend (only when tested)
                if summary.get('diagnostic_tests_this_month', {}).get('HbA1c'):
                    hba1c_trend.append({
                        "month": month,
                        "period": summary.get("period", f"Month {month}"),
                        "value": summary['diagnostic_tests_this_month']['HbA1c']
                    })
                
                # HRV trend
                if summary.get('key_metrics', {}).get('HRV_median'):
                    hrv_trend.append({
                        "month": month,
                        "period": summary.get("period", f"Month {month}"),
                        "value": summary['key_metrics']['HRV_median']
                    })
                
                # Adherence trend
                if summary.get('adherence_pct'):
                    adherence_trend.append({
                        "month": month,
                        "period": summary.get("period", f"Month {month}"),
                        "value": summary['adherence_pct']
                    })
                
                # Sleep latency trend
                if summary.get('key_metrics', {}).get('sleep_latency'):
                    sleep_latency_trend.append({
                        "month": month,
                        "period": summary.get("period", f"Month {month}"),
                        "value": summary['key_metrics']['sleep_latency']
                    })
                
                # Key events
                events = summary.get('events', [])
                for event in events:
                    key_events.append({
                        "month": month,
                        "period": summary.get("period", f"Month {month}"),
                        "event": event
                    })
                
                member_name = summary.get('persona', {}).get('name', member_name)
            
            except Exception as e:
                print(f"Warning: Could not load/generate month {month}: {e}")
                continue
        
        # Mock migraine frequency data (would be extracted from chats in real implementation)
        for month in range(1, 9):
            migraine_frequency.append({
                "month": month,
                "period": f"Month {month}",
                "value": max(1, 4 - month * 0.3)  # Decreasing trend
            })
        
        return DashboardDataResponse(
            success=True,
            member_name=member_name,
            hba1c_trend=hba1c_trend,
            hrv_trend=hrv_trend,
            adherence_trend=adherence_trend,
            sleep_latency_trend=sleep_latency_trend,
            migraine_frequency=migraine_frequency,
            key_events=key_events
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading dashboard data: {str(e)}")

# Utility endpoints
@app.get("/list_available_data")
async def list_available_data():
    """List all available data files"""
    try:
        available_data = {
            "monthly_summaries": [],
            "chat_files": [],
            "wearable_files": []
        }
        
        # Check monthly summaries
        months_dir = "data/months"
        if os.path.exists(months_dir):
            for file in os.listdir(months_dir):
                if file.endswith('_summary.yaml'):
                    available_data["monthly_summaries"].append(file)
        
        # Check chat files
        outputs_dir = "outputs"
        if os.path.exists(outputs_dir):
            for file in os.listdir(outputs_dir):
                if file.endswith('.txt'):
                    available_data["chat_files"].append(file)
        
        # Check wearable files
        wearables_dir = "data/wearables"
        if os.path.exists(wearables_dir):
            for file in os.listdir(wearables_dir):
                if file.endswith('.csv'):
                    available_data["wearable_files"].append(file)
        
        return {
            "success": True,
            "available_data": available_data
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing data: {str(e)}")

@app.post("/generate_month_on_demand", response_model=MonthGenerationResponse)
async def generate_month_on_demand(month: int = Query(..., ge=1, le=8, description="Month number (1-8)")):
    """Generate a specific month on-demand with all previous context"""
    if month < 1 or month > 8:
        raise HTTPException(status_code=400, detail="Month must be between 1 and 8")
    
    try:
        # Check if month already exists
        was_generated = not dynamic_generator.month_exists(month)
        
        # Generate month (will create if needed, load if exists)
        monthly_data = dynamic_generator.generate_month_on_demand(month)
        
        return MonthGenerationResponse(
            success=True,
            month=month,
            generated=was_generated,
            summary=monthly_data,
            message=f"Month {month} {'generated' if was_generated else 'loaded'} successfully"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating month {month}: {str(e)}")

class ChatAnalysisRequest(BaseModel):
    chat_content: str
    month: int
    week: int

@app.post("/analyze_chat", response_model=ChatAnalysisResponse)
async def analyze_chat(request: ChatAnalysisRequest):
    """Analyze why a specific chat was generated with real LLM explanation"""
    try:
        # Validate month and week
        if not (1 <= request.month <= 8):
            raise HTTPException(status_code=400, detail="Month must be between 1 and 8")
        if not (1 <= request.week <= 4):
            raise HTTPException(status_code=400, detail="Week must be between 1 and 4")
            
        # Call the real ChatAnalyzer
        analysis = chat_analyzer.analyze_chat_decision(
            request.chat_content, 
            request.month, 
            request.week
        )
        
        return ChatAnalysisResponse(
            success=True,
            analysis=analysis,
            chat_metadata={
                'month': request.month,
                'week': request.week,
                'message_count': len(request.chat_content.split('\n')),
                'analyzed_at': datetime.now().isoformat()
            }
        )
        
    except Exception as e:
        logger.error(f"Chat analysis failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@app.post("/analyze_chat_new", response_model=ChatAnalysisResponse)
async def analyze_chat_new(request: ChatAnalysisRequest):
    """Analyze why a specific chat was generated with LLM explanation"""
    try:
        # Validate month and week
        if not (1 <= request.month <= 8):
            raise HTTPException(status_code=400, detail="Month must be between 1 and 8")
        if not (1 <= request.week <= 4):
            raise HTTPException(status_code=400, detail="Week must be between 1 and 4")
            
        # For now, return a simple mock analysis to test the endpoint
        mock_analysis = {
            'chat_metadata': {
                'month': request.month,
                'week': request.week,
                'analyzed_at': datetime.now().isoformat()
            },
            'analysis_sections': {
                'decision_rationale': f"Test analysis for Month {request.month}, Week {request.week} chat",
                'data_influences': "Mock data influences section",
                'singapore_context': "Mock Singapore context section",
                'constraint_compliance': "Mock constraint compliance section",
                'progression_logic': "Mock progression logic section",
                'realism_factors': "Mock realism factors section"
            },
            'summary': f"Test analysis for Month {request.month}, Week {request.week}"
        }
        
        return ChatAnalysisResponse(
            success=True,
            analysis=mock_analysis,
            chat_metadata={
                "month": request.month,
                "week": request.week,
                "analyzed_at": datetime.now().isoformat()
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing chat: {str(e)}")

@app.get("/get_chat_analysis/{month}/{week}")
async def get_stored_chat_analysis(month: int, week: int):
    """Get previously stored chat analysis"""
    if month < 1 or month > 8:
        raise HTTPException(status_code=400, detail="Month must be between 1 and 8")
    if week < 1 or week > 4:
        raise HTTPException(status_code=400, detail="Week must be between 1 and 4")
    
    try:
        analysis = chat_analyzer.get_stored_analysis(month, week)
        
        if analysis is None:
            raise HTTPException(status_code=404, detail=f"No analysis found for Month {month}, Week {week}")
        
        return {
            "success": True,
            "month": month,
            "week": week,
            "analysis": analysis
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving analysis: {str(e)}")

@app.get("/list_available_months")
async def list_available_months():
    """List all months that are currently available (generated or hardcoded)"""
    try:
        available_months = dynamic_generator.get_all_available_months()
        
        return {
            "success": True,
            "available_months": available_months,
            "total_available": len(available_months),
            "message": f"{len(available_months)} months available"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing months: {str(e)}")

@app.post("/reset_to_month1")
async def reset_to_month1():
    """Reset system back to only Month 1 (hardcoded baseline) - clears all generated months"""
    try:
        # Clean up all generated months (keep only Month 1)
        dynamic_generator.cleanup_future_months(2)
        
        # Clean up generated chat analyses
        analyses_dir = "data/analyses"
        if os.path.exists(analyses_dir):
            import shutil
            shutil.rmtree(analyses_dir)
            os.makedirs(analyses_dir, exist_ok=True)
        
        # Clean up any generated chat files
        outputs_dir = "outputs"
        if os.path.exists(outputs_dir):
            for file in os.listdir(outputs_dir):
                if file.startswith('m0') and file.endswith('.txt'):
                    file_path = os.path.join(outputs_dir, file)
                    # Keep month 1 files, remove others
                    if not file.startswith('m01_'):
                        os.remove(file_path)
        
        available_months = dynamic_generator.get_all_available_months()
        
        return {
            "success": True,
            "message": "System reset to Month 1 baseline",
            "available_months": available_months,
            "reset_actions": [
                "Removed generated months 2-8",
                "Cleared chat analyses", 
                "Removed generated chat files",
                "Preserved Month 1 hardcoded baseline"
            ]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error resetting system: {str(e)}")

@app.post("/initialize_sample_data")
async def initialize_sample_data():
    """Initialize sample data for demonstration (generates Month 1 only)"""
    try:
        # Generate just Month 1 for demo
        result = orchestrator.generate_month(1)
        
        return {
            "success": True,
            "message": "Sample data initialized for Month 1",
            "generated_files": {
                "chat_file": result['chat_file'],
                "state_file": result['state_file'],
                "wearable_file": result['wearable_file']
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error initializing sample data: {str(e)}")

# Internal Metrics Endpoints
@app.get("/get_internal_metrics", response_model=InternalMetricsResponse)
async def get_internal_metrics():
    """Get comprehensive internal metrics data for dashboard"""
    try:
        # Get provider utilization report
        provider_report = internal_metrics.get_provider_utilization_report()
        
        # Load monthly metrics for all months
        monthly_metrics = []
        cost_trends = []
        hours_trends = []
        utilization_trends = []
        
        # Only load metrics for months that actually exist
        from src.dynamic_month_generator import DynamicMonthGenerator
        dynamic_generator = DynamicMonthGenerator()
        available_months = dynamic_generator.get_all_available_months()
        
        for month in available_months:
            metrics = internal_metrics.load_monthly_metrics(month)
            if metrics:
                monthly_metrics.append(metrics.dict())
                
                # Add to trend data
                cost_trends.append({
                    "month": month,
                    "period": metrics.period,
                    "value": sum(metrics.cost_breakdown.values())
                })
                
                hours_trends.append({
                    "month": month,
                    "period": metrics.period,
                    "value": metrics.total_provider_hours
                })
                
                utilization_trends.append({
                    "month": month,
                    "period": metrics.period,
                    "value": metrics.utilization_rate
                })
            else:
                # Generate metrics on-demand for months that exist but don't have metrics yet
                month_file = f"data/months/m{month:02d}_summary.yaml"
                if os.path.exists(month_file):
                    from src.models import load_yaml_file
                    month_data = load_yaml_file(month_file)
                    dynamic_generator._generate_internal_metrics_for_month(month, month_data)
                    
                    # Now load the generated metrics
                    metrics = internal_metrics.load_monthly_metrics(month)
                    if metrics:
                        monthly_metrics.append(metrics.dict())
                        
                        cost_trends.append({
                            "month": month,
                            "period": metrics.period,
                            "value": sum(metrics.cost_breakdown.values())
                        })
                        
                        hours_trends.append({
                            "month": month,
                            "period": metrics.period,
                            "value": metrics.total_provider_hours
                        })
                        
                        utilization_trends.append({
                            "month": month,
                            "period": metrics.period,
                            "value": metrics.utilization_rate
                        })
        
        return InternalMetricsResponse(
            success=True,
            monthly_metrics=monthly_metrics,
            provider_utilization=provider_report,
            cost_trends=cost_trends,
            hours_trends=hours_trends,
            utilization_trends=utilization_trends
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting internal metrics: {str(e)}")

@app.get("/get_provider_metrics/{month}")
async def get_provider_metrics_for_month(month: int):
    """Get detailed provider metrics for a specific month"""
    if month < 1 or month > 8:
        raise HTTPException(status_code=400, detail="Month must be between 1 and 8")
    
    try:
        metrics = internal_metrics.load_monthly_metrics(month)
        if not metrics:
            # Generate sample metrics if none exist
            metrics = internal_metrics.calculate_monthly_summary(month, f"Month {month}")
            internal_metrics.save_monthly_metrics(metrics)
        
        return {
            "success": True,
            "month": month,
            "metrics": metrics.dict()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting provider metrics: {str(e)}")

@app.post("/track_consultation")
async def track_consultation(
    provider_name: str,
    provider_role: str,
    duration_minutes: float,
    consultation_type: str,
    month: int,
    week: Optional[int] = None
):
    """Track a consultation or extended interaction"""
    try:
        interaction = internal_metrics.track_consultation(
            provider_name=provider_name,
            provider_role=provider_role,
            duration_minutes=duration_minutes,
            consultation_type=consultation_type,
            month=month,
            week=week
        )
        
        internal_metrics.save_interaction(interaction)
        
        return {
            "success": True,
            "message": f"Consultation tracked for {provider_name}",
            "interaction_id": f"{provider_name}_{interaction.timestamp.isoformat()}"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error tracking consultation: {str(e)}")

@app.get("/get_cost_analysis")
async def get_cost_analysis():
    """Get detailed cost analysis across all months"""
    try:
        provider_report = internal_metrics.get_provider_utilization_report()
        
        # Calculate cost per member
        total_cost = provider_report["total_cost"]
        total_hours = provider_report["total_hours"]
        
        # Cost breakdown by provider role
        role_costs = {}
        role_hours = {}
        
        for provider_name, data in provider_report["providers"].items():
            # Map provider to role (simplified)
            role_mapping = {
                "Dr. Warren": "Medical",
                "Advik": "Performance", 
                "Carla": "Nutrition",
                "Rachel": "Physio",
                "Ruby": "Concierge",
                "Neel": "Lead Concierge"
            }
            
            role = role_mapping.get(provider_name, "Unknown")
            
            if role not in role_costs:
                role_costs[role] = 0
                role_hours[role] = 0
            
            role_costs[role] += data["cost"]
            role_hours[role] += data["hours"]
        
        # Calculate average cost per hour by role
        avg_cost_per_hour = {}
        for role in role_costs:
            if role_hours[role] > 0:
                avg_cost_per_hour[role] = role_costs[role] / role_hours[role]
            else:
                avg_cost_per_hour[role] = 0
        
        return {
            "success": True,
            "total_cost": total_cost,
            "total_hours": total_hours,
            "cost_per_hour": total_cost / total_hours if total_hours > 0 else 0,
            "cost_by_role": role_costs,
            "hours_by_role": role_hours,
            "avg_cost_per_hour_by_role": avg_cost_per_hour,
            "cost_per_member": total_cost,  # Single member for now
            "utilization_rate": provider_report["average_utilization"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating cost analysis: {str(e)}")

# Configuration endpoints
@app.get("/config")
async def get_config():
    """Get API configuration and status"""
    return {
        "success": True,
        "config": {
            "data_dir": "data",
            "prompts_dir": "prompts",
            "outputs_dir": "outputs",
            "supported_months": list(range(1, 9)),
            "supported_weeks": list(range(1, 5))
        },
        "status": {
            "orchestrator_initialized": orchestrator is not None,
            "persona_loaded": bool(orchestrator.persona),
            "prompts_loaded": len(orchestrator.prompts),
            "few_shots_loaded": bool(orchestrator.few_shots)
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
