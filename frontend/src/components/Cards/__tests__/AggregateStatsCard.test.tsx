import { screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import AggregateStatsCard from "../AggregateStatsCard";
import { renderWithMantine } from "../../../test/renderWithMantine";

describe("AggregateStatsCard", () => {
  it("renders title and value", () => {
    renderWithMantine(
      <AggregateStatsCard title="Engagement Rate" value={75} unit="%" />,
    );

    expect(screen.getByText("Engagement Rate")).toBeInTheDocument();
    expect(screen.getByText("75%")).toBeInTheDocument();
  });

  it('shows "No data" when value is null', () => {
    renderWithMantine(<AggregateStatsCard value={null} />);
    expect(screen.getByText("No data")).toBeInTheDocument();
  });

  it("displays loading state", () => {
    const { container } = renderWithMantine(
      <AggregateStatsCard loading={true} />,
    );
    expect(container.querySelector(".mantine-Loader-root")).toBeInTheDocument();
    expect(screen.getByText("Loading...")).toBeInTheDocument();
  });

  it("shows positive change in green", () => {
    renderWithMantine(<AggregateStatsCard value={75} change={5} />);
    const changeText = screen.getByText("+5%");
    expect(changeText).toHaveStyle({ color: "#22c55e" });
  });

  it("shows negative change in red", () => {
    renderWithMantine(<AggregateStatsCard value={75} change={-10} />);
    const changeText = screen.getByText("-10%");
    expect(changeText).toHaveStyle({ color: "#ef4444" });
  });

  it('shows "No comparison data" when change is null', () => {
    renderWithMantine(<AggregateStatsCard value={75} change={null} />);
    expect(screen.getByText("No comparison data")).toBeInTheDocument();
  });

  it("renders default title and view insights button", () => {
    renderWithMantine(<AggregateStatsCard />);
    expect(screen.getByText("ENGAGEMENT RATE")).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /view insights/i }),
    ).toBeInTheDocument();
  });

  it("shows +0% for zero change", () => {
    renderWithMantine(<AggregateStatsCard value={88} change={0} />);
    expect(screen.getByText("+0%")).toBeInTheDocument();
  });
});
