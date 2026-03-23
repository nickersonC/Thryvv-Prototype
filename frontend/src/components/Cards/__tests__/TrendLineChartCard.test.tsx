import { screen } from "@testing-library/react";
import { cloneElement, isValidElement } from "react";
import { describe, expect, it, vi } from "vitest";
import TrendLineChartCard from "../TrendLineChartCard";
import { renderWithMantine } from "../../../test/renderWithMantine";

vi.mock("recharts", () => ({
  ResponsiveContainer: ({ children }: any) => (
    <div data-testid="rc">{children}</div>
  ),
  LineChart: ({ children }: any) => (
    <div data-testid="line-chart">{children}</div>
  ),
  Line: () => <div />,
  XAxis: () => <div />,
  YAxis: () => <div />,
  Tooltip: ({ content }: any) => {
    const payload = [
      { dataKey: "active_users", value: null },
      { dataKey: "community_posts", value: 44 },
    ];
    if (typeof content === "function") {
      return (
        <div data-testid="tooltip">
          {content({ active: true, payload, label: "Jan" })}
        </div>
      );
    }
    if (isValidElement(content)) {
      return (
        <div data-testid="tooltip">
          {cloneElement(content as React.ReactElement<any>, {
            active: true,
            payload,
            label: "Jan",
          })}
        </div>
      );
    }
    return <div data-testid="tooltip" />;
  },
  CartesianGrid: () => <div />,
}));

const series = [
  { key: "community_posts", label: "Posts", color: "#6DCDB3" },
  { key: "active_users", label: "Active Users", color: "#8A86E1" },
];

describe("TrendLineChartCard", () => {
  it("renders loading state", () => {
    renderWithMantine(<TrendLineChartCard loading series={series} />);
    expect(screen.getByText("Loading...")).toBeInTheDocument();
  });

  it("renders legends and alert when provided", () => {
    renderWithMantine(
      <TrendLineChartCard
        series={series}
        segments={[
          {
            key: "community_posts",
            label: "Posts",
            value: 0,
            dir: "flat",
            change: "0%",
          },
          {
            key: "active_users",
            label: "Active Users",
            value: 0,
            dir: "flat",
            change: "0%",
          },
        ]}
        chartData={[{ label: "Jan", community_posts: 10, active_users: 40 }]}
        alertText="⚠ trend warning"
      />,
    );

    expect(screen.getAllByText("Posts").length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText("Active Users").length).toBeGreaterThanOrEqual(
      1,
    );
    expect(screen.getByText("⚠ trend warning")).toBeInTheDocument();
    expect(screen.getByTestId("line-chart")).toBeInTheDocument();
    expect(screen.getByText("Jan")).toBeInTheDocument();
    expect(screen.getByText("44%")).toBeInTheDocument();
    expect(screen.getByText("—")).toBeInTheDocument();
  });

  it("does not render alert when null", () => {
    renderWithMantine(
      <TrendLineChartCard
        series={series}
        segments={[]}
        chartData={[]}
        alertText={null}
      />,
    );

    expect(screen.queryByText("⚠ trend warning")).not.toBeInTheDocument();
  });
});
