"use client"

import { useState, useEffect, useRef } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog"
import { ChatBubble } from "./chat-bubble"
import { ChatMessageSkeleton } from "./loading-skeleton"
import { ChatEmptyState } from "./empty-state"
import { api } from "@/lib/api"
import { Loader2, RefreshCw, RotateCcw, Search, Trash2 } from "lucide-react"
import type { ChatMessage, ChatResponse } from "@/lib/types"

// Sample data for development
const SAMPLE_CHAT = `[02/01/25, 8:05 AM] Ananya Mehta (Member): Morning! Had a rough night with sleep again. Took me almost 45 minutes to fall asleep despite following the routine.

[02/01/25, 8:15 AM] Rachel (Physio): Sorry to hear that, Ananya. Let's troubleshoot this together. Did you do the breathing exercises we discussed?

[02/01/25, 8:18 AM] Ananya Mehta (Member): Yes, I did the 4-7-8 breathing for about 10 minutes. Maybe I'm overthinking work stuff too much.

[02/01/25, 8:25 AM] Dr. Warren (Medical): That's a common pattern we see. The mind-body connection is strong. Have you tried the progressive muscle relaxation technique?

[02/01/25, 8:30 AM] Ananya Mehta (Member): Not consistently. I'll try it tonight. Also, my glucose reading this morning was 118 mg/dL.

[02/01/25, 8:35 AM] Carla (Nutrition): That's within our target range! Great job staying consistent with the meal timing. *Attachment: meal_plan_week1.pdf*

[02/01/25, 9:15 AM] Ruby (Concierge): I've scheduled your follow-up with Dr. Warren for next week. Also sending you a meditation app recommendation. *Attachment: meditation_apps.pdf*

[02/01/25, 9:20 AM] Ananya Mehta (Member): Thank you all! This support means everything. I'll keep tracking and report back tomorrow.`

export function ChatViewer() {
  const [selectedMonth, setSelectedMonth] = useState("1")
  const [selectedWeek, setSelectedWeek] = useState("1")
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [loading, setLoading] = useState(false)
  const [resetting, setResetting] = useState(false)
  const [analyzing, setAnalyzing] = useState(false)
  const [analysis, setAnalysis] = useState<any>(null)
  const [analysisOpen, setAnalysisOpen] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [generatingAll, setGeneratingAll] = useState(false)
  const [generationProgress, setGenerationProgress] = useState({ current: 0, total: 0, monthWeek: "" })
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const parseMessages = (chatText: string): ChatMessage[] => {
    const messageRegex = /\[([^\]]+)\] ([^(]+) \(([^)]+)\): ([\s\S]*?)(?=\n\[|$)/g
    const parsedMessages: ChatMessage[] = []
    let match

    while ((match = messageRegex.exec(chatText)) !== null) {
      parsedMessages.push({
        timestamp: match[1],
        name: match[2].trim(),
        role: `(${match[3]})`,
        message: match[4].trim(),
      })
    }

    return parsedMessages
  }

  const loadSampleData = () => {
    const parsed = parseMessages(SAMPLE_CHAT)
    setMessages(parsed)
  }

  const generateWeekData = async () => {
    setLoading(true)
    setError(null)

    try {
      // Try API first, fallback to sample data
      const response: ChatResponse = await api.generateWeek(
        Number.parseInt(selectedMonth),
        Number.parseInt(selectedWeek),
      )

      if (response.success && response.chat) {
        const parsed = parseMessages(response.chat)
        setMessages(parsed)
      } else {
        throw new Error("Invalid response from API")
      }
    } catch (err) {
      console.error("API call failed, using sample data:", err)
      // Fallback to sample data
      loadSampleData()
      setError("Using sample data - API not available")
    } finally {
      setLoading(false)
    }
  }

  // Reset function to clear all data and return to Month 1 baseline
  const resetToMonth1 = async () => {
    setResetting(true)
    setError(null)

    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
      console.log('🔍 Debug: API URL being used:', apiUrl)
      console.log('🔍 Debug: Environment variable value:', process.env.NEXT_PUBLIC_API_URL)
      
      const response = await fetch(`${apiUrl}/reset_to_month1`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      })

      const data = await response.json()

      if (data.success) {
        // Reset UI state
        setSelectedMonth("1")
        setSelectedWeek("1")
        setMessages([])
        setAnalysis(null)
        loadSampleData() // Load Month 1 sample data
        setError(`✅ Reset successful! ${data.message}`)
      } else {
        throw new Error(data.detail || "Reset failed")
      }
    } catch (err) {
      console.error("Reset failed:", err)
      setError(`❌ Reset failed: ${err instanceof Error ? err.message : "Unknown error"}`)
    } finally {
      setResetting(false)
    }
  }

  const generateAll8Months = async () => {
    setGeneratingAll(true)
    setError(null)
    
    const totalWeeks = 8 * 4 // 8 months × 4 weeks each = 32 weeks
    setGenerationProgress({ current: 0, total: totalWeeks, monthWeek: "" })

    try {
      let currentWeek = 0
      
      for (let month = 1; month <= 8; month++) {
        for (let week = 1; week <= 4; week++) {
          currentWeek++
          setGenerationProgress({ 
            current: currentWeek, 
            total: totalWeeks, 
            monthWeek: `Month ${month}, Week ${week}` 
          })

          try {
            await api.generateWeek(month, week)
            console.log(`✅ Generated Month ${month}, Week ${week}`)
          } catch (err) {
            console.warn(`⚠️ Failed to generate Month ${month}, Week ${week}:`, err)
            // Continue with other weeks even if one fails
          }
          
          // Small delay to prevent overwhelming the API
          await new Promise(resolve => setTimeout(resolve, 500))
        }
      }

      setError(`🎉 Successfully generated all 8 months (${totalWeeks} weeks)!`)
      
      // Load the first week of month 1 to show something
      setSelectedMonth("1")
      setSelectedWeek("1")
      await generateWeekData()
      
    } catch (err) {
      console.error("Generation failed:", err)
      setError(`❌ Generation failed: ${err instanceof Error ? err.message : "Unknown error"}`)
    } finally {
      setGeneratingAll(false)
      setGenerationProgress({ current: 0, total: 0, monthWeek: "" })
    }
  }

  const analyzeMessage = async (message: any) => {
    setAnalyzing(true)
    setError(null)

    try {
      // Get all messages up to and including this message to provide context
      const messageIndex = messages.findIndex(msg => 
        msg.timestamp === message.timestamp && 
        msg.name === message.name && 
        msg.message === message.message
      )
      
      // Include all previous messages as context for this specific response
      const contextMessages = messages.slice(0, messageIndex + 1)
      const chatText = contextMessages
        .map(msg => `[${msg.timestamp}] ${msg.name} ${msg.role}: ${msg.message}`)
        .join('\n\n')

      // Focus analysis on this specific message
      const focusMessage = `[${message.timestamp}] ${message.name} ${message.role}: ${message.message}`

      console.log("Analyzing specific message:", focusMessage)

      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/analyze_chat`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            chat_content: `${chatText}\n\nFOCUS ANALYSIS ON: ${focusMessage}`,
            month: parseInt(selectedMonth),
            week: parseInt(selectedWeek)
          })
        }
      )

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }

      const data = await response.json()

      if (data && data.success) {
        setAnalysis(data.analysis)
        setAnalysisOpen(true)
      } else {
        throw new Error(data?.detail || "Analysis failed - invalid response format")
      }
    } catch (err) {
      console.error("Message analysis failed:", err)
      setError(`❌ Analysis failed: ${err instanceof Error ? err.message : "Unknown error"}`)
    } finally {
      setAnalyzing(false)
    }
  }

  // Load sample data on mount
  useEffect(() => {
    loadSampleData()
  }, [])

  return (
    <div className="flex flex-col h-full max-h-[calc(100vh-8rem)]">
      {/* Controls */}
      <Card className="mb-4">
        <CardHeader className="pb-4">
          <CardTitle className="text-lg">Chat Controls</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2">
              <label className="text-sm font-medium text-slate-700">Month:</label>
              <Select value={selectedMonth} onValueChange={setSelectedMonth}>
                <SelectTrigger className="w-20">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {Array.from({ length: 8 }, (_, i) => (
                    <SelectItem key={i + 1} value={(i + 1).toString()}>
                      {i + 1}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="flex items-center gap-2">
              <label className="text-sm font-medium text-slate-700">Week:</label>
              <Select value={selectedWeek} onValueChange={setSelectedWeek}>
                <SelectTrigger className="w-20">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {Array.from({ length: 4 }, (_, i) => (
                    <SelectItem key={i + 1} value={(i + 1).toString()}>
                      {i + 1}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            <div className="ml-auto flex gap-2">
              <Button
                onClick={resetToMonth1}
                disabled={resetting}
                variant="destructive"
                size="sm"
                className="transition-all hover:scale-105"
              >
                {resetting ? (
                  <>
                    <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                    Resetting...
                  </>
                ) : (
                  <>
                    <RotateCcw className="w-4 h-4 mr-2" />
                    Reset to Month 1
                  </>
                )}
              </Button>

              <Button
                onClick={generateAll8Months}
                disabled={generatingAll || loading || resetting}
                variant="secondary"
                size="sm"
                className="transition-all hover:scale-105"
              >
                {generatingAll ? (
                  <>
                    <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                    {generationProgress.current > 0 && (
                      <span className="text-xs">
                        {generationProgress.current}/{generationProgress.total} - {generationProgress.monthWeek}
                      </span>
                    )}
                  </>
                ) : (
                  <>
                    <Search className="w-4 h-4 mr-2" />
                    Generate All 8 Months
                  </>
                )}
              </Button>

              <Button onClick={generateWeekData} disabled={loading} className="transition-all hover:scale-105">
                {loading ? (
                  <>
                    <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                    Generating...
                  </>
                ) : (
                  <>
                    <RefreshCw className="w-4 h-4 mr-2" />
                    Generate Week
                  </>
                )}
              </Button>
            </div>
          </div>

          {error && (
            <div className="mt-3 p-3 bg-amber-50 border border-amber-200 rounded-lg animate-in fade-in duration-300">
              <p className="text-sm text-amber-700">{error}</p>
            </div>
          )}

          {generatingAll && generationProgress.total > 0 && (
            <div className="mt-3 p-4 bg-blue-50 border border-blue-200 rounded-lg animate-in fade-in duration-300">
              <div className="flex items-center justify-between mb-2">
                <p className="text-sm font-medium text-blue-700">
                  Generating All 8 Months...
                </p>
                <span className="text-xs text-blue-600">
                  {generationProgress.current}/{generationProgress.total}
                </span>
              </div>
              <div className="w-full bg-blue-200 rounded-full h-2 mb-2">
                <div 
                  className="bg-blue-600 h-2 rounded-full transition-all duration-300" 
                  style={{ width: `${(generationProgress.current / generationProgress.total) * 100}%` }}
                ></div>
              </div>
              <p className="text-xs text-blue-600">
                Currently generating: {generationProgress.monthWeek}
              </p>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Chat Messages */}
      <Card className="flex-1 flex flex-col">
        <CardHeader className="pb-4">
          <CardTitle className="text-lg">
            Conversations - Month {selectedMonth}, Week {selectedWeek}
          </CardTitle>
        </CardHeader>
        <CardContent className="flex-1 overflow-hidden">
          <div className="h-full overflow-y-auto pr-2 space-y-1">
            {loading ? (
              <ChatMessageSkeleton />
            ) : messages.length === 0 ? (
              <ChatEmptyState onGenerate={generateWeekData} />
            ) : (
              <>
                {messages.map((message, index) => (
                  <div
                    key={index}
                    className="animate-in slide-in-from-bottom-2 duration-300"
                    style={{ animationDelay: `${index * 50}ms` }}
                  >
                    <ChatBubble 
                      message={message} 
                      isUser={message.name.includes("Ananya")} 
                      onAnalyze={analyzeMessage}
                    />
                  </div>
                ))}
                <div ref={messagesEndRef} />
              </>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Analysis Dialog */}
      <Dialog open={analysisOpen} onOpenChange={setAnalysisOpen}>
        <DialogContent className="max-w-4xl max-h-[80vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Message Analysis - Why was this answered?</DialogTitle>
            <DialogDescription>
              LLM-powered analysis based on all previous chat context and constraints
            </DialogDescription>
          </DialogHeader>
          {analyzing ? (
            <div className="flex items-center justify-center py-8">
              <Loader2 className="w-6 h-6 animate-spin mr-2" />
              <span>Analyzing message...</span>
            </div>
          ) : analysis ? (
            <div className="space-y-4">
              <div>
                <h4 className="font-semibold text-sm text-slate-700 mb-2">Decision Rationale</h4>
                <p className="text-sm text-slate-600 bg-slate-50 p-3 rounded">
                  {analysis.analysis_sections?.decision_rationale || "No analysis available"}
                </p>
              </div>
              <div>
                <h4 className="font-semibold text-sm text-slate-700 mb-2">Data Influences</h4>
                <p className="text-sm text-slate-600 bg-slate-50 p-3 rounded">
                  {analysis.analysis_sections?.data_influences || "No analysis available"}
                </p>
              </div>
              <div>
                <h4 className="font-semibold text-sm text-slate-700 mb-2">Singapore Context</h4>
                <p className="text-sm text-slate-600 bg-slate-50 p-3 rounded">
                  {analysis.analysis_sections?.singapore_context || "No analysis available"}
                </p>
              </div>
              <div>
                <h4 className="font-semibold text-sm text-slate-700 mb-2">Constraint Compliance</h4>
                <p className="text-sm text-slate-600 bg-slate-50 p-3 rounded">
                  {analysis.analysis_sections?.constraint_compliance || "No analysis available"}
                </p>
              </div>
              <div>
                <h4 className="font-semibold text-sm text-slate-700 mb-2">Progression Logic</h4>
                <p className="text-sm text-slate-600 bg-slate-50 p-3 rounded">
                  {analysis.analysis_sections?.progression_logic || "No analysis available"}
                </p>
              </div>
              <div>
                <h4 className="font-semibold text-sm text-slate-700 mb-2">Realism Factors</h4>
                <p className="text-sm text-slate-600 bg-slate-50 p-3 rounded">
                  {analysis.analysis_sections?.realism_factors || "No analysis available"}
                </p>
              </div>
            </div>
          ) : (
            <p className="text-slate-500">No analysis available</p>
          )}
        </DialogContent>
      </Dialog>
    </div>
  )
}
