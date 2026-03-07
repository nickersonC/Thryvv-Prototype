import { useState, useEffect } from "react";
import { Card, Text, Group, Loader } from "@mantine/core";
import "../../App.css";
import uparrow from "../../assets/vectors/uparrow.svg";
import downarrow from "../../assets/vectors/downarrow.svg";
import pie from "../../assets/vectors/pie.svg";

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
                
                // Get auth token from localStorage
                const token = localStorage.getItem('authToken');
                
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
                    <img src={pie} alt="Pie Chart" />
                </div>

                {/* Numbers */}
                <div>
                    <Text size="xs" c="dimmed" fw={600} lh={1} tt="uppercase">
                        {title}
                    </Text>

                    <Text size="28px" fw={700} mt={12} c="#1a3e1a">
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
                        <img
                            src={isPositive ? uparrow : downarrow}
                            alt={isPositive ? 'Increase' : 'Decrease'}
                            className="aggregate-stats-arrow"
                        />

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