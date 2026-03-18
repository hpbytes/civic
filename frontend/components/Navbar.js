export function Navbar({ activeView, onSwitch }) {
  const tabs = [
    { id: "report", label: "Report Issue" },
    { id: "track", label: "Track Ticket" },
    { id: "analytics", label: "Public Analytics" },
    { id: "ivr", label: "Rural IVR Demo" },
  ];

  return React.createElement(
    "header",
    { className: "topbar" },
    React.createElement("div", { className: "brand" },
      React.createElement("h1", null, "CivicBridge"),
      React.createElement("p", null, "Inclusive Digital Transformation for Every Citizen")
    ),
    React.createElement(
      "nav",
      { className: "tabs" },
      tabs.map((tab) =>
        React.createElement(
          "button",
          {
            key: tab.id,
            className: activeView === tab.id ? "tab active" : "tab",
            onClick: () => onSwitch(tab.id),
          },
          tab.label
        )
      )
    )
  );
}
