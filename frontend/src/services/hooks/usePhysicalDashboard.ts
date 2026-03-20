import {
	useDistributionQuery,
} from "../queries";

export const usePhysicalDashboard = () => ({
	distribution: useDistributionQuery(),
});