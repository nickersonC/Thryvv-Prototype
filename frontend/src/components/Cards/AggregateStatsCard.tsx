import { Card, Text, Group, Loader } from "@mantine/core";
import "../../styles/index.css";
import { AggregateMetricKey } from "../../types/aggregate";
import { useInsightsPopup } from "../../context/InsightsPopup.context";

const ICONS = {
  pie: new URL("../../assets/vectors/pie.svg", import.meta.url).href,
  heart: new URL("../../assets/vectors/heart.svg", import.meta.url).href,
  book: new URL("../../assets/vectors/book.svg", import.meta.url).href,
} as const;

const UP_ARROW_ICON = new URL(
  "../../assets/vectors/uparrow.svg",
  import.meta.url,
).href;
const DOWN_ARROW_ICON = new URL(
  "../../assets/vectors/downarrow.svg",
  import.meta.url,
).href;

type IconName = keyof typeof ICONS;

type AggregateStatsCardProps = {
  title?: string;
  value?: number | null;
  change?: number | null;
  loading?: boolean;
  icon?: string;
  iconBgColour?: string;
  unit?: string;
  insightMetricKey?: AggregateMetricKey;
};

export default function AggregateStatsCard({
  title = "ENGAGEMENT RATE",
  value = null,
  change = null,
  loading = false,
  icon = "pie",
  iconBgColour = "#79E0C8",
  unit = "%",
  insightMetricKey,
}: AggregateStatsCardProps) {
  const { openInsights: openInsightsPopup } = useInsightsPopup();
  const formattedValue =
    value != null
      ? value.toLocaleString(undefined, { maximumFractionDigits: 2 })
      : null;

  const handleOpenInsights = () => {
    if (!insightMetricKey) return;
    openInsightsPopup(insightMetricKey);
  };

  return (
    <>
      <Card
        withBorder
        padding="lg"
        radius="md"
        className="aggregate-stats-card"
        shadow="xs"
      >
        <Group align="flex-start" gap="md" wrap="nowrap" mb="md">
          <div
            className="aggregate-stats-icon"
            style={{ background: iconBgColour }}
          >
            <img src={ICONS[icon as IconName]} alt={icon} />
          </div>

          <div className="aggregate-stats-copy">
            <Text size="xs" c="dimmed" fw={600} lh={1.1} tt="uppercase">
              {title}
            </Text>

            <div className="aggregate-stats-valueRow">
              {loading ? (
                <Loader size="sm" />
              ) : formattedValue != null ? (
                <>
                  <span className="aggregate-stats-value">
                    {formattedValue}
                    {unit ? (
                      <span className="aggregate-stats-unit" aria-hidden="true">
                        {unit}
                      </span>
                    ) : null}
                  </span>
                  <span className="aggregate-stats-srText">
                    {formattedValue}
                    {unit}
                  </span>
                </>
              ) : (
                <Text size="sm" c="dimmed">
                  No data
                </Text>
              )}
            </div>
          </div>
        </Group>

        <Group align="center" gap={6} mb="md">
          {loading ? (
            <Text c="dimmed" size="sm">
              Loading...
            </Text>
          ) : change != null ? (
            (() => {
              const isPositive = change >= 0;
              const changeColor = isPositive ? "#22c55e" : "#ef4444";
              return (
                <>
                  <img
                    src={isPositive ? UP_ARROW_ICON : DOWN_ARROW_ICON}
                    alt={isPositive ? "Increase" : "Decrease"}
                    className="aggregate-stats-arrow"
                  />
                  <Text
                    fw={600}
                    className="aggregate-stats-change"
                    style={{ color: changeColor }}
                  >
                    {isPositive ? "+" : ""}
                    {change}%
                  </Text>
                </>
              );
            })()
          ) : (
            <Text c="dimmed" size="sm">
              No comparison data
            </Text>
          )}
        </Group>

        <button
          className="aggregate-stats-link"
          onClick={handleOpenInsights}
          disabled={!insightMetricKey}
          aria-disabled={!insightMetricKey}
        >
          <span>View insights</span>
          <svg
            width="16"
            height="16"
            fill="none"
            viewBox="0 0 24 24"
            stroke="#6b7280"
            strokeWidth="2.2"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M9 5l7 7-7 7"
            />
          </svg>
        </button>
      </Card>
    </>
  );
}
