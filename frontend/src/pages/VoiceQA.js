import React, { useState, useRef } from "react";

export default function VoiceQA() {
  const [question, setQuestion] = useState("");
  const [response, setResponse] = useState("");
  const [isListening, setIsListening] = useState(false);
  const recognitionRef = useRef(null);

  // Start listening (speech to text)
  const startListening = () => {
    if (!("webkitSpeechRecognition" in window)) {
      alert("Speech recognition not supported in this browser.");
      return;
    }
    const recognition = new window.webkitSpeechRecognition();
    recognition.lang = "en-US";
    recognition.continuous = false;
    recognition.interimResults = false;

    recognition.onstart = () => setIsListening(true);
    recognition.onend = () => setIsListening(false);
    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      setQuestion(transcript);
      sendQuestion(transcript);
    };

    recognitionRef.current = recognition;
    recognition.start();
  };

  // Fetch from backend QA route
  const sendQuestion = async (query) => {
    try {
      const res = await fetch("http://127.0.0.1:5000/qa_assist", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: query }),
      });
      const data = await res.json();
      if (data.status === "success") {
        setResponse(`${data.answer} ${data.follow_up}`);
        speakText(data.answer);
      } else {
        setResponse(data.message);
      }
    } catch (err) {
      setResponse("Server error or not reachable.");
    }
  };

  // AI speech output
  const speakText = (text) => {
    const synth = window.speechSynthesis;
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = "en-US";
    synth.speak(utter);
  };

  return (
    <div style={{ padding: "30px", maxWidth: "700px", margin: "auto" }}>
      <h2>🎙️ Voice-Enabled Forensic Q&A</h2>
      <p>Ask me any forensic concept — I’ll explain and speak back!</p>

      <button
        onClick={startListening}
        style={{
          backgroundColor: isListening ? "red" : "green",
          color: "white",
          padding: "10px 20px",
          border: "none",
          borderRadius: "8px",
          cursor: "pointer",
        }}
      >
        {isListening ? "Listening..." : "🎤 Ask a Question"}
      </button>

      <h4 style={{ marginTop: "20px" }}>Recognized Question:</h4>
      <p>{question || "Say something like 'Explain DNA evidence'..."}</p>

      <h4 style={{ marginTop: "20px" }}>AI Response:</h4>
      <div
        style={{
          background: "#f0f0f0",
          borderRadius: "8px",
          padding: "15px",
          marginTop: "10px",
        }}
      >
        {response || "Awaiting question..."}
      </div>
    </div>
  );
}
