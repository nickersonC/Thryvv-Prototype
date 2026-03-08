import {
  useQuery,
  UseQueryOptions,
  UseQueryResult,
  QueryKey,
} from "@tanstack/react-query";
import { useTimeInterval } from "../../context/TimeInterval.context";
import { TimeInterval } from "../../types/timeInterval";

type IntervalQueryOptions<TData> = Omit<
  UseQueryOptions<TData, Error, TData, QueryKey>,
  "queryKey" | "queryFn"
>;

// Shared query structure for interval dependent widgets/components.
const DEFAULT_INTERVAL_QUERY_OPTIONS: IntervalQueryOptions<unknown> = {
  staleTime: 10 * 60 * 1000,
  refetchOnWindowFocus: false,
  refetchOnReconnect: false,
};

// Strategy Pattern
// - MOtivation: Different widgets fetch different datasets, but all depend on TimeInterval
// - Problem solved: Eliminates duplicated useQuery boilerplate while allowing at runtime substitution of fetch behavior
// - Extensibility/Maintainability: New cards only provide a query key + fetch strategy and the interval query and caching logic stays consistent
export const useIntervalQuery = <TData>(
  queryKey: QueryKey,
  fetchFn: (timeInterval: TimeInterval) => Promise<TData>,
  options?: IntervalQueryOptions<TData>,
): UseQueryResult<TData, Error> => {
  const { timeInterval } = useTimeInterval();

  return useQuery<TData, Error>({
    ...(DEFAULT_INTERVAL_QUERY_OPTIONS as IntervalQueryOptions<TData>),
    ...options,
    queryKey: [...queryKey, timeInterval],
    queryFn: () => fetchFn(timeInterval),
  });
};
