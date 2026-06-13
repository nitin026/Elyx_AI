# 🧪 API Testing Guide for V0 Dev Team

## 🚀 Backend Status
**✅ READY TO USE**: Your backend is running at `http://localhost:8000`

## 📡 Quick API Test Commands

### 1. Health Check
```bash
curl http://localhost:8000/health
# Expected: {"status":"healthy","timestamp":"2025-XX-XX..."}
```

### 2. Generate Chat (Main Feature)
```bash
curl "http://localhost:8000/generate_week?month=1&week=1"
# Returns: Full JSON with realistic WhatsApp-style conversation
```

### 3. Get Dashboard Data
```bash
curl http://localhost:8000/get_dashboard_data
# Returns: All metrics for charts (HbA1c, HRV, adherence trends)
```

### 4. Get Monthly Summary
```bash
curl http://localhost:8000/get_summary/1
# Returns: YAML summary for timeline cards
```

### 5. Get Wearable Data
```bash
curl http://localhost:8000/get_wearable_data/1
# Returns: CSV data with HRV, sleep, steps for detailed views
```

## 🔧 Frontend Integration Examples

### React Hook for API Calls
```tsx
import { useState, useEffect } from 'react';

const useElyxAPI = () => {
  const API_BASE = 'http://localhost:8000';
  
  const generateWeek = async (month: number, week: number) => {
    const response = await fetch(`${API_BASE}/generate_week?month=${month}&week=${week}`);
    return response.json();
  };
  
  const getDashboard = async () => {
    const response = await fetch(`${API_BASE}/get_dashboard_data`);
    return response.json();
  };
  
  return { generateWeek, getDashboard };
};
```

### Sample Component
```tsx
const ChatViewer = () => {
  const [chat, setChat] = useState('');
  const [loading, setLoading] = useState(false);
  const { generateWeek } = useElyxAPI();
  
  const handleGenerate = async () => {
    setLoading(true);
    try {
      const result = await generateWeek(1, 1);
      setChat(result.chat);
    } catch (error) {
      console.error('Generation failed:', error);
    }
    setLoading(false);
  };
  
  return (
    <div>
      <button onClick={handleGenerate} disabled={loading}>
        {loading ? 'Generating...' : 'Generate Chat'}
      </button>
      <div className="chat-container">
        {chat.split('\n').map((line, idx) => (
          <ChatMessage key={idx} text={line} />
        ))}
      </div>
    </div>
  );
};
```

## 📊 API Response Examples

### Chat Generation Response
```json
{
  "success": true,
  "chat": "[02/01/25, 8:05 AM] Ananya Mehta (Member): Morning! Had a rough night, migraine woke me up...\n[02/01/25, 8:15 AM] Rachel (Physio): Sorry to hear that, Ananya...",
  "critique_report": {
    "score": 8.5,
    "metrics": {
      "member_initiated": 5,
      "data_references": 2
    }
  },
  "week_info": {
    "month": 1,
    "week": 1,
    "start_date": "2025-02-01",
    "end_date": "2025-02-07"
  }
}
```

### Dashboard Data Response
```json
{
  "success": true,
  "member_name": "Ananya Mehta",
  "hba1c_trend": [
    {"month": 1, "period": "Feb 2025", "value": 6.1},
    {"month": 3, "period": "Apr 2025", "value": 5.8}
  ],
  "hrv_trend": [
    {"month": 1, "period": "Feb 2025", "value": 46},
    {"month": 2, "period": "Mar 2025", "value": 48}
  ]
}
```

## 🎨 Message Parsing Helper

```tsx
// Helper to parse WhatsApp format messages
interface ParsedMessage {
  timestamp: string;
  name: string;
  role: string;
  message: string;
  isAttachment: boolean;
}

const parseMessage = (line: string): ParsedMessage | null => {
  const regex = /^\[(\d{2}\/\d{2}\/\d{2}, \d{1,2}:\d{2} (?:AM|PM))\] (.+?) \((.+?)\): (.+)$/;
  const match = line.match(regex);
  
  if (!match) return null;
  
  return {
    timestamp: match[1],
    name: match[2],
    role: match[3],
    message: match[4],
    isAttachment: match[4].includes('*Attachment:')
  };
};

// Usage in component
const ChatBubble = ({ message }: { message: ParsedMessage }) => {
  const isElyx = message.role !== 'Member';
  
  return (
    <div className={`flex ${isElyx ? 'justify-start' : 'justify-end'} mb-4`}>
      <div className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg ${
        isElyx 
          ? 'bg-gray-100 text-gray-900' 
          : 'bg-blue-500 text-white'
      }`}>
        <div className="text-xs opacity-70 mb-1">
          {message.name} • {message.timestamp}
        </div>
        <div>{message.message}</div>
      </div>
    </div>
  );
};
```

## 🔥 Pro Tips for Integration

1. **Start Simple**: Begin with just displaying generated chat
2. **Add Loading States**: API calls take 2-3 seconds
3. **Error Handling**: Network issues happen during demos
4. **Mobile First**: Judges might test on phones
5. **Polish Animations**: Smooth transitions impress judges

## 🚨 Common Issues & Solutions

### CORS Issues
If you get CORS errors, the backend already has CORS enabled. Make sure you're calling the right URL.

### Long Response Times
Chat generation takes 2-3 seconds. Show loading spinners.

### Empty Responses
Check the console for errors. API might be down or URL wrong.

### Message Parsing
Use the provided regex to parse WhatsApp format correctly.

## 📝 Testing Checklist

- [ ] Health endpoint responds
- [ ] Chat generation works
- [ ] Dashboard data loads
- [ ] Messages parse correctly
- [ ] Loading states work
- [ ] Error handling graceful
- [ ] Mobile responsive
- [ ] Smooth animations

## 🎯 Demo Script

For the hackathon demo:

1. **Show Dashboard**: "Here's Ananya's 8-month health journey"
2. **Generate Chat**: "Let's see a realistic conversation from Month 1"
3. **Explain Data**: "Notice how decisions reference actual metrics"
4. **Show Progress**: "HbA1c improved from 6.1% to 5.8%"
5. **Highlight AI**: "All conversations generated by AI using Groq"

Your backend is ready! Build something amazing! 🚀
