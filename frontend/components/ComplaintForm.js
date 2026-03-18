const categories = [
  "Water Supply",
  "Roads & Potholes",
  "Electricity",
  "Sanitation",
  "Public Health",
  "Street Lights",
  "Drainage",
];

export function ComplaintForm({ apiBase, onCreated }) {
  const [form, setForm] = React.useState({
    citizen_name: "",
    phone: "",
    location: "",
    latitude: "",
    longitude: "",
    category: categories[0],
    description: "",
    language: "English",
  });
  const [image, setImage] = React.useState(null);
  const [loading, setLoading] = React.useState(false);
  const [error, setError] = React.useState("");

  const detectGeo = () => {
    if (!navigator.geolocation) return;
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setForm((prev) => ({
          ...prev,
          latitude: String(pos.coords.latitude),
          longitude: String(pos.coords.longitude),
        }));
      },
      () => setError("Location permission denied or unavailable")
    );
  };

  const submit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      const data = new FormData();
      Object.entries(form).forEach(([k, v]) => data.append(k, v));
      data.append("channel", "Urban");
      if (image) data.append("image", image);

      const res = await fetch(`${apiBase}/complaint`, {
        method: "POST",
        body: data,
      });
      const json = await res.json();
      if (!res.ok) throw new Error(json.detail || "Failed to create complaint");

      onCreated(json);
      setForm({
        citizen_name: "",
        phone: "",
        location: "",
        latitude: "",
        longitude: "",
        category: categories[0],
        description: "",
        language: "English",
      });
      setImage(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return React.createElement(
    "section",
    { className: "panel" },
    React.createElement("h2", null, "Urban Complaint Portal"),
    React.createElement("p", { className: "subtext" }, "File issue with image, location, and category."),
    React.createElement(
      "form",
      { className: "grid-form", onSubmit: submit },
      React.createElement("input", {
        placeholder: "Citizen Name",
        value: form.citizen_name,
        onChange: (e) => setForm({ ...form, citizen_name: e.target.value }),
        required: true,
      }),
      React.createElement("input", {
        placeholder: "Phone (+91XXXXXXXXXX)",
        value: form.phone,
        onChange: (e) => setForm({ ...form, phone: e.target.value }),
        required: true,
      }),
      React.createElement("input", {
        placeholder: "Location / Ward",
        value: form.location,
        onChange: (e) => setForm({ ...form, location: e.target.value }),
      }),
      React.createElement("button", { type: "button", className: "ghost", onClick: detectGeo }, "Detect Geolocation"),
      React.createElement("input", {
        placeholder: "Latitude",
        value: form.latitude,
        onChange: (e) => setForm({ ...form, latitude: e.target.value }),
      }),
      React.createElement("input", {
        placeholder: "Longitude",
        value: form.longitude,
        onChange: (e) => setForm({ ...form, longitude: e.target.value }),
      }),
      React.createElement(
        "select",
        {
          value: form.category,
          onChange: (e) => setForm({ ...form, category: e.target.value }),
        },
        categories.map((c) => React.createElement("option", { key: c, value: c }, c))
      ),
      React.createElement(
        "select",
        {
          value: form.language,
          onChange: (e) => setForm({ ...form, language: e.target.value }),
        },
        ["Tamil", "Hindi", "Telugu", "English"].map((l) => React.createElement("option", { key: l, value: l }, l))
      ),
      React.createElement("textarea", {
        placeholder: "Describe the civic issue",
        value: form.description,
        onChange: (e) => setForm({ ...form, description: e.target.value }),
        required: true,
      }),
      React.createElement("input", {
        type: "file",
        accept: "image/png,image/jpeg,image/webp",
        onChange: (e) => setImage(e.target.files?.[0] || null),
      }),
      React.createElement("button", { type: "submit", className: "primary", disabled: loading }, loading ? "Submitting..." : "Create Ticket")
    ),
    error && React.createElement("p", { className: "error" }, error)
  );
}
