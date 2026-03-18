export function TicketTracker({ apiBase }) {
  const [ticketId, setTicketId] = React.useState("");
  const [ticket, setTicket] = React.useState(null);
  const [allTickets, setAllTickets] = React.useState([]);
  const [filter, setFilter] = React.useState("all");
  const [error, setError] = React.useState("");

  const loadAll = async () => {
    const url = filter === "all" ? `${apiBase}/complaints` : `${apiBase}/complaints?status=${encodeURIComponent(filter)}`;
    const res = await fetch(url);
    const json = await res.json();
    setAllTickets(json.items || []);
  };

  React.useEffect(() => {
    loadAll();
  }, [filter]);

  const search = async () => {
    setError("");
    try {
      const res = await fetch(`${apiBase}/complaint/${encodeURIComponent(ticketId)}`);
      const json = await res.json();
      if (!res.ok) throw new Error(json.detail || "Ticket not found");
      setTicket(json);
    } catch (err) {
      setTicket(null);
      setError(err.message);
    }
  };

  return React.createElement(
    "section",
    { className: "panel" },
    React.createElement("h2", null, "Ticket Tracker"),
    React.createElement("div", { className: "inline" },
      React.createElement("input", {
        placeholder: "Enter ticket ID (CB-2026-XXXX)",
        value: ticketId,
        onChange: (e) => setTicketId(e.target.value),
      }),
      React.createElement("button", { className: "primary", onClick: search }, "Track")
    ),
    error && React.createElement("p", { className: "error" }, error),
    ticket && React.createElement("article", { className: "card" },
      React.createElement("h3", null, ticket.ticket_id),
      React.createElement("p", null, `Status: ${ticket.status}`),
      React.createElement("p", null, `Category: ${ticket.category}`),
      React.createElement("p", null, `Department: ${ticket.department}`),
      React.createElement("p", null, `Urgency: ${ticket.urgency}`),
      React.createElement("p", null, `Description: ${ticket.description}`)
    ),
    React.createElement("div", { className: "inline" },
      React.createElement("h3", null, "All Complaints"),
      React.createElement("select", { value: filter, onChange: (e) => setFilter(e.target.value) },
        React.createElement("option", { value: "all" }, "All"),
        React.createElement("option", { value: "Pending" }, "Pending"),
        React.createElement("option", { value: "In Progress" }, "In Progress"),
        React.createElement("option", { value: "Resolved" }, "Resolved")
      )
    ),
    React.createElement("div", { className: "table" },
      allTickets.map((row) => React.createElement("div", { className: "table-row", key: row.ticket_id },
        React.createElement("span", null, row.ticket_id),
        React.createElement("span", null, row.category),
        React.createElement("span", null, row.status),
        React.createElement("span", null, row.department)
      ))
    )
  );
}
