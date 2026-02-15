import Login from './components/Login';
import AggregateStatsCard from './components/AggregateStatsCard/AggregateStatsCard';

export default function App() {
  return (
    <div>
      <Login />
      
      {/* Add your card below login */}
      <div style={{ padding: '40px' }}>
        <AggregateStatsCard 
          title="ENGAGEMENT RATE"
          timeframe="day"
          metric="engagement_score"
        />
      </div>
    </div>
  );
}