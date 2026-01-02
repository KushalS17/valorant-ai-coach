import React, { useEffect, useRef, useState } from "react";
import anime from "animejs";
import { motion, AnimatePresence } from "framer-motion";
import LoadingScreen from "./components/LoadingScreen";
import Timeline from "./components/Timeline";
import StatsPanel from "./components/StatsPanel";

const WS_URL = "ws://127.0.0.1:8000/ws/live";

export default function App() {
  const [connected, setConnected] = useState(false);
  const [status, setStatus] = useState("waiting");
  const [feedback, setFeedback] = useState(null);
  const [history, setHistory] = useState([]);        // NEW — store past events
  const wsRef = useRef(null);

  // ------------------------------------------
  // Connect WS on mount
  // ------------------------------------------
  useEffect(() => {
    connectWS();
  }, []);

  // ------------------------------------------
  // Entrance animation
  // ------------------------------------------
  useEffect(() => {
    anime({
      targets: ".app-shell",
      opacity: [0, 1],
      translateY: [12, 0],
      duration: 700,
      easing: "easeOutQuad",
    });
  }, []);

  // ------------------------------------------
  // WebSocket connection with auto-retry
  // ------------------------------------------
  function connectWS() {
    try {
      const ws = new WebSocket(WS_URL);
      wsRef.current = ws;

      ws.onopen = () => {
        setConnected(true);
        console.log("[WS] Connected");
      };

      ws.onmessage = (e) => {
        try {
          const d = JSON.parse(e.data);
          console.log("[WS] message:", d);

          if (d.status) {
            // Update status text
            setStatus(d.status);

            // If feedback is ready, store it (backend sends 'feedback' not 'data')
            if (d.status === "feedback_ready" && d.feedback) {
              setFeedback(d.feedback);

              // Add to history list
              setHistory((prev) => [
                { timestamp: Date.now(), status: d.status, data: d.feedback },
                ...prev,
              ]);
            } else {
              // Add other status events to history
              setHistory((prev) => [
                { timestamp: Date.now(), status: d.status },
                ...prev,
              ]);
            }
          }

        } catch (err) {
          console.warn("Invalid JSON from WS:", err);
        }
      };

      ws.onclose = () => {
        setConnected(false);
        console.log("[WS] Closed — Reconnecting in 2 seconds...");
        setTimeout(connectWS, 2000);
      };

      ws.onerror = (err) => {
        console.warn("[WS] Error", err);
        ws.close();
      };
    } catch (err) {
      console.warn("[WS] Setup failed", err);
      setTimeout(connectWS, 2000);
    }
  }

  // ------------------------------------------
  // Manual TEST button — simulates real feedback
  // ------------------------------------------
  function sendLocalTest() {
    const FAKE = {
      status: "feedback_ready",
      data: {
        frames_count: 121,
        temporal_preds: {
          bad_crosshair: 0.52,
          poor_rotation: 0.32,
          ability_misuse: 0.71,
        },
        suggestion: {
          summary: "Late utility and inconsistent crosshair.",
          insights: [
            "Crosshair drops during strafes",
            "Rotation slow between A→B",
            "Utility often used reactively",
          ],
          recommendations: [
            "Hold crosshair at head level while moving",
            "Call rotations earlier",
            "Practice pre-utility usage on entry",
          ],
        },
      },
    };

    setStatus("feedback_ready");
    setFeedback(FAKE.data);

    setHistory((prev) => [
      { timestamp: Date.now(), data: FAKE.data },
      ...prev,
    ]);
  }

  // ------------------------------------------
  // UI RENDER
  // ------------------------------------------
  return (
    <div className="app-shell">
      <LoadingScreen connected={connected} />

      <header className="topbar">
        <div className="title">Valorant AI Coach</div>
        <div className="controls">
          <button className="btn" onClick={sendLocalTest}>
            Inject Test Event
          </button>
          <span className={`conn ${connected ? "on" : "off"}`}>
            {connected ? "Connected" : "Offline"}
          </span>
        </div>
      </header>

      <main className="main-grid">
        {/* LEFT PANEL — Status / Timeline */}
        <section className="left">
          <AnimatePresence mode="wait">
            <motion.div
              key={status}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ duration: 0.45 }}
            >
              <Timeline history={history} />
            </motion.div>
          </AnimatePresence>
        </section>

        {/* RIGHT PANEL — Feedback View */}
        <section className="right">
          <StatsPanel feedback={feedback} />
        </section>
      </main>

      <footer className="footer">
        <div>Valorant AI Coach · Local Build · {new Date().getFullYear()}</div>
      </footer>
    </div>
  );
}
