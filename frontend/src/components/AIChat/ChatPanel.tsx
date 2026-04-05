import { useEffect, useRef } from "react";
import type { ChatMessage as ChatMessageType } from "../../types/aiChat";
import ChatMessageComponent from "./ChatMessage";
import ChatInput from "./ChatInput";
import PromptChips from "./PromptChips";
import ThinkingIndicator from "./ThinkingIndicator";

type ChatPanelProps = {
  messages: ChatMessageType[];
  isLoading: boolean;
  error: string | null;
  onSendMessage: (text: string, promptType?: string) => void;
  onSelectMessage: (messageId: string) => void;
  activeInsightMessageId: string | null;
};

export default function ChatPanel({
  messages,
  isLoading,
  error,
  onSendMessage,
  onSelectMessage,
  activeInsightMessageId,
}: ChatPanelProps) {
  const scrollRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom on new messages or loading state change.
  useEffect(() => {
    const el = scrollRef.current;
    if (el) el.scrollTop = el.scrollHeight;
  }, [messages.length, isLoading]);

  const handleChipSelect = (promptType: string, label: string) => {
    onSendMessage(label, promptType);
  };

  const handleFreeText = (text: string) => {
    onSendMessage(text, "freeform");
  };

  const isEmpty = messages.length === 0 && !isLoading;

  return (
    <div className="ai-chat__panel-left">
      {isEmpty ? (
        <div className="ai-chat__empty">
          <div className="ai-chat__empty-icon">
            <svg
              width="28"
              height="28"
              viewBox="0 0 24 24"
              fill="none"
              stroke="var(--color-text-tertiary)"
              strokeWidth="1.5"
              strokeLinecap="round"
              strokeLinejoin="round"
            >
              <path d="M12 2a7 7 0 0 0-7 7c0 2.5 1.5 4.5 3 6v3h8v-3c1.5-1.5 3-3.5 3-6a7 7 0 0 0-7-7Z" />
              <path d="M9 18h6M10 22h4" />
            </svg>
          </div>
          <h3 className="ai-chat__empty-title">
            AI Wellness Insights
          </h3>
          <p className="ai-chat__empty-desc">
            Ask a question or choose a guided prompt to analyse the last 90 days
            of anonymised wellbeing data across your organisation.
          </p>
          <PromptChips onSelect={handleChipSelect} disabled={isLoading} />
          <ChatInput onSend={handleFreeText} disabled={isLoading} />
        </div>
      ) : (
        <>
          <div className="ai-chat__messages" ref={scrollRef}>
            {messages.map((msg) => (
              <ChatMessageComponent
                key={msg.id}
                message={msg}
                isActive={msg.id === activeInsightMessageId}
                onSelect={() => onSelectMessage(msg.id)}
              />
            ))}

            {isLoading && (
              <div className="ai-chat__message ai-chat__message--assistant">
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
                <div className="ai-chat__bubble ai-chat__bubble--assistant">
                  <ThinkingIndicator />
                </div>
              </div>
            )}

            {error && (
              <div className="ai-chat__error">{error}</div>
            )}
          </div>

          <div className="ai-chat__bottom">
            <PromptChips onSelect={handleChipSelect} disabled={isLoading} />
            <ChatInput onSend={handleFreeText} disabled={isLoading} />
          </div>
        </>
      )}
    </div>
  );
}
