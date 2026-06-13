import { cn } from "@/lib/utils"
import { FileText, MoreVertical, Search } from "lucide-react"
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from "@/components/ui/dropdown-menu"
import { Button } from "@/components/ui/button"

interface ChatBubbleProps {
  message: {
    timestamp: string
    name: string
    role: string
    message: string
  }
  isUser: boolean
  onAnalyze?: (message: any) => void
}

export function ChatBubble({ message, isUser, onAnalyze }: ChatBubbleProps) {
  // Parse attachments from message text
  const attachmentRegex = /\*Attachment: ([^*]+)\*/g
  const attachments: string[] = []
  let cleanMessage = message.message

  let match
  while ((match = attachmentRegex.exec(message.message)) !== null) {
    attachments.push(match[1])
    cleanMessage = cleanMessage.replace(match[0], "").trim()
  }

  return (
    <div className={cn("flex w-full mb-4", isUser ? "justify-end" : "justify-start")}>
      <div className={cn("max-w-[70%] space-y-1")}>
        {/* Message header */}
        <div className={cn("text-xs", isUser ? "text-right" : "text-left")}>
          <span className="text-slate-500">{message.timestamp}</span>
          {!isUser && (
            <span className="ml-2 font-medium text-slate-700">
              {message.name} {message.role}
            </span>
          )}
        </div>

        {/* Message bubble */}
        <div className="relative group">
          <div
            className={cn(
              "px-4 py-3 rounded-2xl text-sm leading-relaxed",
              isUser ? "bg-blue-600 text-white rounded-br-md" : "bg-gray-100 text-gray-900 rounded-bl-md",
            )}
          >
            {cleanMessage}
          </div>
          
          {/* Three-dot menu for care team responses only */}
          {!isUser && onAnalyze && (
            <div className="absolute -right-8 top-1/2 transform -translate-y-1/2 opacity-0 group-hover:opacity-100 transition-opacity">
              <DropdownMenu>
                <DropdownMenuTrigger asChild>
                  <Button
                    variant="ghost"
                    size="sm"
                    className="h-8 w-8 p-0 bg-white shadow-sm border hover:bg-gray-50"
                  >
                    <MoreVertical className="h-3 w-3" />
                  </Button>
                </DropdownMenuTrigger>
                <DropdownMenuContent align="start" className="w-56">
                  <DropdownMenuItem 
                    onClick={() => onAnalyze(message)}
                    className="cursor-pointer"
                  >
                    <Search className="mr-2 h-4 w-4" />
                    <span>Why was this answered?</span>
                  </DropdownMenuItem>
                </DropdownMenuContent>
              </DropdownMenu>
            </div>
          )}
        </div>

        {/* Attachments */}
        {attachments.length > 0 && (
          <div className={cn("space-y-2", isUser ? "items-end" : "items-start", "flex flex-col")}>
            {attachments.map((attachment, index) => (
              <button
                key={index}
                className={cn(
                  "flex items-center gap-2 px-3 py-2 rounded-full text-xs font-medium transition-colors",
                  isUser
                    ? "bg-blue-100 text-blue-700 hover:bg-blue-200"
                    : "bg-slate-200 text-slate-700 hover:bg-slate-300",
                )}
              >
                <FileText className="w-3 h-3" />
                {attachment}
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
