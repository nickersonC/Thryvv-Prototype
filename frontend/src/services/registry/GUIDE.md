# Widget Registry Guide (Query-Owned Architecture)

This registry system is designed so each widget owns:

- what component it renders
- what query it runs
- how query results map into component props

Pages only own layout composition (what widgets appear where).

## Benefit

- Remove a widget from a page → usually edit one composition line only
- Add a widget to a page → usually edit one composition line only
- No page-level `useXDashboard` wiring is required

## 1 Low-Level Data Flow

1. `compositions.ts` lists widgets by ID (or widget instances)
2. `useDashboardComposition` normalizes instances with stable keys
3. Each widget definition provides a `query` spec
4. The hook executes all query specs via `useQueries()`
5. Each widget `mapProps()` receives a query result for that instance
6. Renderer merges default props + instance props + mapped props and renders

## 2 Widget Definition Shape

In `services/registry/widgets/definitions/*.widgets.ts`:

```ts
export const engagementStatWidget: WidgetDefinition = {
  id: "engagement-stat",
  component: AggregateStatsCard,
  query: {
    queryKey: ["engagementScore"],
    queryFn: fetchEngagementScore,
  },
  mapProps: ({ queryResult }) => ({
    value: queryResult?.data?.value ?? null,
    change: queryResult?.data?.change ?? null,
    loading: queryResult?.isLoading ?? false,
  }),
  defaultProps: { title: "Engagement Rate" },
};
```

## 3 Page Composition Shape

In `services/registry/compositions.ts`:

```ts
export const overviewComposition: DashboardComposition = {
  sections: [
    {
      key: "stats",
      className: "stats-grid",
      widgets: [
        "engagement-stat",
        "mood-stat",
        "active-users-stat",
        "course-completion-stat",
      ],
    },
    {
      key: "charts",
      className: "charts-grid",
      widgets: ["participation-line-chart", "topic-interest-pie-chart"],
    },
  ],
};
```

String widget form is enough for most cases.

For per-instance customization use object form:

```ts
{
  widgetId: "total-steps-stat",
  key: "physical-average-steps",
  props: { title: "Average Steps" },
}
```

## 4 Page Implementation

In a page (for example `pages/Overview.tsx`):

```tsx
const sections = useDashboardComposition(overviewComposition);
return <DashboardSkeleton title="Welcome Alex" sections={sections} />;
```

That is the entire data/render pipeline at page level.

## 5 Start Here: Copy/Paste Recipes

Use these templates when creating new widgets.

Files to touch:

- `services/registry/widgets/definitions/*.widgets.ts`
- `services/registry/widgets/registry.ts`
- `services/registry/compositions.ts`

### Recipe A: Add a stat widget (factory-based)

```ts
import { statWidget } from "../factories";
import { fetchMyMetric } from "../../../api/aggregate.api";

export const myMetricStatWidget = statWidget(
  "my-metric-stat",
  "My Metric",
  ["myMetric"],
  fetchMyMetric,
  { unit: "%" },
);
```

### Recipe B: Add a line chart widget

```ts
import { lineChartWidget } from "../factories";
import { fetchMyTrendData } from "../../../api/myTrend.api";

export const myTrendLineWidget = lineChartWidget(
  "my-trend-line",
  "My Trend",
  ["myTrend"],
  fetchMyTrendData,
  { subtitle: "Trend over time" },
);
```

### Recipe C: Register + place widget

```ts
// registry.ts
"my-trend-line": widgetDefinitions.myTrendLineWidget,

// compositions.ts
widgets: ["my-trend-line"]
```

## 6 Remove a Widget Cleanly

### A Remove only from one page

- Remove ID from that page composition `widgets[]`

### B Remove globally

- Remove from all compositions
- Remove from `widgets/registry.ts`
- Optional: delete definition from `definitions/*.widgets.ts`

No page hook edits are needed.

## 7 Designing Pages (Front / Physical / Course / Community)

### Front page (`overviewComposition`)

- stats: engagement/mood/active users/course completion
- charts: participation + topic interest
- bottom: keywords + burnout proportion

### Physical page (`physicalInsightsComposition`)

- stats: log rate / total steps / average steps / average water
- charts: full-width distribution

### Sentiment page (`sentimentInsightsComposition`)

- stats: log rate / avg wellness / avg energy / avg sleep
- charts: sentiment trend + sentiment distribution
- bottom: mood proportion + burnout proportion

### Course page (`courseInsightsComposition`)

- stats: enrollment/completion/avg completion time/best course
- bottom: trending courses + course rankings
- charts: course completion distribution

### Community page (`communityInsightsComposition`)

- stats: visitors/engagement/posters/total posts
- charts: community trends + total posting distribution
- bottom: keywords + topic interest

## 8 Instance Overrides vs New Widget IDs

- Prefer a new widget ID when behavior/query differs
- Prefer instance props override when only display text differs

Example in `compositions.ts`:

- same widget ID `total-steps-stat`
- two instances with different keys and titles

## 9 Extendability Checklist

- [ ] Widget has stable ID
- [ ] Query keys are unique and descriptive
- [ ] `mapProps` always guards with `??` defaults
- [ ] Composition instance keys are explicit when duplicating same widget ID
- [ ] Widget is registered once in `widgets/registry.ts`
