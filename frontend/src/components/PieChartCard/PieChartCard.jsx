import { useState, useEffect } from "react";
import { Card, Text, Stack, Group, Box } from "@mantine/core";
import { DonutChart } from "@mantine/charts";
import { getDataByTimeframe } from "../../services/api";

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
    timeframe = 'day',
    endpoint = 'topics',
    size = 260,
    thickness = 45,
    segments = 8
 }) {

    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchData = async () => {
            try {
                setLoading(true);
                // using temp data instead for showing off frontend
                const backendData = TEMP_DATA;
                // const backendData = await getDataByTimeframe(endpoint, timeframe);
                const sortedData = backendData.sort((a, b) => b.value - a.value);
                const total = sortedData.reduce((sum, item) => sum + item.value, 0);
                const shownSliceSegment = sortedData.slice(0, segments-1);
                const otherSliceSegment = sortedData.slice(segments-1);
                let shownSliceData = [...shownSliceSegment];
                if (otherSliceSegment.length > 0){
                    const otherTotal = otherSliceSegment.reduce(
                        (sum, item) => sum + item.value,
                        0
                    );
                    shownSliceData.push({
                        name: "Other",
                        value: otherTotal
                    });
                }
                const processedData = shownSliceData.map((item, index) => ({
                    ...item,
                    value: item.value,
                    percentage: total > 0 ? Math.round((item.value/total*100)) : 0,
                    color: COLOURS[index % COLOURS.length]
                }));
                setData(processedData)
                setLoading(false);

            } catch (error) {
                console.error('Error fetching piechart data:', error);
                setData(null);
                setLoading(false);
            }
        };
    fetchData();
    }, [endpoint, timeframe]);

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
            {!loading && data && (
                <DonutChart
                    data={data}
                    withTooltip
                    tooltipDataSource="segment"
                    size={size}
                    thickness={thickness}
                />
            )}
            {!loading && data && (
                <Stack spacing={8}>
                    {data.map((item) => (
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