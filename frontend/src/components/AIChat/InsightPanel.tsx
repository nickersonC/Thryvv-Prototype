import type { InsightSection } from "../../services/api/aiInsights.api";
import SectionCard from "./SectionCard";

type InsightPanelProps = {
  sections: InsightSection[];
  summary: string;
  visible: boolean;
  onClose: () => void;
};

export default function InsightPanel({
  sections,
  summary,
  visible,
  onClose,
}: InsightPanelProps) {
  return (
    <div
      className={`ai-chat__panel-right${
        visible ? " ai-chat__panel-right--open" : ""
      }`}
    >
      <div className="ai-chat__panel-header">
        <h3 className="ai-chat__panel-title">Insights</h3>
        <button
          type="button"
          className="ai-chat__panel-close"
          onClick={onClose}
          aria-label="Close insights panel"
        >
          <svg
            width="18"
            height="18"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
          >
            <path d="M18 6 6 18M6 6l12 12" />
          </svg>
        </button>
      </div>

      {summary && (
        <div className="ai-insights__summary">{summary}</div>
      )}

      <div className="ai-chat__panel-sections">
        {sections.map((section, i) => (
          <SectionCard key={i} section={section} />
        ))}
      </div>
    </div>
  );
}
