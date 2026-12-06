import ToolToggles from "@/components/ToolToggles";
import type { ToolInfo } from "@/lib/api";

type Props = {
  open: boolean;
  onClose: () => void;
  userName: string;
  onUserNameChange: (name: string) => void;
  tools: ToolInfo[];
  enabledTools: string[];
  onToggleTool: (name: string) => void;
};

export default function SettingsDrawer(props: Props) {
  if (!props.open) return null;

  return (
    <div className="fixed inset-0 z-40 flex justify-end">
      <div className="absolute inset-0 bg-ink/30" onClick={props.onClose} />
      <aside className="relative z-50 flex h-full w-full max-w-sm flex-col gap-8 overflow-y-auto bg-cream p-6 shadow-xl">
        <div className="flex items-center justify-between">
          <h2 className="font-display text-xl font-semibold text-forest">Settings</h2>
          <button onClick={props.onClose} aria-label="Close settings" className="rounded-full px-3 py-1 text-muted hover:bg-sand">
            ✕
          </button>
        </div>

        <section>
          <label htmlFor="name" className="mb-1 block text-xs font-semibold uppercase tracking-wide text-muted">
            Your name
          </label>
          <input
            id="name"
            value={props.userName}
            maxLength={50}
            onChange={(e) => props.onUserNameChange(e.target.value)}
            className="w-full rounded-xl border border-sand bg-white px-3 py-2 text-sm text-ink focus:border-forest focus:outline-none"
          />
          <p className="mt-1 text-xs text-muted">
            Your saved preferences (budget, areas) are linked to this name. Changing it starts a new chat.
          </p>
        </section>

        <section>
          <h3 className="text-xs font-semibold uppercase tracking-wide text-muted">Agent tools · advanced</h3>
          <p className="mb-4 mt-1 text-xs text-muted">Switch a tool off to see how the agent works without it.</p>
          <ToolToggles tools={props.tools} enabled={props.enabledTools} onToggle={props.onToggleTool} />
        </section>
      </aside>
    </div>
  );
}
