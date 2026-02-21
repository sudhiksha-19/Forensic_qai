function TextCaseAnalyzer() {
  const [description, setDescription] = useState("");
  const [result, setResult] = useState(null);

  const analyzeText = async () => {
    const res = await fetch("http://127.0.0.1:5000/text_analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ description }),
    });
    const data = await res.json();
    setResult(data);
  };

  return (
    <div className="text-analyzer">
      <h2>🕵️ Text-based Case Analyzer</h2>
      <textarea
        rows="6"
        placeholder="Enter full case description..."
        value={description}
        onChange={(e) => setDescription(e.target.value)}
      />
      <button onClick={analyzeText}>Analyze Case</button>

      {result && (
        <div className="result-box">
          <h3>🔮 Predicted Probability: {Math.round(result.predicted_probability * 100)}%</h3>
          <ul>
            {result.explanation.map((e, i) => (
              <li key={i}>{e}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
