import type { ToolInfo } from "@/lib/api";
import { TOOL_LABELS } from "@/lib/toolLabels";

type Props = {
  tools: ToolInfo[];
  enabled: string[];
  onToggle: (name: string) => void;
};

export default function ToolToggles({ tools, enabled, onToggle }: Props) {
  return (
    <ul className="space-y-3">
      {tools.map((tool) => {
        const on = enabled.includes(tool.name);
        return (
          <li key={tool.name} className="flex items-start justify-between gap-3">
            <div>
              <p className="text-sm font-medium text-ink">{TOOL_LABELS[tool.name]?.label ?? tool.name}</p>
              <p className="text-xs text-muted">{tool.description}</p>
            </div>
            <button
              type="button"
              role="switch"
              aria-checked={on}
              aria-label={`Toggle ${tool.name}`}
              onClick={() => onToggle(tool.name)}
              className={`relative mt-1 h-6 w-11 shrink-0 rounded-full transition-colors ${on ? "bg-forest" : "bg-sand"}`}
            >
              <span
                className={`absolute top-0.5 h-5 w-5 rounded-full bg-white shadow transition-all ${on ? "left-5" : "left-0.5"}`}
              />
            </button>
          </li>
        );
      })}
    </ul>
  );
}
