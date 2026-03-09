import { useMemo } from "react";
import { Card, Text, Stack, Group, Box } from "@mantine/core";
import { DonutChart } from "@mantine/charts";
import "../../styles/index.css";
import { PieSlice } from "../../types/piechart";

const COLOURS = [
  "#6dcdb3",
  "#a78ac9",
  "#8a86e1",
  "#f3a161",
  "#e76e51",
  "#e65889",
  "#457b9d",
  "#d1d1d1",
];

type ProcessedPieSlice = PieSlice & {
  percentage: number;
  color: string;
};

type PieChartCardProps = {
  title?: string;
  subtitle?: string;
  data?: PieSlice[];
  size?: number;
  thickness?: number;
  segments?: number;
  loading?: boolean;
};

export default function PieChartCard({
  title = "Topic Interest Snapshot",
  subtitle = "Aggregated from Community, Consultations, and Courses",
  data = [],
  size = 260,
  thickness = 45,
  segments = 8,
  loading = false,
}: PieChartCardProps) {
  const processedData = useMemo<ProcessedPieSlice[]>(() => {
    if (!data.length) return [];

    const sortedData = [...data].sort((a, b) => b.value - a.value);
    const total = sortedData.reduce((sum, item) => sum + item.value, 0);

    const shownSliceSegment = sortedData.slice(0, segments - 1);
    const otherSliceSegment = sortedData.slice(segments - 1);

    const shownSliceData: PieSlice[] = [...shownSliceSegment];

    if (otherSliceSegment.length > 0) {
      const otherTotal = otherSliceSegment.reduce(
        (sum, item) => sum + item.value,
        0,
      );
      shownSliceData.push({
        name: "Other",
        value: otherTotal,
      });
    }

    return shownSliceData.map((item, index) => ({
      ...item,
      percentage: total > 0 ? Math.round((item.value / total) * 100) : 0,
      color: COLOURS[index % COLOURS.length],
    }));
  }, [data, segments]);

  const hasData = data.length > 0;

  return (
    <Card
      withBorder
      padding="lg"
      radius="md"
      className="chart-card"
      shadow="xs"
    >
      <div className="card-header">
        <h2 className="card-title">{title}</h2>
        <p className="card-subtitle">{subtitle}</p>
      </div>

      {!loading && !hasData && (
        <Box style={{ position: "relative", width: size, height: size }}>
          <svg
            width={size}
            height={size}
            viewBox={`0 0 ${size} ${size}`}
            style={{ display: "block" }}
          >
            <circle
              cx={size / 2}
              cy={size / 2}
              r={(size - thickness) / 2}
              fill="none"
              stroke="#e9ecef"
              strokeWidth={thickness}
            />
          </svg>
          <Box
            style={{
              position: "absolute",
              inset: 0,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <Text size="sm" c="dimmed">
              No data
            </Text>
          </Box>
        </Box>
      )}

      <Group wrap="nowrap">
        {!loading && hasData && (
          <DonutChart
            data={processedData}
            withTooltip
            tooltipDataSource="segment"
            size={size}
            thickness={thickness}
          />
        )}
        {!loading && hasData && (
          <Stack gap={8}>
            {processedData.map((item) => (
              <Group key={item.name} gap={8} wrap="nowrap" align="center">
                <Box
                  style={{
                    width: 12,
                    height: 12,
                    borderRadius: "50%",
                    backgroundColor: item.color,
                    flexShrink: 0,
                  }}
                />
                <Text c="dimmed" style={{ flexGrow: 1 }}>
                  {item.name}
                </Text>
                <Text fw={500} ta="right">
                  {item.percentage}%
                </Text>
              </Group>
            ))}
          </Stack>
        )}
      </Group>
    </Card>
  );
}
