import { useQuery } from "@tanstack/react-query";
import { useTimeInterval } from "../../context/TimeInterval.context";
import { fetchBurnoutRiskData } from "../api/burnoutRisk.api";

export const useBurnoutRiskQuery = () => {
  const { timeInterval } = useTimeInterval();

  return useQuery({
    queryKey: ["burnoutRisk", timeInterval],
    queryFn: () => fetchBurnoutRiskData(timeInterval),
    staleTime: 5 * 60 * 1000,
    refetchOnWindowFocus: false,
  });
};
