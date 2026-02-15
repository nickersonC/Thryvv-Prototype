export type Granularity = 'week' | 'month' | 'year';

export type TimeInterval = {
  granularity: Granularity;
  start: Date;
  end: Date;
  label: string;
  anchorDate: Date;
};

export type DropdownItem = {
  key: string;
  label: string;
  valueDate: Date;
  endDate?: Date;
  description?: string;
  disabled?: boolean;
};
