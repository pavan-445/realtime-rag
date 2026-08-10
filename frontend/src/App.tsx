import { useState } from "react";

// Point this at the backend. In production set VITE_API_URL to the
// Cloud Run service URL.
const API = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

export default function App() {
  const [query, setQuery] = useState("");
  const [answer, setAnswer] = useState("");
  const [sources, setSources] = useState<string[]>([]);
  const [streaming, setStreaming] = useState(false);

  function ask() {
    if (!query.trim() || streaming) return;
    setAnswer("");
    setSources([]);
    setStreaming(true);

    // EventSource gives us the live token stream over Server-Sent Events.
    const url = `${API}/chat?q=${encodeURIComponent(query)}`;
    const es = new EventSource(url);

    es.addEventListener("sources", (e) => {
      setSources(JSON.parse((e as MessageEvent).data));
    });

    es.onmessage = (e) => {
      // Each message is one token, appended as it arrives.
      setAnswer((prev) => prev + JSON.parse(e.data));
    };

    es.addEventListener("done", () => {
      es.close();
      setStreaming(false);
    });

    es.onerror = () => {
      es.close();
      setStreaming(false);
    };
  }

  return (
    <main style={{ maxWidth: 640, margin: "3rem auto", fontFamily: "system-ui" }}>
      <h1>Realtime RAG Assistant</h1>
      <div style={{ display: "flex", gap: 8 }}>
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && ask()}
          placeholder="Ask about the documents..."
          style={{ flex: 1, padding: 10, fontSize: 16 }}
        />
        <button onClick={ask} disabled={streaming} style={{ padding: "10px 18px" }}>
          {streaming ? "..." : "Ask"}
        </button>
      </div>

      {sources.length > 0 && (
        <p style={{ color: "#555", fontSize: 14 }}>
          sources: {sources.join(", ")}
        </p>
      )}

      <div style={{ whiteSpace: "pre-wrap", marginTop: 16, lineHeight: 1.5 }}>
        {answer}
      </div>
    </main>
  );
}
