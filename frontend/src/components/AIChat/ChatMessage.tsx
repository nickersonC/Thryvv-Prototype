import type { ChatMessage as ChatMessageType } from "../../types/aiChat";

type ChatMessageProps = {
  message: ChatMessageType;
  isActive: boolean;
  onSelect: () => void;
};

export default function ChatMessage({
  message,
  isActive,
  onSelect,
}: ChatMessageProps) {
  const isUser = message.role === "user";
  const hasSections = !isUser && message.sections && message.sections.length > 0;

  return (
    <div
      className={`ai-chat__message ai-chat__message--${message.role}${
        isActive ? " ai-chat__message--active" : ""
      }`}
    >
      {!isUser && (
        <div className="ai-chat__avatar ai-chat__avatar--assistant">
          <svg
            width="16"
            height="16"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
          >
            <path d="M12 3v18M3 12h18M5.6 5.6l12.8 12.8M18.4 5.6 5.6 18.4" />
          </svg>
        </div>
      )}

      <div className={`ai-chat__bubble ai-chat__bubble--${message.role}`}>
        <p className="ai-chat__bubble-text">{message.text}</p>

        {hasSections && (
          <button
            type="button"
            className="ai-chat__view-insights-link"
            onClick={onSelect}
          >
            {isActive ? "Viewing insights" : "View insights"}
            <span aria-hidden="true"> →</span>
          </button>
        )}
      </div>
    </div>
  );
}
