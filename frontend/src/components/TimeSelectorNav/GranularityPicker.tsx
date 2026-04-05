import { format } from "date-fns";
import type {
  KeyboardEvent as ReactKeyboardEvent,
  MutableRefObject,
} from "react";
import type { DropdownItem, Granularity } from "./types";

type MonthBounds = {
  minMonth: number;
  maxMonth: number;
};

type GranularityPickerProps = {
  activeGranularity: Granularity;
  dropdownOpen: boolean;
  dropdownType: Granularity;
  dropdownItems: DropdownItem[];
  highlightIndex: number;
  monthDropdownYear: number;
  weekDropdownYear: number;
  weekDropdownMonth: number;
  weekMonthBounds: MonthBounds;
  rangeStartYear: number;
  rangeEndYear: number;
  itemRefs: MutableRefObject<Array<HTMLButtonElement | null>>;
  getSelectedIndex: (type: Granularity) => number;
  onTabClick: (type: Granularity) => void;
  onTabKeyDown: (
    event: ReactKeyboardEvent<HTMLButtonElement>,
    type: Granularity,
  ) => void;
  onCaretClick: (type: Granularity) => void;
  onMenuKeyDown: (event: ReactKeyboardEvent<HTMLDivElement>) => void;
  onSelectItem: (item: DropdownItem) => void;
  onMonthYearChange: React.Dispatch<React.SetStateAction<number>>;
  onWeekYearChange: (delta: number) => void;
  onWeekMonthChange: React.Dispatch<React.SetStateAction<number>>;
};

const TAB_LABELS: Record<Granularity, string> = {
  week: "Week",
  month: "Month",
  year: "Year",
};

const GRANULARITIES: Granularity[] = ["week", "month", "year"];

export default function GranularityPicker({
  activeGranularity,
  dropdownOpen,
  dropdownType,
  dropdownItems,
  highlightIndex,
  monthDropdownYear,
  weekDropdownYear,
  weekDropdownMonth,
  weekMonthBounds,
  rangeStartYear,
  rangeEndYear,
  itemRefs,
  getSelectedIndex,
  onTabClick,
  onTabKeyDown,
  onCaretClick,
  onMenuKeyDown,
  onSelectItem,
  onMonthYearChange,
  onWeekYearChange,
  onWeekMonthChange,
}: GranularityPickerProps) {
  return (
    <div
      className="tsn-tabs"
      role="tablist"
      aria-label="Select chart time interval"
    >
      {GRANULARITIES.map((type) => {
        const isActive = activeGranularity === type;
        const showMenu = dropdownOpen && dropdownType === type;
        const selectedIndex = showMenu ? getSelectedIndex(type) : 0;

        return (
          <div
            key={type}
            className={`tsn-tabWrap${isActive ? " is-active" : ""}`}
          >
            <button
              type="button"
              role="tab"
              aria-selected={isActive}
              aria-controls={`tsn-menu-${type}`}
              className="tsn-tabBtn"
              onClick={() => onTabClick(type)}
              onKeyDown={(event) => onTabKeyDown(event, type)}
            >
              {TAB_LABELS[type]}
            </button>
            <button
              type="button"
              className="tsn-caretBtn"
              aria-label={`Open ${TAB_LABELS[type]} dropdown`}
              aria-haspopup="menu"
              aria-expanded={showMenu}
              onClick={() => onCaretClick(type)}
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
                {type === "month" && (
                  <div className="tsn-menuHeader">
                    <button
                      type="button"
                      className="tsn-stepperBtn"
                      aria-label="Previous year"
                      onClick={() =>
                        onMonthYearChange((prev) =>
                          Math.max(rangeStartYear, prev - 1),
                        )
                      }
                      disabled={monthDropdownYear <= rangeStartYear}
                    >
                      {"<"}
                    </button>
                    <span className="tsn-stepperLabel">
                      {monthDropdownYear}
                    </span>
                    <button
                      type="button"
                      className="tsn-stepperBtn"
                      aria-label="Next year"
                      onClick={() =>
                        onMonthYearChange((prev) =>
                          Math.min(rangeEndYear, prev + 1),
                        )
                      }
                      disabled={monthDropdownYear >= rangeEndYear}
                    >
                      {">"}
                    </button>
                  </div>
                )}

                {type === "week" && (
                  <div className="tsn-weekHeader">
                    <div className="tsn-menuHeader">
                      <button
                        type="button"
                        className="tsn-stepperBtn"
                        aria-label="Previous year"
                        onClick={() => onWeekYearChange(-1)}
                        disabled={weekDropdownYear <= rangeStartYear}
                      >
                        {"<"}
                      </button>
                      <span className="tsn-stepperLabel">
                        {weekDropdownYear}
                      </span>
                      <button
                        type="button"
                        className="tsn-stepperBtn"
                        aria-label="Next year"
                        onClick={() => onWeekYearChange(1)}
                        disabled={weekDropdownYear >= rangeEndYear}
                      >
                        {">"}
                      </button>
                    </div>

                    <div className="tsn-sliderRow">
                      <label
                        className="tsn-sliderLabel"
                        htmlFor="tsn-week-month-slider"
                      >
                        {format(
                          new Date(weekDropdownYear, weekDropdownMonth, 1),
                          "MMMM",
                        )}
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
                            onWeekMonthChange(
                              Math.max(
                                weekMonthBounds.minMonth,
                                Math.min(
                                  weekMonthBounds.maxMonth,
                                  Number(event.currentTarget.value),
                                ),
                              ),
                            )
                          }
                        />
                      </div>
                    </div>
                  </div>
                )}

                <ul
                  className={`tsn-menuList${
                    type === "month"
                      ? " is-grid-month"
                      : type === "week"
                        ? " is-grid-week"
                        : ""
                  }`}
                >
                  {dropdownItems.map((item, index) => {
                    const isHighlighted = index === highlightIndex;
                    const isSelected = index === selectedIndex;
                    const weekMeta = type === "week" ? item.description : null;

                    return (
                      <li key={item.key}>
                        <button
                          type="button"
                          role="menuitem"
                          ref={(node) => {
                            itemRefs.current[index] = node;
                          }}
                          className={`tsn-menuItem${isHighlighted ? " is-highlighted" : ""}${
                            isSelected ? " is-selected" : ""
                          }${item.disabled ? " is-disabled" : ""}`}
                          tabIndex={isHighlighted ? 0 : -1}
                          aria-disabled={item.disabled ? "true" : "false"}
                          disabled={item.disabled}
                          onClick={() => onSelectItem(item)}
                        >
                          {item.label}
                          {weekMeta && (
                            <span className="tsn-weekMeta">{weekMeta}</span>
                          )}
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
  );
}
