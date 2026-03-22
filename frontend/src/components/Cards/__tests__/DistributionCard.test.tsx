import { fireEvent, screen } from "@testing-library/react";
import { cloneElement, isValidElement } from "react";
import { describe, expect, it, vi } from "vitest";
import DistributionCard from "../DistributionCard";
import { renderWithMantine } from "../../../test/renderWithMantine";

vi.mock("recharts", () => ({
  ResponsiveContainer: ({ children }: any) => (
    <div data-testid="rc">{children}</div>
  ),
  BarChart: ({ children }: any) => (
    <div data-testid="bar-chart">{children}</div>
  ),
  Bar: ({ shape }: any) => {
    if (isValidElement(shape)) {
      return (
        <div data-testid="bar-shape">
          {cloneElement(shape as React.ReactElement<any>, {
            x: 0,
            y: 0,
            width: 10,
            height: 20,
            index: 0,
          })}
        </div>
      );
    }
    return <div data-testid="bar-shape" />;
  },
  XAxis: () => <div />,
  YAxis: () => <div />,
  Tooltip: () => <div />,
  CartesianGrid: () => <div />,
  ReferenceLine: () => <div data-testid="mean-line" />,
}));

const metrics = [
  {
    key: "steps",
    label: "Steps",
    unit: "steps",
    data: [
      { bin: "0-2k", count: 5, rangeStart: 0 },
      { bin: "2k-4k", count: 10, rangeStart: 2000 },
    ],
    mean: 2500,
    median: 2200,
    goalThreshold: 2000,
    goalLabel: "met goal",
    alertText: "⚠ low distribution",
    color: "#6DCDB3",
  },
  {
    key: "calories",
    label: "Calories",
    unit: "kcal",
    data: [{ bin: "0-500", count: 8, rangeStart: 0 }],
    mean: 300,
    median: 280,
    color: "#E76E51",
  },
];

describe("DistributionCard", () => {
  it("renders loading state", () => {
    renderWithMantine(<DistributionCard loading />);
    expect(screen.getByText("Loading…")).toBeInTheDocument();
  });

  it("renders no data state", () => {
    renderWithMantine(<DistributionCard metrics={[]} />);
    expect(screen.getByText("No data")).toBeInTheDocument();
  });

  it("renders metric stats and footer values", () => {
    renderWithMantine(<DistributionCard metrics={metrics} />);

    expect(screen.getByText("Steps")).toBeInTheDocument();
    expect(screen.getByText("⚠ low distribution")).toBeInTheDocument();
    expect(screen.getByText(/15/)).toBeInTheDocument();
    expect(screen.getByText(/67%/)).toBeInTheDocument();
    expect(screen.getByTestId("bar-chart")).toBeInTheDocument();
    expect(screen.getByTestId("bar-shape")).toBeInTheDocument();
  });

  it("calls onActiveMetricKeyChange on tab click", () => {
    const onChange = vi.fn();
    renderWithMantine(
      <DistributionCard metrics={metrics} onActiveMetricKeyChange={onChange} />,
    );

    fireEvent.click(screen.getByRole("button", { name: "Calories" }));
    expect(onChange).toHaveBeenCalledWith("calories");
  });

  it("hides compliance stats when goal threshold is absent", () => {
    renderWithMantine(<DistributionCard metrics={[metrics[1]]} />);

    expect(screen.queryByText(/compliance/i)).not.toBeInTheDocument();
  });
});
