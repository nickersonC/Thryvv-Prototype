import { useState, useEffect } from "react";
import { Card, Text, Stack, Group, Box } from "@mantine/core";
import { DonutChart } from "@mantine/charts";

const COLOURS = ['#6dcdb3', '#a78ac9', '#f3a161', '#e76e51', '#457b9d', '#d1d1d1'];

const TEMP_DATA = [
                    {name: "Mental Health", value: 50},
                    {name: "Sleep", value: 50},
                    {name: "Stress", value: 18},
                    {name: "Exercise", value: 14},
                    {name: "Nutrition", value: 12},
                    ]

export default function PieChartCard({
    title = 'Topic Interest Snapshot',
    subtitle = 'Aggregated from Community, AI Chat, Consultations, and Courses',
    timeframe = 'day'
 }) {

    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchData = async () => {
            try {
                // TODO: Fetch data from database based on timeframe

                // Temporary data
                setTimeout(() => {
                    const total = TEMP_DATA.reduce((sum, item) => sum + item.value, 0);
                    const processedData = TEMP_DATA.map((item, index) => ({
                        ...item,
                        value: item.value,
                        percentage: Math.round((item.value/total*100)),
                        color: COLOURS[index % COLOURS.length]
                    }));
                    setData(processedData)
                    setLoading(false);
                }, 100);

            } catch (error) {
                console.error('Error fetching piechart data:', error);
                setData(null);
                setLoading(false);
            }
        };
    fetchData();
    }, [timeframe]);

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
            <Group>
            {!loading && data && (
                <DonutChart
                    data={data}
                    withTooltip
                    tooltipDataSource="segment"
                    size={180}
                    innerRadius={25}
                    thickness={35}
                />
            )}
            {!loading && data && (
                <Stack spacing={8}>
                    {data.map((item) => (
                        <Group key={item.name} spacing={8} noWrap>
                            <Box
                                style={{
                                    width: 12,
                                    height: 12,
                                    borderRadius: '50%',
                                    backgroundColor: item.color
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