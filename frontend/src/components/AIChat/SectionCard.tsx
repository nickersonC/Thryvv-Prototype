import type { InsightSection } from "../../services/api/aiInsights.api";

type SectionCardProps = {
  section: InsightSection;
};

export default function SectionCard({ section }: SectionCardProps) {
  return (
    <div className="ai-insights__section">
      <div className="ai-insights__section-header">
        <span
          className={`ai-insights__status-dot ai-insights__status-dot--${section.status}`}
        />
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
}
