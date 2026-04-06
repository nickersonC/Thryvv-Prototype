import React from "react";
import ReactDOM from "react-dom/client";
import { MantineProvider } from "@mantine/core";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import "@mantine/core/styles.css";
import "@mantine/charts/styles.css";
import "./index.css";
import App from "./App.jsx";
import { TimeIntervalProvider } from "./context/TimeInterval.context";
import { InsightsPopupProvider } from "./context/InsightsPopup.context";

const queryClient = new QueryClient();

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <TimeIntervalProvider>
        <InsightsPopupProvider>
          <MantineProvider>
            <App />
          </MantineProvider>
        </InsightsPopupProvider>
      </TimeIntervalProvider>
    </QueryClientProvider>
  </React.StrictMode>,
);
