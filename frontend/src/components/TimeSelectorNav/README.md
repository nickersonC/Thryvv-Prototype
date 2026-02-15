# TimeSelectorNav

A reusable React component that controls a chart's visible time interval (`week`, `month`, `year`) and emits normalized interval payloads to a parent container.

## Import

```tsx
import TimeSelectorNav from './TimeSelectorNav';
import type { TimeInterval } from './types';
```

## Basic Usage

```tsx
import { useState } from 'react';
import TimeSelectorNav from './TimeSelectorNav';
import type { TimeInterval } from './types';

export default function Example() {
  const [interval, setInterval] = useState<TimeInterval | null>(null);

  return (
    <TimeSelectorNav
      startDate={new Date(2016, 0, 1)}
      endDate={new Date()} // defaults to today if omitted
      initialGranularity="month"
      weekStartsOn={1}
      onIntervalChange={setInterval}
    />
  );
}
```

## Props

```ts
type Granularity = 'week' | 'month' | 'year';

type TimeSelectorNavProps = {
  initialGranularity?: Granularity; // default: 'month'
  initialAnchorDate?: Date;         // default: new Date()
  weekStartsOn?: 0 | 1;             // default: 1 (Monday)
  startDate?: Date;                 // default: start of year, 25 years before endDate
  endDate?: Date;                   // default: new Date()
  onIntervalChange: (interval: TimeInterval) => void; // required
  className?: string;
};
```

## Emitted Interval

```ts
type TimeInterval = {
  granularity: 'week' | 'month' | 'year';
  start: Date;      // inclusive
  end: Date;        // exclusive
  label: string;    // UI-friendly display label
  anchorDate: Date; // selected anchor date
};
```

`onIntervalChange` fires:
- once on mount
- after any valid user action (tab switch, dropdown select, prev/next navigation)

## Range Behavior

- Allowed selection window is `[startDate, endDate]`.
- `end` is emitted as exclusive internally (`endDate + 1 day` boundary).
- Partial periods are selectable and emitted as truncated intervals:
  - Example: if a selected month extends beyond `endDate`, emitted `end` is clamped to range.
- Out-of-range months/weeks/years are shown (for context) but disabled (grayed out).

## Week Dropdown Behavior

- Uses 4 fixed cards per selected month:
  - `Week 1`: days 1-7
  - `Week 2`: days 8-14
  - `Week 3`: days 15-21
  - `Week 4`: days 22-end-of-month
- Year stepper changes visible year.
- Month slider always represents Jan-Dec positions.
- Slider movement is clamped to accessible months for the selected year.

## Keyboard & Accessibility

- Tabs are keyboard operable (`Enter`, `Space`, `ArrowDown` opens dropdown).
- Dropdown supports:
  - `ArrowUp` / `ArrowDown` navigation
  - `Home` / `End` jump
  - `Enter` / `Space` select
  - `Escape` close
- Outside click closes dropdown.

## Files

- `TimeSelectorNav.tsx`: component + date/interval logic
- `TimeSelectorNav.css`: styling
- `types.ts`: shared types (`Granularity`, `TimeInterval`, dropdown item shape)
- `DemoTimeSelectorNav.tsx`: local demo usage

