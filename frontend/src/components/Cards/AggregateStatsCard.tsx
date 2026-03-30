import { Card, Text, Group, Loader } from "@mantine/core";
import "../../styles/index.css";
import pie from "../../assets/vectors/pie.svg";
import heart from "../../assets/vectors/heart.svg";
import book from "../../assets/vectors/book.svg";
import uparrow from "../../assets/vectors/uparrow.svg";
import downarrow from "../../assets/vectors/downarrow.svg";

const ICONS = {
  pie,
  heart,
  book,
} as const;

type IconName = keyof typeof ICONS;

type AggregateStatsCardProps = {
  title?: string;
  value?: number | null;
  change?: number | null;
  loading?: boolean;
  icon?: string;
  iconBgColour?: string;
  unit?: string;
};

export default function AggregateStatsCard({
  title = "ENGAGEMENT RATE",
  value = null,
  change = null,
  loading = false,
  icon = "pie",
  iconBgColour = "#79E0C8",
  unit = "%",
}: AggregateStatsCardProps) {
  return (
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

          <Text size="32px" fw={700} mt={4} c="#1a3e1a">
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
                  src={isPositive ? uparrow : downarrow}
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

      <button className="aggregate-stats-link">
        <span>View insights</span>
        <svg
          width="16"
          height="16"
          fill="none"
          viewBox="0 0 24 24"
          stroke="#6b7280"
          strokeWidth="2.2"
        >
          <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
        </svg>
      </button>
    </Card>
  );
}
