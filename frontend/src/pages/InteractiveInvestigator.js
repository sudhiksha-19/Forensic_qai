import React, { useState, useEffect, useRef } from "react";

// 💬 Forensic AI Chat Investigator with Rapid-Fire Round
function InteractiveInvestigator() {
  const [messages, setMessages] = useState([
    {
      sender: "ai",
      text: "🕵️ Welcome Detective! Let's start the rapid-fire investigation. Describe your case in brief.",
    },
  ]);
  const [input, setInput] = useState("");
  const [caseName, setCaseName] = useState(`Case_${Date.now()}`);
  const [loading, setLoading] = useState(false);
  const [suspects, setSuspects] = useState([]);
  const [step, setStep] = useState(0);
  const chatEndRef = useRef(null);

  const rapidQuestions = [
    "🩸 Was there any blood or weapon found at the scene?",
    "🔪 Can you describe the murder weapon — knife, gun, hammer, or other?",
    "🧬 Were DNA or fingerprint reports available?",
    "🕓 What was the estimated time of the incident?",
    "🧤 Were there any gloves, footprints, or fingerprints near the body?",
    "🧾 Were any personal belongings or IDs found on the victim?",
    "🔥 Was there any sign of struggle or forced entry?",

   
    "🎥 Was there CCTV footage or eyewitnesses?",
    "👁️ Did anyone see or hear suspicious movements or voices nearby?",
    "🚗 Were any vehicles seen near the location around the crime time?",
    "📸 Were there any street cameras or security footage of the suspects?",

    
    "📱 Any GPS or phone location evidence?",
    "📶 Were there mobile tower or Bluetooth traces connecting a suspect to the scene?",
    "💻 Was there any hacking, call log deletion, or data tampering found?",
    "📲 Did any suspect contact the victim before or after the crime?",

    
    "🚶 Who were the main suspects or people present near the scene?",
    "🔍 Did any suspect have a known motive — money, revenge, jealousy, etc.?",
    "📅 Were the suspects’ timelines verified with alibis or witnesses?",
    "🕵️ Did any suspect act nervous, flee, or change their story after questioning?",
    "💬 Did any suspect confess, deny, or contradict their previous statement?",
    "🩹 Were there injuries, bruises, or blood stains on any suspect?",

    "⚗️ Did lab analysis find any matching DNA or chemical traces?",
    "🧪 Were there toxicology or drug reports related to the victim or suspects?",
    "🩺 Was there an autopsy confirming cause of death?",
    "💉 Were there injections, poison, or chemical substances involved?",

    
    "🌆 Where did the crime take place — indoors, outdoors, rural, or urban?",
    "🗺️ Were there signs of tampering at the scene — footprints, moved objects, erased evidence?",
    "🌙 Did the crime happen during night or day?",
    "🌧️ Were there weather conditions affecting visibility or traces (like rain)?",

    
    "💔 What was the relationship between the victim and suspects?",
    "💰 Were there recent financial transactions or disputes?",
    "🏠 Did any suspect visit the victim’s house recently?",
    "📖 Were there any threats, messages, or online chats between victim and suspect?",
    "🎭 Did anyone try to frame or falsely accuse another suspect?",

    
    "🚔 Did any suspect attempt to destroy or hide evidence?",
    "🧳 Did any suspect leave town or avoid questioning?",
    "📞 Who reported the crime to the police — suspect, witness, or outsider?",
    "🔇 Did any suspect go silent or refuse to cooperate during interrogation?",

    
    "🧠 Based on all this, who do you personally suspect the most?",
    "🧩 Do you want the AI to analyze and reveal the likely culprit now?",
]

  // Auto-scroll
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const addAIMessage = (text) => {
    setMessages((prev) => [...prev, { sender: "ai", text }]);
  };

  const sendMessage = async () => {
    if (!input.trim()) return;
    const userMessage = input.trim();
    setInput("");
    setMessages((prev) => [...prev, { sender: "user", text: userMessage }]);
    setLoading(true);

    try {
      const res = await fetch("http://127.0.0.1:5000/investigate_step", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ case_name: caseName, user_message: userMessage }),
      });

      const data = await res.json();

      if (data.status === "success") {
        addAIMessage(data.ai_message || "✅ Recorded.");

        if (data.done && data.suspects) {
          setSuspects(data.suspects);
          addAIMessage("🧠 Analysis complete! Here's what I found:");
        } else {
          // Move to next rapid-fire question
          setTimeout(() => {
            if (step < rapidQuestions.length) {
              addAIMessage(rapidQuestions[step]);
              setStep((prev) => prev + 1);
            } else {
              addAIMessage("🧩 That’s all the key data I needed. Analyzing suspects...");
            }
          }, 1000);
        }
      } else {
        addAIMessage("⚠️ Something went wrong. Try again.");
      }
    } catch (error) {
      addAIMessage("🚫 Server unreachable. Check backend connection.");
    }

    setLoading(false);
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter") sendMessage();
  };

  // UI
  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <h2>💬 Forensic Rapid-Fire Investigator</h2>
        <p style={{ color: "#ccc" }}>Case: {caseName}</p>
        <div style={styles.progressBar}>
          <div
            style={{
              ...styles.progressFill,
              width: `${(step / rapidQuestions.length) * 100}%`,
            }}
          />
        </div>
      </div>

      <div style={styles.chatBox}>
        {messages.map((msg, i) => (
          <div
            key={i}
            style={{
              ...styles.message,
              alignSelf: msg.sender === "user" ? "flex-end" : "flex-start",
              background: msg.sender === "user" ? "#0077b6" : "#2b2b2b",
              color: msg.sender === "user" ? "#fff" : "#ddd",
              animation: "fadeIn 0.5s ease",
            }}
          >
            {msg.text}
          </div>
        ))}
        {loading && (
          <p style={{ color: "#999", fontStyle: "italic" }}>🤔 QAI is analyzing...</p>
        )}
        <div ref={chatEndRef} />
      </div>

      <div style={styles.inputBox}>
        <input
          type="text"
          placeholder="Type your response..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          style={styles.input}
        />
        <button
          onClick={sendMessage}
          style={{ ...styles.button, opacity: loading ? 0.6 : 1 }}
          disabled={loading}
        >
          {loading ? "..." : "Send"}
        </button>
      </div>

      {suspects.length > 0 && (
        <div style={styles.results}>
          <h3>🧠 Final AI Analysis</h3>
          {suspects.map((s, i) => (
            <div key={i} style={styles.suspectCard}>
              <b>{s.suspect}</b> — Probability: <b>{s.probability}%</b>
              <ul>
                {s.explanation.map((e, j) => (
                  <li key={j}>{e}</li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      )}

      <style>
        {`
        @keyframes fadeIn {
          from { opacity: 0; transform: translateY(10px); }
          to { opacity: 1; transform: translateY(0); }
        }
        `}
      </style>
    </div>
  );
}

// -------- STYLES --------
const styles = {
  container: {
    background: "linear-gradient(135deg, #0f2027, #203a43, #2c5364)",
    color: "white",
    minHeight: "100vh",
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    padding: "20px",
    fontFamily: "Poppins, sans-serif",
  },
  header: {
    textAlign: "center",
    marginBottom: "10px",
  },
  chatBox: {
    width: "80%",
    height: "60vh",
    background: "rgba(0,0,0,0.3)",
    borderRadius: "10px",
    padding: "15px",
    overflowY: "auto",
    display: "flex",
    flexDirection: "column",
    marginBottom: "15px",
    boxShadow: "0 0 10px rgba(0,0,0,0.4)",
  },
  message: {
    maxWidth: "70%",
    padding: "10px 15px",
    borderRadius: "15px",
    marginBottom: "8px",
    lineHeight: "1.4em",
  },
  inputBox: {
    display: "flex",
    gap: "10px",
    width: "80%",
    marginBottom: "20px",
  },
  input: {
    flex: 1,
    padding: "10px",
    borderRadius: "8px",
    border: "none",
    background: "rgba(255,255,255,0.15)",
    color: "white",
    fontSize: "15px",
  },
  button: {
    background: "#3a86ff",
    color: "white",
    border: "none",
    borderRadius: "8px",
    padding: "10px 15px",
    cursor: "pointer",
    fontWeight: "bold",
    boxShadow: "0 0 10px rgba(58,134,255,0.5)",
  },
  results: {
    width: "80%",
    background: "rgba(255,255,255,0.1)",
    borderRadius: "10px",
    padding: "15px",
    marginTop: "10px",
  },
  suspectCard: {
    background: "rgba(0,0,0,0.3)",
    padding: "10px",
    borderRadius: "8px",
    marginBottom: "10px",
  },
  progressBar: {
    width: "80%",
    height: "8px",
    background: "#333",
    borderRadius: "5px",
    margin: "10px auto",
  },
  progressFill: {
    height: "100%",
    background: "#3a86ff",
    borderRadius: "5px",
    transition: "width 0.5s ease",
  },
};

export default InteractiveInvestigator;
