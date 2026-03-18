export function IVRSimulation({ apiBase }) {
  const [digits, setDigits] = React.useState("1");
  const [name, setName] = React.useState("Ravi");
  const [village, setVillage] = React.useState("Adyar");
  const [speech, setSpeech] = React.useState("No water supply for 5 days in our street");
  const [days, setDays] = React.useState("5");
  const [result, setResult] = React.useState(null);

  const submit = async () => {
    const form = new FormData();
    form.append("Digits", digits);
    form.append("CallerName", name);
    form.append("Village", village);
    form.append("SpeechResult", speech);
    form.append("DaysIssueExists", days);
    form.append("From", "+919999999999");

    const res = await fetch(`${apiBase}/ivr/call`, { method: "POST", body: form });
    const json = await res.json();
    setResult(json);
  };

  return React.createElement(
    "section",
    { className: "panel" },
    React.createElement("h2", null, "Rural IVR Simulation"),
    React.createElement("p", { className: "subtext" }, "Simulate toll-free call flow: language, name, village, issue, follow-up."),
    React.createElement("div", { className: "grid-form" },
      React.createElement("select", { value: digits, onChange: (e) => setDigits(e.target.value) },
        React.createElement("option", { value: "1" }, "1 Tamil"),
        React.createElement("option", { value: "2" }, "2 Hindi"),
        React.createElement("option", { value: "3" }, "3 Telugu"),
        React.createElement("option", { value: "4" }, "4 English")
      ),
      React.createElement("input", { value: name, onChange: (e) => setName(e.target.value), placeholder: "Caller Name" }),
      React.createElement("input", { value: village, onChange: (e) => setVillage(e.target.value), placeholder: "Village" }),
      React.createElement("input", { value: days, onChange: (e) => setDays(e.target.value), placeholder: "Days issue exists" }),
      React.createElement("textarea", { value: speech, onChange: (e) => setSpeech(e.target.value), placeholder: "Voice transcript" }),
      React.createElement("button", { className: "primary", onClick: submit }, "Submit IVR Complaint")
    ),
    result && React.createElement("pre", { className: "result" }, JSON.stringify(result, null, 2))
  );
}
