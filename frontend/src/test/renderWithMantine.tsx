import { MantineProvider } from "@mantine/core";
import { render } from "@testing-library/react";
import type { ReactNode } from "react";
import { MemoryRouter } from "react-router-dom";
import { InsightsPopupProvider } from "../context/InsightsPopup.context";

export const renderWithMantine = (ui: ReactNode) =>
  render(
    <MemoryRouter>
      <InsightsPopupProvider>
        <MantineProvider>{ui}</MantineProvider>
      </InsightsPopupProvider>
    </MemoryRouter>,
  );
