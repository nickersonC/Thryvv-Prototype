import { useState, useEffect } from "react";
import { Card, Text, Stack, Group } from "@mantine/core";
import { DonutChart } from "@mantine/charts";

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
                    setData([
                            {name: "Mental Health", value: 34},
                            {name: "Sleep", value: 22},
                            {name: "Stress", value: 18},
                            {name: "Exercise", value: 14},
                            {name: "Nutrition", value: 12},
                        ]);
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
            <Stack gap="xs">
                {title && (
                    <Text fw={600} size="sm" tt="uppercase" c="bold">
                        {title}
                    </Text>
                )}
                    <Text fw={300} size="sm" c="dimmed">
                        {subtitle}
                    </Text>
            </Stack>
            {!loading && data && (
                <DonutChart
                    data={data}
                    withTooltip
                    size={180}
                    innerRadius={25}
                />
            )}
        </Card>
    );
};