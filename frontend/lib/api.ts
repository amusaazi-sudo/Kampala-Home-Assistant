const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type ToolCall = { name: string; args: Record<string, unknown> };
export type ToolInfo = { name: string; description: string };

export type ChatMessage = {
  role: "user" | "agent";
  content: string;
  toolCalls?: ToolCall[];
  blocked?: boolean;
  error?: boolean;
};

type ChatResponse = {
  reply: string;
  thread_id: string;
  tool_calls: ToolCall[];
  blocked: boolean;
};

export async function fetchTools(): Promise<ToolInfo[]> {
  const res = await fetch(`${API_URL}/tools`);
  if (!res.ok) throw new Error("Could not load the agent's tools.");
  return res.json();
}

export async function sendMessage(params: {
  message: string;
  userId: string;
  threadId: string | null;
  enabledTools?: string[];
}): Promise<ChatResponse> {
  const res = await fetch(`${API_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message: params.message,
      user_id: params.userId,
      thread_id: params.threadId,
      enabled_tools: params.enabledTools,
    }),
  });

  if (res.status === 422) {
    throw new Error("Invalid input. Your name may only use letters, numbers, spaces, - and _.");
  }
  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(typeof body?.detail === "string" ? body.detail : `Request failed (${res.status}).`);
  }
  return res.json();
}
