import { GUIDED_PROMPTS } from "../../types/aiChat";

type PromptChipsProps = {
  onSelect: (promptType: string, label: string) => void;
  disabled: boolean;
};

export default function PromptChips({ onSelect, disabled }: PromptChipsProps) {
  return (
    <div className="ai-chat__prompt-chips">
      {GUIDED_PROMPTS.map((p) => (
        <button
          key={p.key}
          type="button"
          className="ai-chat__chip"
          disabled={disabled}
          onClick={() => onSelect(p.promptType, p.label)}
        >
          {p.label}
        </button>
      ))}
    </div>
  );
}
