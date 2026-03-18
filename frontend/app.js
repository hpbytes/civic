import { Navbar } from "./components/Navbar.js";
import { ComplaintForm } from "./components/ComplaintForm.js";
import { TicketTracker } from "./components/TicketTracker.js";
import { AnalyticsDashboard } from "./components/AnalyticsDashboard.js";
import { IVRSimulation } from "./components/IVRSimulation.js";

import React from "https://esm.sh/react@18.2.0";
import ReactDOM from "https://esm.sh/react-dom@18.2.0/client";

window.React = React;

const API_BASE = "http://localhost:8000";

function App() {
  const [activeView, setActiveView] = React.useState("report");
  const [lastCreated, setLastCreated] = React.useState(null);

  const panel =
    activeView === "report"
      ? React.createElement(ComplaintForm, { apiBase: API_BASE, onCreated: setLastCreated })
      : activeView === "track"
        ? React.createElement(TicketTracker, { apiBase: API_BASE })
        : activeView === "analytics"
          ? React.createElement(AnalyticsDashboard, { apiBase: API_BASE })
          : React.createElement(IVRSimulation, { apiBase: API_BASE });

  return React.createElement(
    "div",
    { className: "app-shell" },
    React.createElement("div", { className: "bg-glow" }),
    React.createElement(Navbar, { activeView, onSwitch: setActiveView }),
    lastCreated && React.createElement("section", { className: "toast" },
      `Ticket ${lastCreated.ticket_id} created | ${lastCreated.category} | ${lastCreated.department}`
    ),
    panel
  );
}

const root = ReactDOM.createRoot(document.getElementById("root"));
root.render(React.createElement(App));
