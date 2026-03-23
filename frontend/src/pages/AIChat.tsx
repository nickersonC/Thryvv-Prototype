import React, { useState } from "react";
import {
  fetchAIInsights,
  type AIInsightsResponse,
  type InsightSection,
} from "../services/api/aiInsights.api";

const SparkleIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    <path d="M12 3v18M3 12h18M5.6 5.6l12.8 12.8M18.4 5.6 5.6 18.4" />
  </svg>
);

const BrainIcon = () => (
  <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="var(--color-text-tertiary)" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
    <path d="M12 2a7 7 0 0 0-7 7c0 2.5 1.5 4.5 3 6v3h8v-3c1.5-1.5 3-3.5 3-6a7 7 0 0 0-7-7Z" />
    <path d="M9 18h6M10 22h4" />
  </svg>
);

const SectionCard = ({ section }: { section: InsightSection }) => (
  <div className="ai-insights__section">
    <div className="ai-insights__section-header">
      <span className={`ai-insights__status-dot ai-insights__status-dot--${section.status}`} />
      <h3 className="ai-insights__section-title">{section.title}</h3>
    </div>

    <p className="ai-insights__label">Key Insights</p>
    <ul className="ai-insights__list ai-insights__list--insights">
      {section.insights.map((item, i) => (
        <li key={i}>{item}</li>
      ))}
    </ul>

    <hr className="ai-insights__divider" />

    <p className="ai-insights__label">Recommendations</p>
    <ul className="ai-insights__list ai-insights__list--recs">
      {section.recommendations.map((item, i) => (
        <li key={i}>{item}</li>
      ))}
    </ul>
  </div>
);

export default function AIChat() {
  const [data, setData] = useState<AIInsightsResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleGenerate = async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await fetchAIInsights();
      setData(result);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : "Something went wrong";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page-container">
      <section className="page-title-section">
        <h2 className="page-title">AI Insights</h2>
        <p style={{ color: "var(--color-text-tertiary)", fontSize: "14px", margin: "4px 0 0" }}>
          AI-powered analysis of anonymised organisational wellbeing data
        </p>
      </section>

      <div className="ai-insights__actions">
        <button
          className="ai-insights__generate-btn"
          onClick={handleGenerate}
          disabled={loading}
        >
          <SparkleIcon />
          {loading ? "Analysing..." : data ? "Regenerate Insights" : "Generate Insights"}
        </button>
      </div>

      {error && <div className="ai-insights__error">{error}</div>}

      {loading && (
        <div className="ai-insights__loading">
          <div className="ai-insights__spinner" />
          <span className="ai-insights__loading-text">
            Gathering anonymised data and generating insights...
          </span>
        </div>
      )}

      {!loading && !data && !error && (
        <div className="ai-insights__empty">
          <div className="ai-insights__empty-icon">
            <BrainIcon />
          </div>
          <h3 className="ai-insights__empty-title">No insights generated yet</h3>
          <p className="ai-insights__empty-desc">
            Click the button above to analyse the last 90 days of anonymised
            wellbeing data across your organisation.
          </p>
        </div>
      )}

      {!loading && data && (
        <>
          <div className="ai-insights__summary">{data.summary}</div>

          <div className="ai-insights__sections">
            {data.sections.map((section, i) => (
              <SectionCard key={i} section={section} />
            ))}
          </div>
        </>
      )}
    </div>
  );
}
