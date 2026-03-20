/**
 * Registry-based overview example.
 */

import DashboardSkeleton from "../components/Dashboard/Dashboard.tsx";
import {
  overviewComposition,
  useDashboardComposition,
} from "../services/registry";

const Overview = () => {
  const sections = useDashboardComposition(overviewComposition);

  return <DashboardSkeleton title="Welcome Alex" sections={sections} />;
};

export default Overview;

/**
 * Benefits of the registry pattern:
 *
 * 1. **Reduced Boilerplate**: Composition describes structure declaratively
 * 2. **Single Source of Truth**: Widget definitions centralized in registry
 * 3. **Easy to Extend**: Add new widgets, add to registry, use in compositions
 * 4. **Type Safe**: Full TypeScript inference through the entire chain
 * 5. **Composable**: Reuse same composition across different dashboards
 * 6. **Maintainable**: Changes to a widget propagate to all usages automatically
 * 7. **Testable**: Registry, resolvers, and compositions are pure functions
 *
 * Example: Adding a new widget takes 3 steps:
 *   1. Define the widget in definitions.ts (copy/modify from existing)
 *   2. Add to widgetRegistry in registry.ts (one line)
 *   3. Add widget ID to any composition where you want it
 *
 * That's it! No manual wiring needed.
 */
