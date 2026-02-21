import React, { useEffect, useState } from "react";

function Profile() {
  const [user, setUser] = useState("");
  const [stats, setStats] = useState({ total: 0, successful: 0, pending: 0 });

  useEffect(() => {
    // Load user from localStorage
    const username = localStorage.getItem("user") || "Investigator";
    setUser(username);

    // Demo stats (replace with backend data later)
    setStats({ total: 12, successful: 8, pending: 4 });
  }, []);

  const handleLogout = () => {
    localStorage.removeItem("user");
    window.location.href = "/";
  };

  return (
    <div style={{ padding: "30px" }}>
      <h2>👤 Investigator Profile</h2>
      <div
        style={{
          background: "#fff",
          padding: "20px",
          borderRadius: "10px",
          boxShadow: "0 4px 10px rgba(0,0,0,0.1)",
          maxWidth: "600px",
        }}
      >
        <h3>{user}</h3>
        <p>Role: Forensic Data Analyst</p>
        <p>Member since: 2025</p>

        <hr />
        <h4>📊 Case Statistics</h4>
        <ul>
          <li>Total Cases Analyzed: {stats.total}</li>
          <li>Successful Deductions: {stats.successful}</li>
          <li>Pending Reports: {stats.pending}</li>
        </ul>

        <div style={{ marginTop: "20px" }}>
          <button
            style={{
              background: "#007bff",
              color: "white",
              padding: "10px 15px",
              borderRadius: "8px",
              border: "none",
              cursor: "pointer",
            }}
          >
            Download Report
          </button>
          <button
            onClick={handleLogout}
            style={{
              marginLeft: "15px",
              background: "red",
              color: "white",
              padding: "10px 15px",
              borderRadius: "8px",
              border: "none",
              cursor: "pointer",
            }}
          >
            Logout
          </button>
        </div>
      </div>
    </div>
  );
}

export default Profile;
