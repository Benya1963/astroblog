function App() {
  return (
    <div style={{ fontFamily: "sans-serif", maxWidth: 600, margin: "60px auto", padding: "0 24px" }}>
      <h1 style={{ fontSize: 28, fontWeight: 700 }}>AstroCalc API</h1>
      <p style={{ color: "#555", marginTop: 8 }}>
        Сервис астрологических расчётов работает.
      </p>
      <div style={{ marginTop: 32, background: "#f4f4f4", borderRadius: 8, padding: 20 }}>
        <p style={{ margin: 0, fontWeight: 600 }}>Эндпоинт:</p>
        <code style={{ display: "block", marginTop: 8, wordBreak: "break-all" }}>
          POST /calc
        </code>
        <p style={{ margin: "16px 0 8px", fontWeight: 600 }}>Пример запроса:</p>
        <pre style={{ margin: 0, fontSize: 13, overflowX: "auto" }}>{`{
  "name": "Анна",
  "birth_date": "1990-03-15",
  "birth_time": "10:30",
  "city": "Москва",
  "focus": "both"
}`}</pre>
      </div>
      <p style={{ marginTop: 24, color: "#888", fontSize: 13 }}>
        Материал носит информационно-развлекательный характер.
      </p>
    </div>
  );
}

export default App;
