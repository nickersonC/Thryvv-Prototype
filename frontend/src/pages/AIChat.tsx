import { useReducer, useCallback } from "react";
import { fetchAIInsights } from "../services/api/aiInsights.api";
import type { ChatMessage, ChatState } from "../types/aiChat";
import { ChatPanel, InsightPanel } from "../components/AIChat";

/* ── Reducer ────────────────────────────────────────────────────────────── */

type ChatAction =
  | { type: "ADD_USER_MSG"; text: string }
  | { type: "SET_LOADING"; value: boolean }
  | {
      type: "SET_RESPONSE";
      text: string;
      summary: string;
      sections: ChatMessage["sections"];
    }
  | { type: "SET_ERROR"; error: string }
  | { type: "SET_ACTIVE_INSIGHT"; messageId: string | null };

function chatReducer(state: ChatState, action: ChatAction): ChatState {
  switch (action.type) {
    case "ADD_USER_MSG":
      return {
        ...state,
        error: null,
        messages: [
          ...state.messages,
          {
            id: `usr-${Date.now()}`,
            role: "user",
            text: action.text,
            timestamp: Date.now(),
          },
        ],
      };

    case "SET_LOADING":
      return { ...state, isLoading: action.value };

    case "SET_RESPONSE": {
      const msg: ChatMessage = {
        id: `ast-${Date.now()}`,
        role: "assistant",
        text: action.text,
        summary: action.summary,
        sections: action.sections,
        timestamp: Date.now(),
      };
      return {
        ...state,
        isLoading: false,
        error: null,
        messages: [...state.messages, msg],
        activeInsightMessageId:
          action.sections && action.sections.length > 0
            ? msg.id
            : state.activeInsightMessageId,
      };
    }

    case "SET_ERROR":
      return { ...state, isLoading: false, error: action.error };

    case "SET_ACTIVE_INSIGHT":
      return {
        ...state,
        activeInsightMessageId:
          state.activeInsightMessageId === action.messageId
            ? null
            : action.messageId,
      };

    default:
      return state;
  }
}

const initialState: ChatState = {
  messages: [],
  isLoading: false,
  error: null,
  activeInsightMessageId: null,
};

/* ── Page component ─────────────────────────────────────────────────────── */

export default function AIChat() {
  const [state, dispatch] = useReducer(chatReducer, initialState);

  /* Derive the insight panel content from the active message. */
  const activeMsg = state.messages.find(
    (m) => m.id === state.activeInsightMessageId,
  );
  const panelVisible = !!activeMsg?.sections?.length;

  /* ── Handlers ───────────────────────────────────────────────────────── */

  const handleSendMessage = useCallback(
    async (text: string, promptType?: string) => {
      dispatch({ type: "ADD_USER_MSG", text });
      dispatch({ type: "SET_LOADING", value: true });

      try {
        const result = await fetchAIInsights({
          promptType: promptType ?? "freeform",
          userMessage: text,
        });

        dispatch({
          type: "SET_RESPONSE",
          text: result.text,
          summary: result.summary,
          sections: result.sections,
        });
      } catch (err: unknown) {
        const msg =
          err instanceof Error ? err.message : "Something went wrong";
        dispatch({ type: "SET_ERROR", error: msg });
      }
    },
    [],
  );

  const handleSelectMessage = useCallback((messageId: string) => {
    dispatch({ type: "SET_ACTIVE_INSIGHT", messageId });
  }, []);

  const handleClosePanel = useCallback(() => {
    dispatch({ type: "SET_ACTIVE_INSIGHT", messageId: null });
  }, []);

  /* ── Render ─────────────────────────────────────────────────────────── */

  return (
    <div className="page-container">
      <section className="page-title-section">
        <h2 className="page-title">AI Insights</h2>
      </section>

      <div className="ai-chat">
        <ChatPanel
          messages={state.messages}
          isLoading={state.isLoading}
          error={state.error}
          onSendMessage={handleSendMessage}
          onSelectMessage={handleSelectMessage}
          activeInsightMessageId={state.activeInsightMessageId}
        />

        <InsightPanel
          sections={activeMsg?.sections ?? []}
          summary={activeMsg?.summary ?? ""}
          visible={panelVisible}
          onClose={handleClosePanel}
        />
      </div>
    </div>
  );
}
