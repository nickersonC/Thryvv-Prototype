import { Card, Text, Group, Loader } from "@mantine/core";
import "./AggregateStatsCard.css";

/**
 * AggregateStatsCard
 *
 * Display of aggregateStatsByInterval() metrics for a given interval. Shows the metric value,
 * The parent is responsible for calling fetchAggregateStatsByInterval()
 * and passing the result down.
 *
 * Props:
 *   title   {string}       — Label shown above the value.
 *   value   {number|null}  — The metric value to display.
 *   change  {number|null}  — % change vs previous period. null = no comparison data.
 *   loading {boolean}      — Show loading state while parent fetches.
 *   icon    {string}       — Optional image URL. Replaces the default SVG icon when provided.
 */
export default function AggregateStatsCard({
    title = 'ENGAGEMENT RATE',
    value = null,
    change = null,
    loading = false,
    icon = null,
}) {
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
                <div className="aggregate-stats-icon">
                    {icon ? (
                        <img src={icon} alt={title} className="aggregate-stats-svg" />
                    ) : (
                        <svg viewBox="0 0 24 24" fill="white" className="aggregate-stats-svg">
                            <path d="M12 2a10 10 0 1 0 10 10A10.011 10.011 0 0 0 12 2zm1 17.93V20a8 8 0 0 1-7.938-7H5a10 10 0 0 0 8 9.93z" />
                        </svg>
                    )}
                </div>

                <div>
                    <Text size="xs" c="dimmed" fw={600} lh={1} tt="uppercase">
                        {title}
                    </Text>

                    <Text size="32px" fw={700} mt={4} c="#1a3e1a">
                        {loading ? (
                            <Loader size="sm" />
                        ) : value !== null ? (
                            `${value}%`
                        ) : (
                            <Text size="sm" c="dimmed">No data</Text>
                        )}
                    </Text>
                </div>
            </Group>

            {/* Change vs previous period */}
            <Group align="center" gap={6} mb="md">
                {loading ? (
                    <Text c="dimmed" size="sm">Loading...</Text>
                ) : change !== null ? (
                    (() => {
                        const isPositive = change >= 0;
                        const changeColor = isPositive ? '#22c55e' : '#ef4444';
                        return (
                            <>
                                <svg
                                    className="aggregate-stats-arrow"
                                    fill="none"
                                    viewBox="0 0 24 24"
                                    stroke={changeColor}
                                    strokeWidth={2.5}
                                    style={{
                                        transform: isPositive ? 'none' : 'rotate(180deg) scaleX(-1)',
                                        transition: 'transform 0.2s',
                                    }}
                                >
                                    <path strokeLinecap="round" strokeLinejoin="round" d="M13 7l5 5m0 0l-5 5m5-5H6" />
                                </svg>
                                <Text fw={600} className="aggregate-stats-change" style={{ color: changeColor }}>
                                    {isPositive ? '+' : ''}{change}%
                                </Text>
                            </>
                        );
                    })()
                ) : (
                    <Text c="dimmed" size="sm">No comparison data</Text>
                )}
            </Group>

            {/* View insights */}
            <button className="aggregate-stats-link">
                <span>View insights</span>
                <svg width="16" height="16" fill="none" viewBox="0 0 24 24" stroke="#6b7280" strokeWidth="2.2">
                    <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
                </svg>
            </button>
        </Card>
    );
}