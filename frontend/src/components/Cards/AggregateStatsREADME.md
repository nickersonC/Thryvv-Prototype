# AggregateStatsCard — Usage & API Reference

## Component

`AggregateStatsCard` is a pure display component. It owns no fetching logic — the parent fetches the data and passes it down as props.

### Props

| Prop | Type | Default | Description |
|---|---|---|---|
| `title` | `string` | `'ENGAGEMENT RATE'` | Label shown above the value |
| `value` | `number \| null` | `null` | The metric value to display |
| `change` | `number \| null` | `null` | % change vs previous period. `null` shows "No comparison data" |
| `loading` | `boolean` | `false` | Shows a spinner while the parent is fetching |
| `icon` | `string \| null` | `null` | Optional image URL. Replaces the default SVG icon when provided |

### Basic usage

```jsx
<AggregateStatsCard
    title="Engagement Rate"
    value={72.5}
    change={21.4}
    loading={false}
/>
```

### With a custom icon

```jsx
<AggregateStatsCard
    title="Active Users"
    icon="/assets/users-icon.png"
    value={142}
    change={null}
    loading={false}
/>
```

### While fetching

```jsx
<AggregateStatsCard
    title="Overall Mood"
    value={null}
    change={null}
    loading={true}
/>
```

### Value rendering behaviour

| `value` | `change` | What the card shows |
|---|---|---|
| `72.5` | `21.4` | `72.5%` with green `+21.4%` arrow |
| `72.5` | `-5.2` | `72.5%` with red `-5.2%` arrow |
| `72.5` | `null` | `72.5%` with grey "No comparison data" |
| `null` | `null` | "No data" with grey "No comparison data" |

---

## Fetching data — `fetchAggregateStatsByInterval`

Located in `src/services/api.js`.

```js
import { fetchAggregateStatsByInterval } from '../services/api';

const result = await fetchAggregateStatsByInterval(interval, metric);
```

### Parameters

| Parameter | Type | Description |
|---|---|---|
| `interval` | `TimeInterval` | The interval object emitted by `TimeSelectorNav` via `onIntervalChange` |
| `metric` | `string` | Which metric to fetch. See valid values below |

### `TimeInterval` shape (from `TimeSelectorNav`)

```ts
type TimeInterval = {
    granularity: 'week' | 'month' | 'year';
    start: Date;      // inclusive
    end: Date;        // exclusive — the function handles the -1 day conversion internally
    label: string;
    anchorDate: Date;
};
```

### Valid `metric` values

| Value | What it measures | Source table |
|---|---|---|
| `engagement_score` | Average engagement score across all companies | `daily_wellness_metrics` |
| `active_users` | Count of distinct users with any wellness or activity log | `daily_wellness_logs` + `physical_activities` |
| `overall_mood` | Average mood score across all users with a log entry (1–10) | `daily_wellness_logs` |
| `course_completion` | % of enrollments in the period with `status='Completed'` | `user_course_enrollments` |

### Response shape

```ts
{
    value: number | null,       // rounded to 2 decimal places, null if no data
    change: number | null,      // % change vs previous period, null if no baseline
    granularity: string,
    metric: string,
    current_period:  { start: string, end: string },  // YYYY-MM-DD
    previous_period: { start: string, end: string },
}
```

### How the comparison period is calculated

The previous period is automatically derived from `granularity`:

| Granularity | Comparison window |
|---|---|
| `week` | The 7 days immediately before the selected week |
| `month` | The same date range one calendar month earlier |
| `year` | The same date range one calendar year earlier |

### Wiring it up in a parent component

```tsx
import { useState, useEffect } from 'react';
import { fetchAggregateStatsByInterval } from '../services/api';
import AggregateStatsCard from '../components/AggregateStatsCard/AggregateStatsCard';
import TimeSelectorNav from '../components/TimeSelectorNav/TimeSelectorNav';
import type { TimeInterval } from '../components/TimeSelectorNav/types';

export default function Example() {
    const [interval, setInterval] = useState<TimeInterval | null>(null);
    const [data, setData]         = useState({ value: null, change: null, loading: false });

    useEffect(() => {
        if (!interval) return;
        let cancelled = false;

        setData(prev => ({ ...prev, loading: true }));

        fetchAggregateStatsByInterval(interval, 'engagement_score')
            .then(result => {
                if (!cancelled) setData({ value: result.value, change: result.change, loading: false });
            });

        return () => { cancelled = true; };
    }, [interval]);

    return (
        <>
            <TimeSelectorNav onIntervalChange={setInterval} />
            <AggregateStatsCard
                title="Engagement Rate"
                value={data.value}
                change={data.change}
                loading={data.loading}
            />
        </>
    );
}
```

---

## Backend endpoint

```
GET /api/aggregate-stats/
```

### Query parameters

| Parameter | Required | Valid values | Description |
|---|---|---|---|
| `start_date` | Yes | `YYYY-MM-DD` | Start of the period (inclusive) |
| `end_date` | Yes | `YYYY-MM-DD` | End of the period (inclusive) |
| `granularity` | Yes | `week`, `month`, `year` | Drives the comparison period calculation |
| `metric` | No | `engagement_score`, `active_users`, `overall_mood`, `course_completion` | Defaults to `engagement_score` |

### Error responses

| Scenario | Status | Response |
|---|---|---|
| Missing `start_date` or `end_date` | `400` | `{ "start_date": "Required." }` |
| `start_date` after `end_date` | `400` | `{ "error": "start_date must be on or before end_date" }` |
| Invalid `granularity` | `400` | `{ "error": "granularity must be one of: week, month, year" }` |
| Invalid `metric` | `400` | `{ "error": "metric must be one of: ..." }` |
| No data in period | `200` | `{ "value": null, "change": null, "message": "No data available..." }` |