import React, { useEffect, useState } from "react";
import Chart from "chart.js/auto";

function VisualInsights() {
  const [caseName, setCaseName] = useState("");
  const [chartData, setChartData] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const fetchCaseData = async () => {
    if (!caseName.trim()) {
      setError("Please enter a case name.");
      return;
    }
    setLoading(true);
    setError("");

    try {
      const res = await fetch(`http://127.0.0.1:5000/analyze/${caseName}`);
      const result = await res.json();

      if (result.status === "success" && result.top_explanations) {
        const suspects = result.top_explanations.map((s) => s.display_name);
        const probabilities = result.top_explanations.map(
          (s) => (s.probability * 100).toFixed(2)
        );
        setChartData({ suspects, probabilities });
      } else {
        setError("No data found or analysis not complete.");
      }
    } catch (err) {
      setError("Error connecting to Flask server.");
    }
    setLoading(false);
  };

  // Draw charts
  useEffect(() => {
    if (!chartData.suspects) return;

    const renderChart = (id, type, label) => {
      const ctx = document.getElementById(id);
      if (!ctx) return;

      if (Chart.getChart(ctx)) {
        Chart.getChart(ctx).destroy();
      }

      new Chart(ctx, {
        type,
        data: {
          labels: chartData.suspects,
          datasets: [
            {
              label,
              data: chartData.probabilities,
              backgroundColor: [
                "#0077b6", "#00b4d8", "#90e0ef", "#48cae4", "#023e8a",
              ],
              borderColor: "#ffffff",
              borderWidth: 1,
              tension: 0.4,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            tooltip: { enabled: true },
          },
          scales:
            type === "bar" || type === "line"
              ? { y: { beginAtZero: true, max: 100, ticks: { color: "#ccc" } },
                  x: { ticks: { color: "#ccc" } } }
              : {},
        },
      });
    };

    renderChart("barChart", "bar", "Suspect Probability (%)");
    renderChart("pieChart", "pie", "Probability Distribution");
    renderChart("lineChart", "line", "Trend Over Suspects");
  }, [chartData]);

  return (
    <div style={styles.container}>
      <h2 style={styles.title}>📊 Case Analytics Dashboard</h2>
      <p style={{ color: "#aaa" }}>
        Enter a case name to visualize real-time forensic insights.
      </p>

      <div style={styles.inputContainer}>
        <input
          type="text"
          placeholder="Enter Case Name (e.g., RoseGardenMurder)"
          value={caseName}
          onChange={(e) => setCaseName(e.target.value)}
          style={styles.input}
        />
        <button
          onClick={fetchCaseData}
          disabled={loading}
          style={styles.button}
        >
          {loading ? "Analyzing..." : "Load Analytics"}
        </button>
      </div>

      {error && <p style={{ color: "red" }}>{error}</p>}

      {chartData.suspects && (
        <div style={styles.chartsContainer}>
          <div style={styles.row}>
            <div style={styles.chartBox}>
              <canvas id="barChart"></canvas>
            </div>
            <div style={styles.chartBox}>
              <canvas id="pieChart"></canvas>
            </div>
          </div>

          <div style={styles.row}>
            <div style={styles.chartBoxWide}>
              <canvas id="lineChart"></canvas>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

// 🎨 Styling
const styles = {
  container: {
    padding: "30px",
    textAlign: "center",
    color: "#fff",
    background: "#1b1b1b",
    minHeight: "100vh",
  },
  title: {
    fontSize: "24px",
    marginBottom: "10px",
  },
  inputContainer: {
    display: "flex",
    justifyContent: "center",
    gap: "10px",
    marginBottom: "20px",
  },
  input: {
    padding: "10px",
    borderRadius: "8px",
    border: "1px solid #555",
    width: "40%",
    background: "#2b2b2b",
    color: "white",
  },
  button: {
    padding: "10px 20px",
    background: "#0077b6",
    color: "white",
    border: "none",
    borderRadius: "8px",
    cursor: "pointer",
  },
  chartsContainer: {
    marginTop: "20px",
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    gap: "25px",
  },
  row: {
    display: "flex",
    justifyContent: "center",
    gap: "20px",
    flexWrap: "wrap",
  },
  chartBox: {
    width: "320px",
    height: "250px",
    background: "#222",
    borderRadius: "10px",
    padding: "10px",
  },
  chartBoxWide: {
    width: "700px",
    height: "250px",
    background: "#222",
    borderRadius: "10px",
    padding: "10px",
  },
};

export default VisualInsights;
