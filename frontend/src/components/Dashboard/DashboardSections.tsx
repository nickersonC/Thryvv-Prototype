import React from "react";
import { DashboardSection } from "../../types/dashboardLayout";

type DashboardSectionsProps = {
  sections: DashboardSection[];
};

export default function DashboardSections({
  sections,
}: DashboardSectionsProps) {
  return (
    <>
      {sections.map(({ key, className, slots, style }) =>
        slots.length > 0 ? (
          <div key={key} className={className} style={style}>
            {slots.map(({ key: slotKey, node }) => (
              <React.Fragment key={slotKey}>{node}</React.Fragment>
            ))}
          </div>
        ) : null,
      )}
    </>
  );
}
