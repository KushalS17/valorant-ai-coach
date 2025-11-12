import React, { useEffect, useRef, useState } from "react";
import anime from "animejs";

const WS_URL = "ws://localhost:8000/ws/live";

export default function App() {
  const [loggedIn, setLoggedIn] = useState(false);
  const [player, setPlayer] = useState("");
  const [connected, setConnected] = useState(false);
  const [status, setStatus] = useState("waiting");
  const [feedback, setFeedback] = useState(null);
  const wsRef = useRef(null);

  useEffect(() => {
    if (!loggedIn) return;
    const ws = new WebSocket(WS_URL);
    wsRef.current = ws;
    ws.onopen = () => setConnected(true);
    ws.onmessage = (ev) => {
      try {
        const data = JSON.parse(ev.data);
        if (data.status) setStatus(data.status);
        if (data.feedback) {
          setFeedback(data.feedback);
          // animate
          anime({
            targets: ".feedback",
            translateY: [-10, 0],
            opacity: [0, 1],
            duration: 700,
            easing: "easeOutElastic(1, .6)",
          });
        }
      } catch (e) {
        console.error("WS parse", e);
      }
    };
    ws.onclose = () => setConnected(false);
    ws.onerror = () => setConnected(false);
    return () => ws.close();
  }, [loggedIn]);

  const handleLogin = (e) => {
    e.preventDefault();
    if (!player.trim()) return;
    setLoggedIn(true);
  };

  const statusText = {
    waiting: "⌛ Waiting for match...",
    recording_started: "🎬 Recording in progress...",
    analyzing: "🧠 Analyzing round...",
    feedback_ready: "✅ Feedback ready!"
  }[status] || status;

  return (
    <div className="app">
      {!loggedIn ? (
        <div className="card login">
          <h1>Valorant AI Coach</h1>
          <p>Local-only assistant for practice sessions</p>
          <form onSubmit={handleLogin}>
            <input placeholder="Player name" value={player} onChange={e => setPlayer(e.target.value)} />
            <button>Start</button>
          </form>
          <small>Make sure backend is running: <code>http://127.0.0.1:8000</code></small>
        </div>
      ) : (
        <div className="dashboard">
          <header className="hdr">
            <div className="brand">Valorant AI Coach</div>
            <div className="status">
              <div className={`dot ${status}`}></div>
              <div>{statusText}</div>
              <div className={`conn ${connected ? "ok":"bad"}`}>{connected ? "WS connected" : "WS disconnected"}</div>
            </div>
          </header>

          <main className="main">
            <section className="panel">
              <h2>Live</h2>
              <p>{statusText}</p>
            </section>

            <section className="panel feedback">
              <h2>Coach Feedback</h2>
              {feedback ? (
                <div className="feedback-text">{feedback}</div>
              ) : (
                <div className="empty">No feedback yet — play a round</div>
              )}
            </section>
          </main>

          <footer className="footer">Local-only • OpenAI must be configured in backend .env</footer>
        </div>
      )}
    </div>
  );
}
