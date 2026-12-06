import ReactMarkdown from "react-markdown";

import type { ChatMessage } from "@/lib/api";
import { TOOL_LABELS } from "@/lib/toolLabels";

function agentStyle(message: ChatMessage): string {
  if (message.error) return "border-red-200 bg-red-50 text-red-700";
  if (message.blocked) return "border-terracotta/30 bg-terracotta-light text-terracotta";
  return "border-sand bg-white text-ink";
}

type Props = { message: ChatMessage };

export default function MessageBubble({ message }: Props) {
  if (message.role === "user") {
    return (
      <div className="flex justify-end">
        <p className="max-w-[80%] whitespace-pre-wrap rounded-2xl rounded-br-md bg-forest px-4 py-3 text-sm text-cream">
          {message.content}
        </p>
      </div>
    );
  }

  return (
    <div className="flex gap-3">
      <div className="mt-1 flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-sage-light text-sm">🏠</div>
      <div className="min-w-0 flex-1 space-y-3">
        {message.toolCalls && message.toolCalls.length > 0 && (
          <div className="flex flex-wrap gap-1.5">
            {message.toolCalls.map((call, i) => (
              <span key={i} title={JSON.stringify(call.args)} className="rounded-full bg-sand px-2.5 py-0.5 text-xs text-muted">
                ✓ {TOOL_LABELS[call.name]?.activity ?? call.name}
              </span>
            ))}
          </div>
        )}

        <div className={`w-fit max-w-[90%] rounded-2xl rounded-tl-md border px-4 py-3 text-sm leading-relaxed [&_ol]:list-decimal [&_ol]:pl-5 [&_p+p]:mt-2 [&_strong]:font-semibold [&_ul]:list-disc [&_ul]:pl-5 ${agentStyle(message)}`}>
          <ReactMarkdown>{message.content}</ReactMarkdown>
        </div>
      </div>
    </div>
  );
}
