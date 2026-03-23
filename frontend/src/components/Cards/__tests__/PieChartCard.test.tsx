import { screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import PieChartCard from "../PieChartCard";
import { renderWithMantine } from "../../../test/renderWithMantine";

vi.mock("@mantine/charts", () => ({
  DonutChart: ({ data }: any) => (
    <div data-testid="donut-chart">{data?.length ?? 0}</div>
  ),
}));

describe("PieChartCard", () => {
  it("shows loading state", () => {
    renderWithMantine(<PieChartCard loading />);
    expect(screen.queryByText("No data")).not.toBeInTheDocument();
  });

  it("shows no-data placeholder", () => {
    renderWithMantine(<PieChartCard data={[]} loading={false} />);
    expect(screen.getByText("No data")).toBeInTheDocument();
  });

  it("renders processed legend and percentages for data", () => {
    renderWithMantine(
      <PieChartCard
        data={[
          { name: "Stress", value: 60 },
          { name: "Sleep", value: 40 },
        ]}
      />,
    );

    expect(screen.getByTestId("donut-chart")).toBeInTheDocument();
    expect(screen.getByText("Stress")).toBeInTheDocument();
    expect(screen.getByText("Sleep")).toBeInTheDocument();
    expect(screen.getByText("60%")).toBeInTheDocument();
    expect(screen.getByText("40%")).toBeInTheDocument();
  });
});
