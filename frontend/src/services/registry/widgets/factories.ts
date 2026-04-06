import {
  AggregateStatsCard,
  LineChartCard,
  PieChartCard,
  RankedLabelsCard,
  ProportionTrendCard,
  DistributionCard,
  CourseCompletionCard,
} from "../../../components/Cards";
import { WidgetDefinition } from "../../../types/widget";
import { TimeInterval } from "../../../types/timeInterval";

const readAggregateMetric = (query: any) => ({
  value: query?.data?.value ?? null,
  change: query?.data?.change ?? null,
  loading: query?.isLoading ?? false,
});

type WidgetQueryFn<TData = any> = (
  timeInterval: TimeInterval,
  context: { instance: { props: Record<string, any> } },
) => Promise<TData>;

export const statWidget = (
  id: string,
  title: string,
  queryKey: readonly unknown[],
  queryFn: WidgetQueryFn,
  extraDefaults: Record<string, any> = {},
): WidgetDefinition => ({
  id,
  component: AggregateStatsCard,
  query: { queryKey, queryFn },
  mapProps: ({ queryResult }) => readAggregateMetric(queryResult),
  defaultProps: {
    title,
    ...extraDefaults,
  },
});

export const lineChartWidget = (
  id: string,
  title: string,
  queryKey: readonly unknown[],
  queryFn: WidgetQueryFn,
  extraDefaults: Record<string, any> = {},
): WidgetDefinition => ({
  id,
  component: LineChartCard,
  query: { queryKey, queryFn },
  mapProps: ({ queryResult }) => ({
    chartData: queryResult?.data?.chartData ?? [],
    segments: queryResult?.data?.segments ?? [],
    series: queryResult?.data?.series ?? extraDefaults?.series ?? [],
    alertText: queryResult?.data?.alertText,
    loading: queryResult?.isLoading ?? false,
  }),
  defaultProps: {
    title,
    ...extraDefaults,
  },
});

export const pieChartWidget = (
  id: string,
  title: string,
  queryKey: readonly unknown[],
  queryFn: WidgetQueryFn,
  extraDefaults: Record<string, any> = {},
): WidgetDefinition => ({
  id,
  component: PieChartCard,
  query: { queryKey, queryFn },
  mapProps: ({ queryResult }) => ({
    data: queryResult?.data ?? [],
    loading: queryResult?.isLoading ?? false,
  }),
  defaultProps: {
    title,
    ...extraDefaults,
  },
});

export const rankedLabelWidget = (
  id: string,
  title: string,
  queryKey: readonly unknown[],
  queryFn: WidgetQueryFn,
  extraDefaults: Record<string, any> = {},
): WidgetDefinition => ({
  id,
  component: RankedLabelsCard,
  query: { queryKey, queryFn },
  mapProps: ({ queryResult }) => ({
    keywords: queryResult?.data ?? [],
    loading: queryResult?.isLoading ?? false,
  }),
  defaultProps: {
    title,
    ...extraDefaults,
  },
});

export const coursesRankWidget = (
  id: string,
  title: string,
  queryKey: readonly unknown[],
  queryFn: WidgetQueryFn,
  extraDefaults: Record<string, any> = {},
): WidgetDefinition => ({
  id,
  component: CourseCompletionCard,
  query: { queryKey, queryFn },
  mapProps: ({ queryResult }) => ({
    topCompleted: queryResult?.data?.topCompleted ?? [],
    leastCompleted: queryResult?.data?.leastCompleted ?? [],
    loading: queryResult?.isLoading ?? false,
  }),
  defaultProps: {
    title,
    ...extraDefaults,
  },
});

export const proportionTrendWidget = (
  id: string,
  title: string,
  queryKey: readonly unknown[],
  queryFn: WidgetQueryFn,
  extraDefaults: Record<string, any> = {},
): WidgetDefinition => ({
  id,
  component: ProportionTrendCard,
  query: { queryKey, queryFn },
  mapProps: ({ queryResult }) => ({
    chartData: queryResult?.data?.chartData ?? [],
    segments: queryResult?.data?.segments ?? [],
    alertText: queryResult?.data?.alertText,
    loading: queryResult?.isLoading ?? false,
  }),
  defaultProps: {
    title,
    ...extraDefaults,
  },
});

export const histogramWidget = (
  id: string,
  title: string,
  queryKey: readonly unknown[],
  queryFn: WidgetQueryFn,
  extraDefaults: Record<string, any> = {},
): WidgetDefinition => ({
  id,
  component: DistributionCard,
  query: { queryKey, queryFn },
  mapProps: ({ queryResult }) => ({
    metrics: queryResult?.data ?? [],
    loading: queryResult?.isLoading ?? false,
  }),
  defaultProps: {
    title,
    ...extraDefaults,
  },
  layout: {
    gridClass: "full-width-grid",
    style: { gridAutoRows: "600px" },
  },
});

export const courseCompletionWidget = (
  id: string,
  title: string,
  queryKey: readonly unknown[],
  queryFn: (timeInterval: TimeInterval) => Promise<any>,
  extraDefaults: Record<string, any> = {},
): WidgetDefinition => ({
  id,
  component: CourseCompletionCard,
  query: { queryKey, queryFn },
  mapProps: ({ queryResult }) => ({
    topCompleted: queryResult?.data?.topCompleted ?? [],
    leastCompleted: queryResult?.data?.leastCompleted ?? [],
    loading: queryResult?.isLoading ?? false,
  }),
  defaultProps: {
    title,
    subtitle: "Top 3 most & least completed courses",
    ...extraDefaults,
  },
});