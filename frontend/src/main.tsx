import React, { useState } from "react";
import { createRoot } from "react-dom/client";
import { ChatWidget } from "./components/ChatWidget";
import "./styles.css";

function App() {
  const [mapIds, setMapIds] = useState<string[]>([]);
  return (
    <main className="shell">
      <section className="panel">
        <p className="eyebrow">Standard Chatbot UI</p>
        <h1>Dashboard-aware assistant</h1>
        <p className="lede">
          A reusable chat surface with citations, state handoff, and map-action hooks.
        </p>
        <div className="map-preview">
          <strong>Map action hook</strong>
          <span>{mapIds.length ? `${mapIds.length} records selected` : "No records selected yet"}</span>
        </div>
      </section>
      <ChatWidget apiBase="/api/v1" onShowOnMap={setMapIds} />
    </main>
  );
}

createRoot(document.getElementById("root")!).render(<App />);
