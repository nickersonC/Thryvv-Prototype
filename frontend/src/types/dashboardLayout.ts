import { CSSProperties, ReactNode } from "react";

export interface DashboardSlot {
  key: string;
  node: ReactNode;
}

export interface DashboardSection {
  key: string;
  className: string;
  slots: DashboardSlot[];
  style?: CSSProperties;
}
