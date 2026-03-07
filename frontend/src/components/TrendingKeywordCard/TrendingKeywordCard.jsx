import { useState, useEffect } from "react";
import { Card, Text, Group, Loader } from "@mantine/core";
import "../../App.css";
import uparrow from "../../assets/vectors/uparrow.svg";
import downarrow from "../../assets/vectors/downarrow.svg";

const MockKeywords = [
    { rank: 1, keyword: "Sleep", trend: "up" },
    { rank: 2, keyword: "Connection", trend: "down" },
    { rank: 3, keyword: "Balance", trend: "down" },
    { rank: 4, keyword: "Burnout", trend: "up" },
    { rank: 5, keyword: "Dinner", trend: "up" },
];

function TrendArrow({ direction }) {
    if (direction === "up") {
        return (
            <img src={uparrow} alt="Up Arrow" />
        );
    }
    return (
        <img src={downarrow} alt="Down Arrow" />
    );
}

function KeywordItem({ rank, keyword, trend }) {
    return (
        <div className="keyword-item">
            <div className="keyword-item__badge">{rank}</div>
            <span className="keyword-item__label">{keyword}</span>
            <TrendArrow direction={trend} />
        </div>
    );
}

export default function TrendingKeywordCard({
    title = "Trending Keywords",
    subtitle = "Top 5 keywords from community posts & comments this month",
    timeframe = 'day', // DEFAULT is day, timeframe should be used to calculate the trend of the statistic increase or decrease compared to previous day, month, year
    metric = 'keywords'
}) {
    const [keywords, setKeywords] = useState([]);
    const [loading, setLoading] = useState(true);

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
                setKeywords(result.keywords || MockKeywords);
            } catch (error) {
                console.error('Error fetching aggregate stats:', error);
                setKeywords(MockKeywords);
            } finally { 
                setLoading(false);
            }
        };
        fetchData();
    }, [timeframe, metric]);

    const leftItems = keywords.filter((_, i) => i % 2 === 0 && i < keywords.length - 1);
    const rightItems = keywords.filter((_, i) => i % 2 === 1);
    const lastItem = keywords.length % 2 === 1 ? keywords[keywords.length - 1] : null;

    return (        
       <Card
            withBorder
            padding="lg"
            radius="md"
            className="keywords-card"
            shadow="xs"
        >            
        <div className="keywords-card__header">
                <h2 className="keywords-card__title">{title}</h2>
                <p className="keywords-card__subtitle">{subtitle}</p>
            </div>

            {loading ? (
                <div className="keywords-card__loading">Loading...</div>
            ) : (
                <div className="keywords-card__grid">
                    {leftItems.map((item, i) => (
                        <div key={item.rank} className="keywords-card__row">
                            <KeywordItem {...item} />
                            {rightItems[i] && <KeywordItem {...rightItems[i]} />}
                        </div>
                    ))}
                    {lastItem && (
                        <div className="keywords-card__row keywords-card__row--last">
                            <KeywordItem {...lastItem} />
                            <div className="keyword-item__spacer" />
                        </div>
                    )}
                </div>
            )}
        </Card>
    );
}