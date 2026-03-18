export function AnalyticsDashboard({ apiBase }) {
  const [data, setData] = React.useState(null);

  const load = async () => {
    const res = await fetch(`${apiBase}/analytics`);
    const json = await res.json();
    setData(json);
  };

  React.useEffect(() => {
    load();
  }, []);

  if (!data) {
    return React.createElement("section", { className: "panel" }, "Loading analytics...");
  }

  return React.createElement(
    "section",
    { className: "panel" },
    React.createElement("h2", null, "Transparency Analytics Dashboard"),
    React.createElement("div", { className: "stats-grid" },
      React.createElement("div", { className: "stat" }, React.createElement("h4", null, "Total Complaints"), React.createElement("strong", null, data.total_complaints)),
      React.createElement("div", { className: "stat" }, React.createElement("h4", null, "Resolution Rate"), React.createElement("strong", null, `${data.resolution_rate}%`)),
      React.createElement("div", { className: "stat" }, React.createElement("h4", null, "Avg Resolution Time"), React.createElement("strong", null, `${data.average_resolution_time_hours} hrs`)),
      React.createElement("div", { className: "stat" }, React.createElement("h4", null, "Active Clusters"), React.createElement("strong", null, data.active_clusters.cluster_detected ? "Yes" : "No"))
    ),
    data.active_clusters.cluster_detected && React.createElement("p", { className: "alert" }, data.active_clusters.message),
    React.createElement("h3", null, "Complaints Per Category"),
    React.createElement("ul", { className: "simple-list" },
      (data.complaints_per_category || []).map((item) => React.createElement("li", { key: item.category }, `${item.category}: ${item.count}`))
    ),
    React.createElement("h3", null, "Weekly Trend"),
    React.createElement("ul", { className: "simple-list" },
      (data.weekly_trend || []).map((item) => React.createElement("li", { key: String(item.day) }, `${item.day}: ${item.count}`))
    )
  );
}
