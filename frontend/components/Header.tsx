type Props = {
  userName: string;
  onNewChat: () => void;
  onOpenSettings: () => void;
};

export default function Header({ userName, onNewChat, onOpenSettings }: Props) {
  return (
    <header className="flex items-center justify-between border-b border-sand bg-cream px-4 py-3 sm:px-6">
      <div className="flex items-center gap-3">
        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-forest text-cream">
          <svg viewBox="0 0 24 24" className="h-5 w-5" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden>
            <path d="M3 11l9-7 9 7v9a1 1 0 01-1 1h-5v-6H9v6H4a1 1 0 01-1-1z" strokeLinejoin="round" />
          </svg>
        </div>
        <div>
          <h1 className="font-display text-xl font-semibold leading-tight text-forest">Kampala Homes</h1>
          <p className="text-xs text-muted">Your AI property assistant</p>
        </div>
      </div>

      <div className="flex items-center gap-2">
        <span className="hidden text-sm text-muted sm:inline">
          Hi, <strong className="font-medium text-ink">{userName}</strong>
        </span>
        <button
          onClick={onNewChat}
          className="rounded-full border border-sand bg-white px-4 py-2 text-sm text-ink hover:border-sage"
        >
          New chat
        </button>
        <button
          onClick={onOpenSettings}
          className="rounded-full bg-forest px-4 py-2 text-sm text-cream hover:bg-forest-dark"
        >
          Settings
        </button>
      </div>
    </header>
  );
}
