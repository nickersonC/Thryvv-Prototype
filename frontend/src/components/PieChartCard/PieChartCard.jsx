import { useMemo } from "react";
import { Card, Text, Stack, Group, Box } from "@mantine/core";
import { DonutChart } from "@mantine/charts";

const COLOURS = ['#6dcdb3', '#a78ac9', '#8a86e1', '#f3a161', '#e76e51', '#e65889', '#457b9d', '#d1d1d1'];

const TEMP_DATA = [ {name: "Deadlines", value: 2},
                    {name: "Insomnia", value: 2},
                    {name: "Therapy", value: 7},
                    {name: "Hygiene", value: 10},
                    {name: "Mental Health", value: 25},
                    {name: "Sleep", value: 25},
                    {name: "Stress", value: 18},
                    {name: "Exercise", value: 14},
                    {name: "Nutrition", value: 12},
                    ]

export default function PieChartCard({
    title = 'Topic Interest Snapshot',
    subtitle = 'Aggregated from Community, AI Chat, Consultations, and Courses',
    data = [],
    size = 260,
    thickness = 45,
    segments = 8,
    loading = false,
 }) {

    const processedData = useMemo(() => {
        if (!data.length) return [];

        const sortedData = [...data].sort((a,b) => b.value - a.value);
        const total = sortedData.reduce((sum, item) => sum + item.value, 0);

        const shownSliceSegment = sortedData.slice(0, segments-1);
        const otherSliceSegment = sortedData.slice(segments-1);

        let shownSliceData = [...shownSliceSegment];

        if (otherSliceSegment.length > 0){
            const otherTotal = otherSliceSegment.reduce(
                (sum,item) => sum + item.value, 0
            );

            shownSliceData.push({
                name: "Other",
                value: otherTotal
            });
        }

        return shownSliceData.map((item,index) => ({
            ...item,
            percentage: total > 0
                ? Math.round(item.value / total * 100)
                : 0,
            color: COLOURS[index % COLOURS.length]
        }));

    }, [data, segments]);

    return (
        <Card
        withBorder
        padding="lg"
        radius="md"
        className="pie-chart-card"
        shadow="xs"
        >
            <Stack gap="xs" mb="md">
                {title && (
                    <Text fw={600} size="md">
                        {title}
                    </Text>
                )}
                    <Text fw={300} size="sm" c="dimmed">
                        {subtitle}
                    </Text>
            </Stack>
            <Group wrap="nowrap">
            {!loading && data.length && (
                <DonutChart
                    data={processedData}
                    withTooltip
                    tooltipDataSource="segment"
                    size={size}
                    thickness={thickness}
                />
            )}
            {!loading && data.length && (
                <Stack spacing={8}>
                    {processedData.map((item) => (
                        <Group key={item.name} spacing={8} wrap="nowrap" align="center">
                            <Box
                                style={{
                                    width: 12,
                                    height: 12,
                                    borderRadius: '50%',
                                    backgroundColor: item.color,
                                    flexShrink: 0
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
};