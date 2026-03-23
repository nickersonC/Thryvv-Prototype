import { screen } from "@testing-library/react";
import { cloneElement, isValidElement } from "react";
import { describe, expect, it, vi } from "vitest";
import LineChartCard from "../LineChartCard";
import { renderWithMantine } from "../../../test/renderWithMantine";

vi.mock("recharts", () => ({
  ResponsiveContainer: ({ children }: any) => (
    <div data-testid="rc">{children}</div>
  ),
  LineChart: ({ children }: any) => (
    <div data-testid="line-chart">{children}</div>
  ),
  Line: () => <div data-testid="line" />,
  XAxis: () => <div />,
  YAxis: () => <div />,
  Tooltip: ({ content }: any) => {
    const payload = [
      { dataKey: "moodCheckins", value: 31 },
      { dataKey: "habitCheckins", value: 11 },
      { dataKey: "communityPosts", value: 21 },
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

describe("LineChartCard", () => {
  it("renders loading state", () => {
    renderWithMantine(<LineChartCard loading />);
    expect(screen.getByText("Loading...")).toBeInTheDocument();
  });

  it("renders title, legend labels and alert text", () => {
    renderWithMantine(
      <LineChartCard
        title="Participation Trends"
        segments={[
          {
            key: "habitCheckins",
            label: "Habits",
            value: 0,
            dir: "flat",
            change: "0%",
          },
          {
            key: "communityPosts",
            label: "Posts",
            value: 0,
            dir: "flat",
            change: "0%",
          },
          {
            key: "moodCheckins",
            label: "Mood",
            value: 0,
            dir: "flat",
            change: "0%",
          },
        ]}
        chartData={[
          {
            month: "Jan",
            habitCheckins: 10,
            communityPosts: 20,
            moodCheckins: 30,
          },
        ]}
        alertText="⚠ test alert"
      />,
    );

    expect(screen.getByText("Participation Trends")).toBeInTheDocument();
    expect(screen.getAllByText("Habits").length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText("Posts").length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText("Mood").length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText("⚠ test alert")).toBeInTheDocument();
    expect(screen.getByTestId("line-chart")).toBeInTheDocument();
    expect(screen.getByText("Jan")).toBeInTheDocument();
    expect(screen.getByText("11%")).toBeInTheDocument();
    expect(screen.getByText("21%")).toBeInTheDocument();
    expect(screen.getByText("31%")).toBeInTheDocument();
  });

  it("handles empty segments without crashing", () => {
    renderWithMantine(<LineChartCard chartData={[]} segments={[]} />);
    expect(screen.getByTestId("line-chart")).toBeInTheDocument();
  });
});
