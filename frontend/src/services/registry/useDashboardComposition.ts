import { useMemo, createElement } from "react";
import { useQueries, UseQueryResult } from "@tanstack/react-query";
import {
  CompositionWidget,
  DashboardComposition,
  NormalizedWidgetInstance,
  WidgetDefinition,
  WidgetInstance,
  WidgetQuerySpec,
} from "../../types/widget";
import { TimeInterval } from "../../types/timeInterval";
import { DashboardSection } from "../../types/dashboardLayout";
import { useTimeInterval } from "../../context/TimeInterval.context";
import { getWidget } from "./widgets/registry";

/**
 * Hook that composes a dashboard from widget IDs.
 * Widgets define their own queries and prop mapping.
 *
 * Usage:
 * ```tsx
 * const sections = useDashboardComposition(composition);
 * return <DashboardSkeleton sections={sections} />;
 * ```
 */
type CompiledSpec = {
  instanceKey: string;
  widget: NormalizedWidgetInstance;
  querySpec: WidgetQuerySpec;
};

type NormalizedSection = {
  key: string;
  className: string;
  style?: React.CSSProperties;
  widgets: NormalizedWidgetInstance[];
};

const normalizeWidget = (
  sectionKey: string,
  widget: CompositionWidget,
  index: number,
): NormalizedWidgetInstance => {
  if (typeof widget === "string") {
    return {
      widgetId: widget,
      key: `${sectionKey}-${widget}-${index}`,
      props: {},
    };
  }

  return {
    widgetId: widget.widgetId,
    key: widget.key ?? `${sectionKey}-${widget.widgetId}-${index}`,
    props: widget.props ?? {},
  };
};

export const useDashboardComposition = (
  composition: DashboardComposition,
  overrides?: Record<string, Record<string, any>>,
  options?: {
    timeInterval?: TimeInterval;
  },
): DashboardSection[] => {
  const { timeInterval: contextTimeInterval } = useTimeInterval();
  const timeInterval = options?.timeInterval ?? contextTimeInterval;

  // normalize sections
  const normalizedSections = useMemo<NormalizedSection[]>(() => {
    return composition.sections.map((section) => ({
      key: section.key,
      className: section.className,
      style: section.style,
      widgets: section.widgets.map((widget, index) =>
        normalizeWidget(section.key, widget, index),
      ),
    }));
  }, [composition]);
  /** 
    looks like this for example:
            [
                {
                    key: "stats",
                    className: "stats-grid",
                    style: undefined,
                    widgets: 
                    [
                        { 
                            widgetId: "engagement-stat", 
                            key: "stats-engagement-stat-0", 
                            props: {} 
                        }, ...
                        
                    ]
                },
                ...
            ]
    */

  // Collect all query specs from all widgets
  const compiledSpecs = useMemo<CompiledSpec[]>(() => {
    const results: CompiledSpec[] = [];

    normalizedSections.forEach((section) => {
      section.widgets.forEach((widget) => {
        const widgetDefInstance = getWidget(widget.widgetId);
        const querySpec = widgetDefInstance.query;

        if (querySpec) {
          results.push({
            instanceKey: widget.key,
            widget,
            querySpec,
          });
        }
      });
    });

    return results;
  }, [normalizedSections]);
  /** 
    looks like this for example:
        [
            {
                instanceKey: "stats-engagement-stat-0",
                querySpec: 
                    { 
                        queryKey: ["engagementScore"], 
                        queryFn: fetchEngagementScore 
                    }
            },
            ...
        ]
    */

  // Execute all queries in order
  const queryResults = useQueries({
    queries: compiledSpecs.map((spec) => ({
      queryKey: [...spec.querySpec.queryKey, spec.instanceKey, timeInterval],
      queryFn: () =>
        spec.querySpec.queryFn(timeInterval, { instance: spec.widget }),
      staleTime: 10 * 60 * 1000,
      refetchOnWindowFocus: false,
      refetchOnReconnect: false,
      enabled: spec.querySpec.enabled ?? true,
    })),
  });

  return useMemo(() => {
    // Map results back to instances by maintaining the same iteration order
    const instanceQueryResultMap: Record<
      string,
      UseQueryResult<any, Error>
    > = {};

    compiledSpecs.forEach((spec, index) => {
      instanceQueryResultMap[spec.instanceKey] = queryResults[index];
    });

    return normalizedSections.map((section) => ({
      key: section.key,
      className: section.className,
      style: section.style,
      slots: section.widgets.map((widget) => {
        const widgetDefInstance: WidgetDefinition = getWidget(widget.widgetId);
        const mappedProps =
          widgetDefInstance.mapProps?.({
            instance: widget,
            queryResult: instanceQueryResultMap[widget.key],
          }) ?? {};

        const overrideProps =
          overrides?.[widget.key] ?? overrides?.[widget.widgetId] ?? {};

        const props = {
          ...widgetDefInstance.defaultProps,
          ...widget.props,
          ...mappedProps,
          ...overrideProps,
        };

        return {
          key: widget.key,
          node: createElement(widgetDefInstance.component, {
            key: widget.key,
            ...props,
          }),
        };
      }),
    }));
  }, [normalizedSections, overrides, compiledSpecs, queryResults]);
};
