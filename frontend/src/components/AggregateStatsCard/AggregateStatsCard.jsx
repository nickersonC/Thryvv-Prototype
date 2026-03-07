import { useState, useEffect } from "react";
import { Card, Text, Group, Loader } from "@mantine/core";
import "./AggregateStatsCard.css";

export default function AggregateStatsCard({
    title = 'ENGAGEMENT RATE',
    timeframe = 'day', // DEFAULT is day, timeframe should be used to calculate the trend of the statistic increase or decrease compared to previous day, month, year
    metric = 'engagement_score'
}) {
    const [data, setData] = useState({
        value: null,
        change: null,
        loading: true,
        error: null
    });

    useEffect(() => {
        const fetchData = async () => {
            try {
                setData(prev => ({ ...prev, loading: true, error: null }));
                
                // Use token generated from selected company on login
                const token = localStorage.getItem('token');
                
                if (!token) {
                    throw new Error('No authentication token found');
                }

                const response = await fetch(
                    `http://localhost:8000/api/aggregate-stats/?timeframe=${timeframe}&metric=${metric}`,
                    {
                        method: 'GET',
                        headers: {
                            'Authorization': `Token ${token}`,
                            'Content-Type': 'application/json',
                        },
                    }
                );

                if (!response.ok) {
                    const errorData = await response.json();
                    throw new Error(errorData.error || 'Failed to fetch data');
                }

                const result = await response.json();
                
                setData({
                    value: result.value,
                    change: result.change,
                    loading: false,
                    error: null
                });
            } catch (error) {
                console.error('Error fetching aggregate stats:', error);
                setData({
                    value: 5,
                    change: 2.3,
                    loading: false,
                    error: error.message
                });
            }
        };

        fetchData();
    }, [timeframe, metric]);

    const isPositive = data.change >= 0;
    const changeColor = isPositive ? '#22c55e' : '#ef4444';

    return (
        <Card
            withBorder
            padding="lg"
            radius="md"
            className="aggregate-stats-card"
            shadow="xs"
        >
            {/* Icon + Content */}
            <Group align="flex-start" gap="md" mb="md">
                {/* Icon box */}
                <div className="aggregate-stats-icon">
                    <svg viewBox="0 0 24 24" fill="white" className="aggregate-stats-svg">
                        <path d="M12 2a10 10 0 1 0 10 10A10.011 10.011 0 0 0 12 2zm1 17.93V20a8 8 0 0 1-7.938-7H5a10 10 0 0 0 8 9.93z" />
                    </svg>
                </div>

                {/* Numbers */}
                <div>
                    <Text size="xs" c="dimmed" fw={600} lh={1} tt="uppercase">
                        {title}
                    </Text>

                    <Text size="32px" fw={700} mt={4} c="#1a3e1a">
                        {data.loading ? <Loader size="sm" /> : `${data.value}%`}
                    </Text>
                </div>
            </Group>

            {/* Change Section */}
            <Group align="center" gap={6} mb="md">
                {data.loading ? (
                    <Text c="dimmed" size="sm">Loading...</Text>
                ) : (
                    <>
                        <svg
                            className="aggregate-stats-arrow"
                            fill="none"
                            viewBox="0 0 24 24"
                            stroke={changeColor}
                            strokeWidth={2.5}
                            style={{
                                transform: isPositive ? 'none' : 'rotate(180deg) scaleX(-1)',
                                transition: 'transform 0.2s'
                            }}
                        >
                            <path strokeLinecap="round" strokeLinejoin="round" d="M13 7l5 5m0 0l-5 5m5-5H6" />
                        </svg>

                        <Text fw={600} className="aggregate-stats-change" style={{ color: changeColor }}>
                            {isPositive ? '+' : ''}{data.change}%
                        </Text>
                    </>
                )}
            </Group>

            {/* View insights, we may want to implement this later depending on figma, o/w remove*/}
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