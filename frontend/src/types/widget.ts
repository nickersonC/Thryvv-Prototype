import { ComponentType, CSSProperties } from "react";
import { UseQueryResult } from "@tanstack/react-query";
import { TimeInterval } from "./timeInterval";
import type { WidgetId } from "./widgetIds";

export type { WidgetId } from "./widgetIds";

export interface WidgetQuerySpec<TData = unknown> {
  queryKey: readonly unknown[];
  queryFn: (
    timeInterval: TimeInterval,
    context: WidgetPropsResolverContext,
  ) => Promise<TData>;
  enabled?: boolean;
}

export interface WidgetInstance {
  widgetId: WidgetId;
  key?: string;
  props?: Record<string, any>;
}

export interface NormalizedWidgetInstance {
  widgetId: WidgetId;
  key: string;
  props: Record<string, any>;
}

export type CompositionWidget = WidgetId | WidgetInstance;

export interface WidgetPropsResolverContext {
  instance: NormalizedWidgetInstance;
  queryResult?: UseQueryResult<any, Error>;
}

/** Metadata describing how to render a widget */
export interface WidgetDefinition {
  id: string;
  component: ComponentType<any>;
  query?: WidgetQuerySpec;
  mapProps?: (context: WidgetPropsResolverContext) => Record<string, any>;
  defaultProps?: Record<string, any>;
  layout?: {
    gridClass?: string;
    style?: CSSProperties;
  };
}

/** Resolved widget ready to render with all props */
export interface ResolvedWidget {
  key: string;
  widgetId: WidgetId;
  component: ComponentType<any>;
  props: Record<string, any>;
  layout?: WidgetDefinition["layout"];
}

export interface DashboardComposition {
  sections: Array<{
    key: string;
    className: string;
    widgets: CompositionWidget[];
    style?: CSSProperties;
  }>;
}
