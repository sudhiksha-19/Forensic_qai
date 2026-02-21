import React, { useEffect } from "react";
import { Link, Outlet, useNavigate } from "react-router-dom";
import "../Dashboard.css";

function Dashboard() {
  const navigate = useNavigate();

  // 🧠 Redirect to login if user not found
  useEffect(() => {
    const user = localStorage.getItem("user") || sessionStorage.getItem("user");
    if (!user) {
      navigate("/");
    }
  }, [navigate]);

  // 🚪 Logout clears stored user and returns to login
  const handleLogout = () => {
    localStorage.removeItem("user");
    sessionStorage.removeItem("user");
    navigate("/");
  };

  return (
    <div className="dashboard">
      <aside className="sidebar">
        <h2>🧠 Forensic QAI</h2>
        <nav>
          <Link to="describe">🧩 Describe Case</Link>
          <Link to="qa">💬 Interactive QA</Link>
          <Link to="visuals">📊 Visual Insights</Link>
          <Link to="profile">👤 Profile</Link>
          <Link to="ineraction">👤Interactivesession</Link>
        </nav>

        <button className="logout-btn" onClick={handleLogout}>
          🚪 Logout
        </button>
      </aside>

      <main className="content">
        <Outlet />
      </main>
    </div>
  );
}

export default Dashboard;
