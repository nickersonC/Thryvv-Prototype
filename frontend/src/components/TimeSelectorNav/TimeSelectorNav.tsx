import {
  addDays,
  addMonths,
  addWeeks,
  addYears,
  endOfMonth,
  format,
  getISOWeek,
  getMonth,
  getYear,
  startOfDay,
  startOfMonth,
  startOfWeek,
  startOfYear,
} from 'date-fns';
import { useEffect, useMemo, useRef, useState } from 'react';
import type { KeyboardEvent as ReactKeyboardEvent } from 'react';
import './TimeSelectorNav.css';
import type { DropdownItem, Granularity, TimeInterval } from './types';

type TimeSelectorNavProps = {
  initialGranularity?: Granularity;
  initialAnchorDate?: Date;
  weekStartsOn?: 0 | 1;
  startDate?: Date;
  endDate?: Date;
  onIntervalChange: (interval: TimeInterval) => void;
  className?: string;
};

type DateRange = {
  minDate: Date;
  maxDateInclusive: Date;
  maxDateExclusive: Date;
  startYear: number;
  endYear: number;
};

type MonthBounds = {
  minMonth: number;
  maxMonth: number;
};

const TAB_LABELS: Record<Granularity, string> = {
  week: 'Week',
  month: 'Month',
  year: 'Year',
};

const GRANULARITIES: Granularity[] = ['week', 'month', 'year'];

const normalizeRange = (startDate?: Date, endDate?: Date): DateRange => {
  const rawEnd = endDate ?? new Date();
  const rawStart = startDate ?? startOfYear(addYears(startOfDay(rawEnd), -25));
  const lower = rawStart <= rawEnd ? rawStart : rawEnd;
  const upper = rawStart <= rawEnd ? rawEnd : rawStart;

  const minDate = startOfDay(lower);
  const maxDateInclusive = startOfDay(upper);
  const maxDateExclusive = addDays(maxDateInclusive, 1);

  return {
    minDate,
    maxDateInclusive,
    maxDateExclusive,
    startYear: getYear(minDate),
    endYear: getYear(maxDateInclusive),
  };
};

const clampDateToRange = (date: Date, range: DateRange): Date => {
  if (date < range.minDate) {
    return range.minDate;
  }
  if (date >= range.maxDateExclusive) {
    return range.maxDateInclusive;
  }
  return date;
};

export const computeInterval = (
  granularity: Granularity,
  anchorDate: Date,
  weekStartsOn: 0 | 1
): TimeInterval => {
  if (granularity === 'week') {
    const start = startOfWeek(anchorDate, { weekStartsOn });
    const end = addWeeks(start, 1);
    const label =
      weekStartsOn === 1
        ? `Week ${String(getISOWeek(start)).padStart(2, '0')}, ${format(start, 'yyyy')}`
        : `Week of ${format(start, 'MMM d, yyyy')}`;
    return { granularity, start, end, label, anchorDate };
  }

  if (granularity === 'month') {
    const start = startOfMonth(anchorDate);
    const end = addMonths(start, 1);
    return { granularity, start, end, label: format(start, 'MMM yyyy'), anchorDate };
  }

  const start = startOfYear(anchorDate);
  const end = addYears(start, 1);
  return { granularity, start, end, label: format(start, 'yyyy'), anchorDate };
};

const clampIntervalToRange = (interval: TimeInterval, range: DateRange): TimeInterval => ({
  ...interval,
  start: interval.start < range.minDate ? range.minDate : interval.start,
  end: interval.end > range.maxDateExclusive ? range.maxDateExclusive : interval.end,
});

export const shiftAnchor = (granularity: Granularity, anchorDate: Date, delta: number): Date => {
  if (granularity === 'week') return addWeeks(anchorDate, delta);
  if (granularity === 'month') return addMonths(anchorDate, delta);
  return addYears(anchorDate, delta);
};

const overlapsRange = (start: Date, endExclusive: Date, range: DateRange) =>
  start < range.maxDateExclusive && endExclusive > range.minDate;

const buildYearItems = (range: DateRange): DropdownItem[] => {
  const items: DropdownItem[] = [];
  for (let year = range.endYear; year >= range.startYear; year -= 1) {
    const start = new Date(year, 0, 1);
    const endExclusive = addYears(start, 1);
    items.push({
      key: String(year),
      label: String(year),
      valueDate: start,
      disabled: !overlapsRange(start, endExclusive, range),
    });
  }
  return items;
};

const buildMonthItems = (anchorDate: Date, pickerYear: number | undefined, range: DateRange) => {
  const year = pickerYear ?? getYear(anchorDate);
  return Array.from({ length: 12 }, (_, month) => {
    const start = new Date(year, month, 1);
    const endExclusive = addMonths(start, 1);
    return {
      key: `${year}-${month}`,
      label: format(start, 'MMM'),
      valueDate: start,
      disabled: !overlapsRange(start, endExclusive, range),
    };
  });
};

const buildWeekItems = (anchorDate: Date, range: DateRange): DropdownItem[] => {
  const monthStart = startOfMonth(anchorDate);
  const daysInMonth = endOfMonth(monthStart).getDate();
  const year = getYear(monthStart);
  const month = getMonth(monthStart);
  const items: DropdownItem[] = [];

  for (let index = 0; index < 4; index += 1) {
    const startDay = index * 7 + 1;
    if (startDay > daysInMonth) break;

    const endDay = index === 3 ? daysInMonth : Math.min(startDay + 6, daysInMonth);
    const start = new Date(year, month, startDay);
    const endInclusive = new Date(year, month, endDay);
    const endExclusive = addDays(endInclusive, 1);

    items.push({
      key: start.toISOString(),
      label: `Week ${index + 1}`,
      valueDate: start,
      endDate: endInclusive,
      description: `${format(start, 'MMM d')} - ${format(endInclusive, 'MMM d')}`,
      disabled: !overlapsRange(start, endExclusive, range),
    });
  }

  return items;
};

export const buildDropdownItems = (
  granularity: Granularity,
  anchorDate: Date,
  _weekStartsOn: 0 | 1,
  minDate: Date,
  maxDateExclusive: Date,
  monthPickerYear?: number
): DropdownItem[] => {
  const range: DateRange = {
    minDate,
    maxDateExclusive,
    maxDateInclusive: addDays(maxDateExclusive, -1),
    startYear: getYear(minDate),
    endYear: getYear(addDays(maxDateExclusive, -1)),
  };

  if (granularity === 'year') return buildYearItems(range);
  if (granularity === 'month') return buildMonthItems(anchorDate, monthPickerYear, range);
  return buildWeekItems(anchorDate, range);
};

const getFirstEnabledIndex = (items: DropdownItem[]): number => {
  const index = items.findIndex((item) => !item.disabled);
  return index >= 0 ? index : 0;
};

const getLastEnabledIndex = (items: DropdownItem[]): number => {
  const reversedIndex = [...items].reverse().findIndex((item) => !item.disabled);
  return reversedIndex >= 0 ? items.length - 1 - reversedIndex : 0;
};

const findSelectedIndex = (
  dropdownType: Granularity,
  items: DropdownItem[],
  anchorDate: Date
): number => {
  if (!items.length) return 0;

  if (dropdownType === 'year') {
    const year = getYear(anchorDate);
    const found = items.findIndex((item) => getYear(item.valueDate) === year && !item.disabled);
    return found >= 0 ? found : getFirstEnabledIndex(items);
  }

  if (dropdownType === 'month') {
    const year = getYear(anchorDate);
    const month = getMonth(anchorDate);
    const found = items.findIndex(
      (item) =>
        getYear(item.valueDate) === year && getMonth(item.valueDate) === month && !item.disabled
    );
    return found >= 0 ? found : getFirstEnabledIndex(items);
  }

  const year = getYear(anchorDate);
  const month = getMonth(anchorDate);
  const day = anchorDate.getDate();
  const found = items.findIndex((item) => {
    if (item.disabled) return false;
    if (getYear(item.valueDate) !== year || getMonth(item.valueDate) !== month) return false;
    const startDay = item.valueDate.getDate();
    const endDay = item.endDate ? item.endDate.getDate() : startDay;
    return day >= startDay && day <= endDay;
  });
  return found >= 0 ? found : getFirstEnabledIndex(items);
};

const findNextEnabledIndex = (
  items: DropdownItem[],
  currentIndex: number,
  step: 1 | -1
): number => {
  if (!items.length) return 0;
  for (let i = 1; i <= items.length; i += 1) {
    const next = (currentIndex + step * i + items.length) % items.length;
    if (!items[next]?.disabled) return next;
  }
  return currentIndex;
};

const getAccessibleMonthBounds = (year: number, range: DateRange): MonthBounds => {
  let minMonth = 0;
  let maxMonth = 11;
  if (year === getYear(range.minDate)) minMonth = getMonth(range.minDate);
  if (year === getYear(range.maxDateInclusive)) maxMonth = getMonth(range.maxDateInclusive);
  return { minMonth, maxMonth: Math.max(minMonth, maxMonth) };
};

const clampMonthToBounds = (value: number, bounds: MonthBounds) =>
  Math.max(bounds.minMonth, Math.min(bounds.maxMonth, value));

const TimeSelectorNav = ({
  initialGranularity = 'month',
  initialAnchorDate = new Date(),
  weekStartsOn = 1,
  startDate,
  endDate,
  onIntervalChange,
  className,
}: TimeSelectorNavProps) => {
  const normalizedStartDay = startDate ? startOfDay(startDate).getTime() : null;
  const normalizedEndDay = endDate ? startOfDay(endDate).getTime() : null;
  const range = useMemo(
    () => normalizeRange(startDate, endDate),
    [normalizedStartDay, normalizedEndDay]
  );
  const safeInitialDate = useMemo(
    () => clampDateToRange(initialAnchorDate, range),
    [initialAnchorDate, range]
  );

  const [granularity, setGranularity] = useState<Granularity>(initialGranularity);
  const [anchorDate, setAnchorDate] = useState<Date>(safeInitialDate);
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const [dropdownType, setDropdownType] = useState<Granularity>(initialGranularity);
  const [highlightIndex, setHighlightIndex] = useState(0);
  const [monthDropdownYear, setMonthDropdownYear] = useState(getYear(safeInitialDate));
  const [weekDropdownYear, setWeekDropdownYear] = useState(getYear(safeInitialDate));
  const [weekDropdownMonth, setWeekDropdownMonth] = useState(getMonth(safeInitialDate));

  const rootRef = useRef<HTMLDivElement>(null);
  const itemRefs = useRef<Array<HTMLButtonElement | null>>([]);

  useEffect(() => {
    setAnchorDate((prev) => clampDateToRange(prev, range));
    setMonthDropdownYear((prev) => Math.max(range.startYear, Math.min(range.endYear, prev)));
    setWeekDropdownYear((prev) => Math.max(range.startYear, Math.min(range.endYear, prev)));
  }, [range]);

  const currentInterval = useMemo(
    () => clampIntervalToRange(computeInterval(granularity, anchorDate, weekStartsOn), range),
    [granularity, anchorDate, weekStartsOn, range]
  );

  const weekViewDate = useMemo(
    () => new Date(weekDropdownYear, weekDropdownMonth, 1),
    [weekDropdownYear, weekDropdownMonth]
  );
  const weekMonthBounds = useMemo(
    () => getAccessibleMonthBounds(weekDropdownYear, range),
    [weekDropdownYear, range]
  );

  useEffect(() => {
    setWeekDropdownMonth((prev) => clampMonthToBounds(prev, weekMonthBounds));
  }, [weekMonthBounds]);

  const dropdownItems = useMemo(() => {
    if (dropdownType === 'month') {
      return buildDropdownItems(
        dropdownType,
        anchorDate,
        weekStartsOn,
        range.minDate,
        range.maxDateExclusive,
        monthDropdownYear
      );
    }
    if (dropdownType === 'week') {
      return buildDropdownItems(
        dropdownType,
        weekViewDate,
        weekStartsOn,
        range.minDate,
        range.maxDateExclusive
      );
    }
    return buildDropdownItems(
      dropdownType,
      anchorDate,
      weekStartsOn,
      range.minDate,
      range.maxDateExclusive
    );
  }, [dropdownType, anchorDate, weekStartsOn, range, monthDropdownYear, weekViewDate]);

  useEffect(() => {
    onIntervalChange(currentInterval);
  }, [currentInterval, onIntervalChange]);

  useEffect(() => {
    if (!dropdownOpen) return;
    setHighlightIndex(findSelectedIndex(dropdownType, dropdownItems, anchorDate));
  }, [dropdownOpen, dropdownType, dropdownItems, anchorDate]);

  useEffect(() => {
    if (!dropdownOpen) return;
    itemRefs.current[highlightIndex]?.focus();
  }, [dropdownOpen, highlightIndex]);

  useEffect(() => {
    const onDocumentMouseDown = (event: MouseEvent) => {
      if (!rootRef.current?.contains(event.target as Node)) setDropdownOpen(false);
    };
    const onDocumentKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') setDropdownOpen(false);
    };
    document.addEventListener('mousedown', onDocumentMouseDown);
    document.addEventListener('keydown', onDocumentKeyDown);
    return () => {
      document.removeEventListener('mousedown', onDocumentMouseDown);
      document.removeEventListener('keydown', onDocumentKeyDown);
    };
  }, []);

  const canMoveBy = (delta: number) => {
    const nextAnchor = shiftAnchor(granularity, anchorDate, delta);
    const nextInterval = clampIntervalToRange(computeInterval(granularity, nextAnchor, weekStartsOn), range);
    return nextInterval.start < nextInterval.end;
  };

  const openDropdownFor = (type: Granularity) => {
    setDropdownType(type);
    setDropdownOpen(true);

    if (type === 'month') {
      setMonthDropdownYear(getYear(anchorDate));
      return;
    }

    if (type === 'week') {
      const year = getYear(anchorDate);
      const bounds = getAccessibleMonthBounds(year, range);
      setWeekDropdownYear(year);
      setWeekDropdownMonth(bounds.minMonth);
    }
  };

  const handleTabClick = (type: Granularity) => {
    if (granularity !== type) {
      setGranularity(type);
      setDropdownOpen(false);
      return;
    }
    if (dropdownOpen && dropdownType === type) {
      setDropdownOpen(false);
      return;
    }
    openDropdownFor(type);
  };

  const handleTabKeyDown = (event: ReactKeyboardEvent<HTMLButtonElement>, type: Granularity) => {
    if (event.key === 'Enter' || event.key === ' ' || event.key === 'ArrowDown') {
      event.preventDefault();
      if (granularity !== type) setGranularity(type);
      openDropdownFor(type);
    }
  };

  const handleCaretClick = (type: Granularity) => {
    if (granularity !== type) setGranularity(type);
    if (dropdownOpen && dropdownType === type) {
      setDropdownOpen(false);
      return;
    }
    openDropdownFor(type);
  };

  const selectItem = (item: DropdownItem) => {
    if (item.disabled) return;
    setAnchorDate(clampDateToRange(item.valueDate, range));
    setGranularity(dropdownType);
    setDropdownOpen(false);
  };

  const onMenuKeyDown = (event: ReactKeyboardEvent<HTMLDivElement>) => {
    if (!dropdownOpen || !dropdownItems.length) return;

    if (event.key === 'ArrowDown') {
      event.preventDefault();
      setHighlightIndex((prev) => findNextEnabledIndex(dropdownItems, prev, 1));
      return;
    }
    if (event.key === 'ArrowUp') {
      event.preventDefault();
      setHighlightIndex((prev) => findNextEnabledIndex(dropdownItems, prev, -1));
      return;
    }
    if (event.key === 'Home') {
      event.preventDefault();
      setHighlightIndex(getFirstEnabledIndex(dropdownItems));
      return;
    }
    if (event.key === 'End') {
      event.preventDefault();
      setHighlightIndex(getLastEnabledIndex(dropdownItems));
      return;
    }
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault();
      const item = dropdownItems[highlightIndex];
      if (item && !item.disabled) selectItem(item);
      return;
    }
    if (event.key === 'Escape') {
      event.preventDefault();
      setDropdownOpen(false);
    }
  };

  const moveBy = (delta: number) => {
    if (delta > 0 && !canMoveBy(delta)) return;
    setAnchorDate((prev) => shiftAnchor(granularity, prev, delta));
  };

  const changeWeekDropdownYear = (delta: number) => {
    setWeekDropdownYear((prev) => {
      const nextYear = Math.max(range.startYear, Math.min(range.endYear, prev + delta));
      const bounds = getAccessibleMonthBounds(nextYear, range);
      setWeekDropdownMonth(bounds.minMonth);
      return nextYear;
    });
  };

  itemRefs.current = [];
  const canGoForward = canMoveBy(1);
  const rootClassName = className ? `tsn-root ${className}` : 'tsn-root';

  return (
    <div ref={rootRef} className={rootClassName}>
      <div className="tsn-bar">
        <div className="tsn-tabs" role="tablist" aria-label="Select chart time interval">
          {GRANULARITIES.map((type) => {
            const isActive = granularity === type;
            const showMenu = dropdownOpen && dropdownType === type;
            const selectedIndex = showMenu ? findSelectedIndex(type, dropdownItems, anchorDate) : 0;

            return (
              <div key={type} className={`tsn-tabWrap${isActive ? ' is-active' : ''}`}>
                <button
                  type="button"
                  role="tab"
                  aria-selected={isActive}
                  aria-controls={`tsn-menu-${type}`}
                  className="tsn-tabBtn"
                  onClick={() => handleTabClick(type)}
                  onKeyDown={(event) => handleTabKeyDown(event, type)}
                >
                  {TAB_LABELS[type]}
                </button>
                <button
                  type="button"
                  className="tsn-caretBtn"
                  aria-label={`Open ${TAB_LABELS[type]} dropdown`}
                  aria-haspopup="menu"
                  aria-expanded={showMenu}
                  onClick={() => handleCaretClick(type)}
                >
                  v
                </button>

                {showMenu && (
                  <div
                    id={`tsn-menu-${type}`}
                    className="tsn-menu"
                    role="menu"
                    aria-label={`${TAB_LABELS[type]} options`}
                    onKeyDown={onMenuKeyDown}
                  >
                    {type === 'month' && (
                      <div className="tsn-menuHeader">
                        <button
                          type="button"
                          className="tsn-stepperBtn"
                          aria-label="Previous year"
                          onClick={() =>
                            setMonthDropdownYear((prev) => Math.max(range.startYear, prev - 1))
                          }
                          disabled={monthDropdownYear <= range.startYear}
                        >
                          {'<'}
                        </button>
                        <span className="tsn-stepperLabel">{monthDropdownYear}</span>
                        <button
                          type="button"
                          className="tsn-stepperBtn"
                          aria-label="Next year"
                          onClick={() =>
                            setMonthDropdownYear((prev) => Math.min(range.endYear, prev + 1))
                          }
                          disabled={monthDropdownYear >= range.endYear}
                        >
                          {'>'}
                        </button>
                      </div>
                    )}

                    {type === 'week' && (
                      <div className="tsn-weekHeader">
                        <div className="tsn-menuHeader">
                          <button
                            type="button"
                            className="tsn-stepperBtn"
                            aria-label="Previous year"
                            onClick={() => changeWeekDropdownYear(-1)}
                            disabled={weekDropdownYear <= range.startYear}
                          >
                            {'<'}
                          </button>
                          <span className="tsn-stepperLabel">{weekDropdownYear}</span>
                          <button
                            type="button"
                            className="tsn-stepperBtn"
                            aria-label="Next year"
                            onClick={() => changeWeekDropdownYear(1)}
                            disabled={weekDropdownYear >= range.endYear}
                          >
                            {'>'}
                          </button>
                        </div>

                        <div className="tsn-sliderRow">
                          <label className="tsn-sliderLabel" htmlFor="tsn-week-month-slider">
                            {format(new Date(weekDropdownYear, weekDropdownMonth, 1), 'MMMM')}
                          </label>
                          <div className="tsn-sliderWrap">
                            <input
                              id="tsn-week-month-slider"
                              className="tsn-monthSlider"
                              type="range"
                              min={0}
                              max={11}
                              step={1}
                              value={weekDropdownMonth}
                              onChange={(event) =>
                                setWeekDropdownMonth(
                                  clampMonthToBounds(Number(event.currentTarget.value), weekMonthBounds)
                                )
                              }
                            />
                          </div>
                        </div>
                      </div>
                    )}

                    <ul
                      className={`tsn-menuList${
                        type === 'month' ? ' is-grid-month' : type === 'week' ? ' is-grid-week' : ''
                      }`}
                    >
                      {dropdownItems.map((item, index) => {
                        const isHighlighted = index === highlightIndex;
                        const isSelected = index === selectedIndex;
                        const weekMeta = type === 'week' ? item.description : null;

                        return (
                          <li key={item.key}>
                            <button
                              type="button"
                              role="menuitem"
                              ref={(node) => {
                                itemRefs.current[index] = node;
                              }}
                              className={`tsn-menuItem${isHighlighted ? ' is-highlighted' : ''}${
                                isSelected ? ' is-selected' : ''
                              }${item.disabled ? ' is-disabled' : ''}`}
                              tabIndex={isHighlighted ? 0 : -1}
                              aria-disabled={item.disabled ? 'true' : 'false'}
                              disabled={item.disabled}
                              onClick={() => selectItem(item)}
                            >
                              {item.label}
                              {weekMeta && <span className="tsn-weekMeta">{weekMeta}</span>}
                            </button>
                          </li>
                        );
                      })}
                    </ul>
                  </div>
                )}
              </div>
            );
          })}
        </div>

        <div className="tsn-current">
          <button
            type="button"
            className="tsn-navBtn"
            aria-label="Previous interval"
            onClick={() => moveBy(-1)}
          >
            {'<'}
          </button>
          <div className="tsn-label" title={currentInterval.label}>
            {currentInterval.label}
          </div>
          <button
            type="button"
            className="tsn-navBtn"
            aria-label="Next interval"
            onClick={() => moveBy(1)}
            disabled={!canGoForward}
          >
            {'>'}
          </button>
        </div>
      </div>
    </div>
  );
};

export default TimeSelectorNav;
