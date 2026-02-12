import Card from 'react-bootstrap/Card';
import { PieChart, Pie, Tooltip, Cell, ResponsiveContainer } from 'recharts';

const COLORS = [
    "#ff0000",
    "#ff8400",
    "#fff200",
    "#047000",
    "#1f009c",
    "#a200ff",
    "#ff00bb"
];

export const PieChartCard = ({ chart }) => {
    if (!chart || !chart.data || !chart.data.length ) return null;
    const { title, data } = chart;
    return (
        <Card className="pie-chart-card">
            <Card.Body style={{ padding: "1rem", display: "flex", flexDirection: "column" }}>
                {title && (
                    <div style={{ fontWeight: "bold", marginBottom: "0.75rem", fontSize: "1rem", textAlign: "center"}}>
                        {title}
                    </div>
                )}
                <div style={{ width: "100%", height: 200 }}>
                    <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                            <Pie
                                data={data}
                                dataKey="value"
                                nameKey="name"
                                outerRadius="80%"
                                paddingAngle={2}
                            >
                                {data.map((_, index) => (
                                    <Cell
                                        key={index}
                                        fill={COLORS[index % COLORS.length]}
                                    />
                                ))}
                            </Pie>
                            <Tooltip />
                        </PieChart>
                    </ResponsiveContainer>
                </div>
            </Card.Body>
        </Card>
    );
};