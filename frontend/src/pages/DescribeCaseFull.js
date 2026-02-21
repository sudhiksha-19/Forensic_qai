import React, { useState, useEffect } from "react";
import Chart from "chart.js/auto";

function DescribeCaseFull() {
  const [description, setDescription] = useState("");
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [caseName, setCaseName] = useState("");
  const [uploadMessage, setUploadMessage] = useState("");

  const handleAnalyze = async () => {
    setError("");
    setData(null);
    setUploadMessage("");

    try {
      const res = await fetch("http://127.0.0.1:5000/describe_case_full", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ description }),
      });

      const result = await res.json();
      if (result.status === "success") {
        setData(result);
        setCaseName(`Case_${Date.now()}`);
      } else {
        setError(result.message || "Analysis failed");
      }
    } catch (err) {
      setError("Server not reachable or internal error.");
    }
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!caseName) {
      setUploadMessage("Analyze a case first to generate a name.");
      return;
    }

    const formData = new FormData(e.target);
    formData.append("case_name", caseName);

    try {
      const res = await fetch("http://127.0.0.1:5000/upload_case_evidence", {
        method: "POST",
        body: formData,
      });

      const result = await res.json();
      setUploadMessage(result.message);
    } catch (err) {
      setUploadMessage("Error uploading evidence files.");
    }
  };

  // Chart rendering
  useEffect(() => {
    if (data?.suspects?.length) {
      const ctx = document.getElementById("probChart");
      if (!ctx) return;
      new Chart(ctx, {
        type: "bar",
        data: {
          labels: data.suspects.map((s) => s.suspect),
          datasets: [
            {
              label: "Suspect Probability (%)",
              data: data.suspects.map((s) => s.probability),
              backgroundColor: "rgba(75, 192, 192, 0.6)",
              borderColor: "rgba(75, 192, 192, 1)",
              borderWidth: 1,
            },
          ],
        },
        options: {
          scales: {
            y: {
              beginAtZero: true,
              max: 100,
            },
          },
        },
      });
    }
  }, [data]);

  return (
    <div style={{ padding: "30px", maxWidth: "900px", margin: "auto" }}>
      <h2>🧩 AI Case Analyzer Dashboard</h2>
      <textarea
        rows="6"
        style={{ width: "100%", padding: "10px", marginTop: "10px" }}
        placeholder="Describe the case — e.g., Blood on knife, John seen near CCTV at night, no alibi..."
        value={description}
        onChange={(e) => setDescription(e.target.value)}
      />
      <button onClick={handleAnalyze} style={{ marginTop: "10px" }}>
        Analyze Case
      </button>

      {error && <p style={{ color: "red", marginTop: "10px" }}>{error}</p>}

      {data && (
        <div style={{ marginTop: "30px" }}>
          <h3>🧠 Case Probability: {data.case_probability}%</h3>
          <h4>🕵️ Suspect Ranking:</h4>

          {data.suspects.map((s, i) => (
            <div
              key={i}
              style={{
                border: "1px solid #ccc",
                borderRadius: "8px",
                padding: "15px",
                marginBottom: "10px",
                background: "#fafafa",
              }}
            >
              <h4>{s.suspect}</h4>
              <p>
                Probability: <b>{s.probability}%</b>
              </p>
              <ul>
                {s.explanation.map((e, j) => (
                  <li key={j}>{e}</li>
                ))}
              </ul>
            </div>
          ))}

          <div style={{ marginTop: "30px" }}>
            <h4>📊 Probability Comparison</h4>
            <canvas id="probChart" width="400" height="200"></canvas>
          </div>

          <div style={{ marginTop: "40px" }}>
            <h3>📁 Add Evidence (Optional)</h3>
            <form onSubmit={handleUpload}>
              <label>Blood Report:</label>
              <input type="file" name="blood_report.csv" accept=".csv" /> <br />
              <label>Evidence / Alibi Report:</label>
              <input type="file" name="evidence.csv" accept=".csv" /> <br />
              <label>CCTV Summary:</label>
              <input type="file" name="cctv_summary.csv" accept=".csv" /> <br />
              <button type="submit" style={{ marginTop: "10px" }}>
                Upload Evidence
              </button>
            </form>
            {uploadMessage && (
              <p style={{ marginTop: "10px", color: "green" }}>{uploadMessage}</p>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

export default DescribeCaseFull;
