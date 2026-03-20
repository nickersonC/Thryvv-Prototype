import {
    useBurnoutRiskQuery,
    useDistributionQuery,

//queries
} from "../queries";

export const useSentimentDashboard = () => ({
    burnoutRisk:     useBurnoutRiskQuery(),
    distribution:    useDistributionQuery(),

//constants
});