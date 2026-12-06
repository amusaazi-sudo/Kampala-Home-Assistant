export default function TypingIndicator() {
  return (
    <div className="flex items-center gap-3 text-sm text-muted">
      <div className="flex h-8 w-8 items-center justify-center rounded-full bg-sage-light">🏠</div>
      <div className="flex gap-1">
        <span className="h-2 w-2 animate-bounce rounded-full bg-sage [animation-delay:-0.3s]" />
        <span className="h-2 w-2 animate-bounce rounded-full bg-sage [animation-delay:-0.15s]" />
        <span className="h-2 w-2 animate-bounce rounded-full bg-sage" />
      </div>
      <span className="italic">Searching… map lookups can take a few seconds</span>
    </div>
  );
}
