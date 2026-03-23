import { screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import RankedLabelsCard from "../RankedLabelsCard";
import { renderWithMantine } from "../../../test/renderWithMantine";

describe("RankedLabelsCard", () => {
  it("renders loading state", () => {
    renderWithMantine(<RankedLabelsCard loading />);
    expect(screen.getByText("Loading...")).toBeInTheDocument();
  });

  it("renders keywords and trend arrows", () => {
    renderWithMantine(
      <RankedLabelsCard
        keywords={[
          { rank: 1, keyword: "Burnout", trend: "up" },
          { rank: 2, keyword: "Sleep", trend: "down" },
          { rank: 3, keyword: "Exercise", trend: "up" },
        ]}
      />,
    );

    expect(screen.getByText("Burnout")).toBeInTheDocument();
    expect(screen.getByText("Sleep")).toBeInTheDocument();
    expect(screen.getByText("Exercise")).toBeInTheDocument();
    expect(screen.getAllByAltText("Up Arrow")).toHaveLength(2);
    expect(screen.getByAltText("Down Arrow")).toBeInTheDocument();
  });
});
