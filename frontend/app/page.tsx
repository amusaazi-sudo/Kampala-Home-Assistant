"use client";

import { useEffect, useRef, useState } from "react";

import ChatInput from "@/components/ChatInput";
import Header from "@/components/Header";
import MessageBubble from "@/components/MessageBubble";
import SettingsDrawer from "@/components/SettingsDrawer";
import TypingIndicator from "@/components/TypingIndicator";
import WelcomeScreen from "@/components/WelcomeScreen";
import { fetchTools, sendMessage, type ChatMessage, type ToolInfo } from "@/lib/api";

export default function Home() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [tools, setTools] = useState<ToolInfo[]>([]);
  const [enabledTools, setEnabledTools] = useState<string[]>([]);
  const [userId, setUserId] = useState("guest");
  const [threadId, setThreadId] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [serverError, setServerError] = useState<string | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  // Load the tool list once, and switch every tool on by default.
  useEffect(() => {
    fetchTools()
      .then((list) => {
        setTools(list);
        setEnabledTools(list.map((tool) => tool.name));
      })
      .catch(() => setServerError("Can't reach the server. Is the backend running on port 8000?"));
  }, []);

  // Keep the newest message in view.
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  function toggleTool(name: string) {
    setEnabledTools((prev) => (prev.includes(name) ? prev.filter((n) => n !== name) : [...prev, name]));
  }

  function startNewChat() {
    setThreadId(null);
    setMessages([]);
  }

  function changeUser(name: string) {
    setUserId(name);
    startNewChat();
  }

  async function handleSend(text: string) {
    if (loading) return;
    setMessages((prev) => [...prev, { role: "user", content: text }]);
    setLoading(true);
    try {
      const data = await sendMessage({
        message: text,
        userId: userId.trim() || "guest",
        threadId,
        enabledTools: tools.length > 0 ? enabledTools : undefined,
      });
      setThreadId(data.thread_id);
      setMessages((prev) => [
        ...prev,
        { role: "agent", content: data.reply, toolCalls: data.tool_calls, blocked: data.blocked },
      ]);
    } catch (error) {
      const message =
        error instanceof TypeError ? "Can't reach the server. Is the backend running?" : (error as Error).message;
      setMessages((prev) => [...prev, { role: "agent", content: message, error: true }]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex h-screen flex-col bg-cream">
      <Header userName={userId.trim() || "guest"} onNewChat={startNewChat} onOpenSettings={() => setSettingsOpen(true)} />
      {serverError && <div className="bg-red-50 px-4 py-2 text-center text-sm text-red-700">{serverError}</div>}

      <main className="flex-1 overflow-y-auto">
        <div className="mx-auto max-w-4xl space-y-6 px-4 py-6">
          {messages.length === 0 ? (
            <WelcomeScreen onPick={handleSend} />
          ) : (
            messages.map((message, i) => <MessageBubble key={i} message={message} />)
          )}
          {loading && <TypingIndicator />}
          <div ref={bottomRef} />
        </div>
      </main>

      <ChatInput onSend={handleSend} disabled={loading} />

      <SettingsDrawer
        open={settingsOpen}
        onClose={() => setSettingsOpen(false)}
        userName={userId}
        onUserNameChange={changeUser}
        tools={tools}
        enabledTools={enabledTools}
        onToggleTool={toggleTool}
      />
    </div>
  );
}
