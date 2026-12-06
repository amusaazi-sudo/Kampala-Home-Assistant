"use client";

import { useState, type FormEvent } from "react";

type Props = { onSend: (text: string) => void; disabled: boolean };

export default function ChatInput({ onSend, disabled }: Props) {
  const [text, setText] = useState("");

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    const trimmed = text.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed);
    setText("");
  }

  return (
    <div className="border-t border-sand bg-cream px-4 pb-4 pt-3">
      <form onSubmit={handleSubmit} className="mx-auto flex max-w-4xl items-center gap-2 rounded-full border border-sand bg-white p-1.5 pl-5 shadow-sm focus-within:border-forest">
        <input
          value={text}
          onChange={(e) => setText(e.target.value)}
          maxLength={1000}
          disabled={disabled}
          placeholder="Ask about homes, prices or neighbourhoods…"
          className="flex-1 bg-transparent py-2 text-sm text-ink placeholder:text-muted focus:outline-none"
        />
        <button
          type="submit"
          aria-label="Send"
          disabled={disabled || !text.trim()}
          className="flex h-10 w-10 items-center justify-center rounded-full bg-terracotta text-white transition hover:brightness-110 disabled:opacity-40"
        >
          <svg viewBox="0 0 24 24" className="h-4 w-4" fill="none" stroke="currentColor" strokeWidth="2.5" aria-hidden>
            <path d="M5 12h14M13 6l6 6-6 6" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </button>
      </form>
      <p className="mt-2 text-center text-[11px] text-muted">
        Sample listings for demonstration · Affordability figures are estimates, not financial advice
      </p>
    </div>
  );
}
