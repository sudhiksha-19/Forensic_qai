import React, { useState, useEffect } from "react";

function Login() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [remember, setRemember] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const existingUser = localStorage.getItem("user");
    if (existingUser) {
      window.location.href = "/dashboard";
    }
  }, []);

  const handleSubmit = (e) => {
    e.preventDefault();

    if (!username.trim() || !password.trim()) {
      setError("⚠ Please enter both username and password");
      return;
    }

    if (username === "admin" && password === "forensic123") {
      if (remember) {
        localStorage.setItem("user", username);
      } else {
        sessionStorage.setItem("user", username);
      }
      window.location.href = "/dashboard";
    } else {
      setError("❌ Invalid credentials. Try admin / forensic123");
    }
  };

  return (
    <div
      style={{
        height: "100vh",
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        background: "linear-gradient(135deg, #001f3f, #003566, #0077b6)",
        fontFamily: "Poppins, sans-serif",
        color: "white",
      }}
    >
      <div
        style={{
          background: "rgba(255,255,255,0.1)",
          padding: "40px",
          borderRadius: "15px",
          boxShadow: "0 8px 25px rgba(0,0,0,0.3)",
          backdropFilter: "blur(10px)",
          textAlign: "center",
          width: "350px",
          animation: "fadeIn 1s ease-in-out",
        }}
      >
        <h2 style={{ marginBottom: "15px", fontSize: "24px" }}>
          🕵️‍♂️ Forensic QAI Login
        </h2>
        <p style={{ marginBottom: "25px", fontSize: "14px", color: "#dcdcdc" }}>
          Access the AI Crime Investigation Dashboard
        </p>

        <form onSubmit={handleSubmit}>
          <input
            type="text"
            placeholder="Username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            style={inputStyle}
          />
          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            style={inputStyle}
          />
          <label style={rememberStyle}>
            <input
              type="checkbox"
              checked={remember}
              onChange={(e) => setRemember(e.target.checked)}
            />{" "}
            Remember me
          </label>
          <button type="submit" style={buttonStyle}>
            Login
          </button>
        </form>

        {error && (
          <p style={{ color: "#ffcccb", marginTop: "10px", transition: "0.3s" }}>
            {error}
          </p>
        )}

        <p style={{ marginTop: "20px", fontSize: "13px", color: "#ccc" }}>
          Forgot your password?{" "}
          <a href="#" style={linkStyle}>
            Reset here
          </a>
        </p>
      </div>
    </div>
  );
}

// 🎨 Styling constants
const inputStyle = {
  display: "block",
  width: "100%",
  padding: "10px",
  marginBottom: "15px",
  borderRadius: "8px",
  border: "none",
  outline: "none",
  background: "rgba(255,255,255,0.2)",
  color: "white",
  fontSize: "14px",
};

const buttonStyle = {
  width: "100%",
  padding: "10px",
  background: "#00b4d8",
  border: "none",
  borderRadius: "8px",
  color: "white",
  fontWeight: "bold",
  cursor: "pointer",
  transition: "0.3s ease",
};

const rememberStyle = {
  display: "block",
  textAlign: "left",
  marginBottom: "15px",
  fontSize: "13px",
  color: "#ccc",
};

const linkStyle = {
  color: "#00b4d8",
  textDecoration: "none",
};

export default Login;
