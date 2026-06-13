import re
from typing import List, Dict, Any, Tuple
from datetime import datetime, timedelta

class QualityController:
    """Quality control and validation for generated chats"""
    
    def __init__(self):
        # WhatsApp format regex
        self.format_regex = re.compile(
            r'^\[\d{2}\/\d{2}\/\d{2}, \d{1,2}:\d{2} (AM|PM)\] .+ \(.+\): .+$'
        )
        
        # Team member roles
        self.team_roles = {
            'Ruby': 'Concierge',
            'Dr. Warren': 'Medical', 
            'Advik': 'Performance',
            'Carla': 'Nutrition',
            'Rachel': 'Physio',
            'Neel': 'Lead Concierge'
        }
        
        # Data reference keywords
        self.data_keywords = [
            'HbA1c', 'HRV', 'median', 'sleep latency', 'RHR', 'steps',
            'adherence', '%', 'mg', 'ms', 'bpm', 'min', 'Zone 2', 'intervals'
        ]
        
        # Logistics keywords
        self.logistics_keywords = [
            'travel', 'trip', 'schedule', 'reschedule', 'appointment',
            'attachment', 'PDF', 'send', 'upload', 'download', 'book', 'confirm'
        ]
    
    def validate_format(self, chat_text: str) -> Tuple[bool, float, List[str]]:
        """Validate WhatsApp message format"""
        lines = chat_text.strip().split('\n')
        valid_lines = []
        invalid_lines = []
        
        for i, line in enumerate(lines):
            if line.strip():  # Skip empty lines
                if self.format_regex.match(line.strip()):
                    valid_lines.append(line)
                else:
                    invalid_lines.append(f"Line {i+1}: {line}")
        
        total_lines = len(valid_lines) + len(invalid_lines)
        pass_rate = len(valid_lines) / total_lines if total_lines > 0 else 0.0
        
        return pass_rate >= 0.95, pass_rate * 100, invalid_lines
    
    def count_member_initiated(self, chat_text: str, member_name: str = "Ananya Mehta") -> int:
        """Count messages initiated by the member"""
        lines = chat_text.strip().split('\n')
        member_count = 0
        
        for line in lines:
            if member_name in line and '(Member)' in line:
                member_count += 1
                
        return member_count
    
    def check_data_references(self, chat_text: str, yaml_state: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Check for explicit references to prior data/metrics"""
        references_found = []
        
        # Check for general data keywords
        for keyword in self.data_keywords:
            if keyword.lower() in chat_text.lower():
                references_found.append(keyword)
        
        # Check for specific metrics from YAML
        if 'key_metrics' in yaml_state:
            metrics = yaml_state['key_metrics']
            for metric, value in metrics.items():
                if value is not None and str(value) in chat_text:
                    references_found.append(f"{metric}: {value}")
        
        # Check for adherence percentage
        if 'adherence_pct' in yaml_state:
            adherence = yaml_state['adherence_pct']
            if str(adherence) in chat_text or f"{adherence}%" in chat_text:
                references_found.append(f"adherence: {adherence}%")
        
        return len(references_found) > 0, references_found
    
    def check_logistics_thread(self, chat_text: str) -> Tuple[bool, List[str]]:
        """Check for logistics/scheduling/attachment threads"""
        logistics_found = []
        
        for keyword in self.logistics_keywords:
            if keyword.lower() in chat_text.lower():
                logistics_found.append(keyword)
        
        return len(logistics_found) > 0, logistics_found
    
    def check_message_length(self, chat_text: str) -> Tuple[bool, List[str]]:
        """Check that messages are 1-3 sentences"""
        lines = chat_text.strip().split('\n')
        long_messages = []
        
        for line in lines:
            if line.strip() and self.format_regex.match(line.strip()):
                # Extract message content after the role
                match = re.search(r'\]: (.+)$', line)
                if match:
                    message_content = match.group(1)
                    # Count sentences (rough approximation)
                    sentence_count = len(re.findall(r'[.!?]+', message_content))
                    if sentence_count > 3:
                        long_messages.append(line)
        
        total_messages = len([line for line in lines if line.strip() and self.format_regex.match(line.strip())])
        pass_rate = (total_messages - len(long_messages)) / total_messages if total_messages > 0 else 1.0
        
        return pass_rate >= 0.9, long_messages
    
    def check_adherence_realism(self, chat_text: str) -> Tuple[bool, List[str]]:
        """Check for realistic adherence patterns (50-60% with reasons)"""
        adherence_indicators = []
        
        # Look for missed sessions with reasons
        miss_patterns = [
            r'missed.*because',
            r'couldn\'t.*due to',
            r'skipped.*work',
            r'travel',
            r'meeting',
            r'migraine',
            r'late night',
            r'family'
        ]
        
        for pattern in miss_patterns:
            if re.search(pattern, chat_text, re.IGNORECASE):
                adherence_indicators.append(pattern)
        
        # Look for adherence percentages in 50-60 range
        adherence_matches = re.findall(r'(\d{2})%', chat_text)
        realistic_adherence = any(50 <= int(match) <= 60 for match in adherence_matches)
        
        if realistic_adherence:
            adherence_indicators.append("realistic adherence percentage")
        
        return len(adherence_indicators) > 0, adherence_indicators
    
    def validate_timestamps(self, chat_text: str, week_start: str, week_end: str) -> Tuple[bool, List[str]]:
        """Validate that timestamps fall within the specified week"""
        lines = chat_text.strip().split('\n')
        invalid_timestamps = []
        
        # Parse week boundaries
        try:
            start_date = datetime.strptime(week_start, '%Y-%m-%d')
            end_date = datetime.strptime(week_end, '%Y-%m-%d')
        except ValueError:
            return False, ["Invalid week start/end dates"]
        
        for line in lines:
            if line.strip() and self.format_regex.match(line.strip()):
                # Extract timestamp
                timestamp_match = re.search(r'\[(\d{2}\/\d{2}\/\d{2}), (\d{1,2}:\d{2} (?:AM|PM))\]', line)
                if timestamp_match:
                    date_str = timestamp_match.group(1)
                    try:
                        # Parse the date (assuming 2025)
                        msg_date = datetime.strptime(f"20{date_str}", '%Y/%m/%d')
                        if not (start_date <= msg_date <= end_date):
                            invalid_timestamps.append(line)
                    except ValueError:
                        invalid_timestamps.append(line)
        
        return len(invalid_timestamps) == 0, invalid_timestamps
    
    def comprehensive_check(self, 
                          chat_text: str, 
                          yaml_state: Dict[str, Any],
                          week_start: str,
                          week_end: str,
                          member_name: str = "Ananya Mehta") -> Dict[str, Any]:
        """Run comprehensive quality checks"""
        
        # Format validation
        format_valid, format_rate, format_issues = self.validate_format(chat_text)
        
        # Member-initiated messages
        member_initiated = self.count_member_initiated(chat_text, member_name)
        
        # Data references
        has_data_refs, data_refs = self.check_data_references(chat_text, yaml_state)
        
        # Logistics thread
        has_logistics, logistics_items = self.check_logistics_thread(chat_text)
        
        # Message length
        length_valid, long_messages = self.check_message_length(chat_text)
        
        # Adherence realism
        adherence_valid, adherence_indicators = self.check_adherence_realism(chat_text)
        
        # Timestamp validation
        timestamp_valid, timestamp_issues = self.validate_timestamps(chat_text, week_start, week_end)
        
        # Count total messages
        total_messages = len([line for line in chat_text.strip().split('\n') 
                            if line.strip() and self.format_regex.match(line.strip())])
        
        return {
            "format_valid": format_valid,
            "format_pass_rate_pct": format_rate,
            "format_issues": format_issues,
            "member_initiated": member_initiated,
            "has_data_references": has_data_refs,
            "data_references": data_refs,
            "has_logistics": has_logistics,
            "logistics_items": logistics_items,
            "length_valid": length_valid,
            "long_messages": long_messages,
            "adherence_valid": adherence_valid,
            "adherence_indicators": adherence_indicators,
            "timestamp_valid": timestamp_valid,
            "timestamp_issues": timestamp_issues,
            "total_messages": total_messages,
            "message_count_valid": 20 <= total_messages <= 30
        }
