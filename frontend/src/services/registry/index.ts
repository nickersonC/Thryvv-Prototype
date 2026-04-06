/**
 * Widget Registry - Central hub for dashboard composition
 *
 * This module provides a declarative way to compose dashboards using pre-defined
 * widgets and compositions. Instead of manually wiring components, hooks, and props
 * in each page, you can now use a composition and let the registry handle the rest.
 *
 * Key concepts:
 * - WidgetDefinition: Metadata for a widget (component, data resolver, default props)
 * - DashboardComposition: Declarative layout of sections and widget IDs
 * - useDashboardComposition: Hook that resolves composition + data into renderable sections
 *
 * This maintains full type safety and composability while eliminating boilerplate.
 */

export * from "./widgets";
export { widgetRegistry } from "./widgets/registry";
export { useDashboardComposition } from "./useDashboardComposition";
export {
  overviewComposition,
  physicalInsightsComposition,
  sentimentInsightsComposition,
  communityInsightsComposition,
  courseInsightsComposition,
  buildAggregateInsightsComposition,
} from "./compositions";
