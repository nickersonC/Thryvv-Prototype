import { Card, Text, Group, Loader } from "@mantine/core";
import { useNavigate } from "react-router-dom";
import "../../styles/index.css";
import { AggregateMetricKey } from "../../types/aggregate";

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
  const navigate = useNavigate();

  const openInsights = () => {
    if (!insightMetricKey) return;
    navigate(`/insights/${insightMetricKey}`);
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
        <Group align="flex-start" gap="md" mb="md">
          <div
            className="aggregate-stats-icon"
            style={{ background: iconBgColour }}
          >
            <img src={ICONS[icon as IconName]} alt={icon} />
          </div>

          <div>
            <Text size="xs" c="dimmed" fw={600} lh={1} tt="uppercase">
              {title}
            </Text>

            <Text component="div" size="32px" fw={700} mt={4} c="#1a3e1a">
              {loading ? (
                <Loader size="sm" />
              ) : value != null ? (
                `${value}${unit}`
              ) : (
                <Text size="sm" c="dimmed">
                  No data
                </Text>
              )}
            </Text>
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
          onClick={openInsights}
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
