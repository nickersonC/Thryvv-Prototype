import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import ProportionTrendCard from "../ProportionTrendCard";
import { renderWithMantine } from "../../../test/renderWithMantine";

vi.mock("recharts", () => ({
  ResponsiveContainer: ({ children }: any) => (
    <div data-testid="rc">{children}</div>
  ),
  AreaChart: ({ children }: any) => (
    <div data-testid="area-chart">{children}</div>
  ),
  Area: () => <div />,
  XAxis: () => <div />,
  YAxis: () => <div />,
  Tooltip: ({ content }: any) => {
    const payload = [
      { dataKey: "low", value: 10 },
      { dataKey: "moderate", value: 30 },
      { dataKey: "high", value: 60 },
    ];
    return (
      <div data-testid="tooltip">
        {typeof content === "function"
          ? content({ active: true, payload, label: "Jan" })
          : null}
      </div>
    );
  },
  CartesianGrid: () => <div />,
}));

describe("ProportionTrendCard", () => {
  it("renders loading state", () => {
    renderWithMantine(<ProportionTrendCard loading />);
    expect(screen.getByText("Loading...")).toBeInTheDocument();
  });

  it("renders legend and alert text", () => {
    renderWithMantine(
      <ProportionTrendCard
        segments={[
          { key: "low", label: "Low", value: 20, dir: "flat", change: "0%" },
          {
            key: "moderate",
            label: "Moderate",
            value: 30,
            dir: "flat",
            change: "0%",
          },
          { key: "high", label: "High", value: 50, dir: "up", change: "+5%" },
        ]}
        chartData={[{ month: "Jan", low: 20, moderate: 30, high: 50 }]}
        alertText="⚠ High risk"
      />,
    );

    expect(screen.getAllByText("Low").length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText("Moderate").length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText("High").length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText("⚠ High risk")).toBeInTheDocument();
    expect(screen.getByTestId("area-chart")).toBeInTheDocument();
    expect(screen.getByText("Jan")).toBeInTheDocument();
    expect(screen.getByText("60%")).toBeInTheDocument();
    expect(screen.getByText("30%")).toBeInTheDocument();
    expect(screen.getByText("10%")).toBeInTheDocument();
  });

  it("does not render alert when empty string", () => {
    renderWithMantine(
      <ProportionTrendCard segments={[]} chartData={[]} alertText="" />,
    );

    expect(screen.queryByText("⚠ High risk")).not.toBeInTheDocument();
  });
});
