import axios from "axios";
import { useState } from "react";
import WordCloud3D from "./components/WordCloud3D.jsx";

const SAMPLE_LINKS = [
  "https://www.bbc.com/news",
  "https://www.reuters.com/",
  "https://www.indiatoday.in/"
];

export default function App() {
  const [url, setUrl] = useState(SAMPLE_LINKS[0]);
  const [loading, setLoading] = useState(false);
  const [words, setWords] = useState([]);
  const [error, setError] = useState("");

  const handleSearch = async () => {
    setLoading(true);
    setError("");
    try {
      const res = await axios.post("http://127.0.0.1:8000/analyze", { url });
      setWords(res.data.words || []);
    } catch (err) {
      setError(err.response?.data?.detail || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ display: "flex", height: "100vh" }}>
      <div
        style={{
          width: "320px",
          background: "#0f172a",
          color: "white",
          padding: "1rem",
          display: "flex",
          flexDirection: "column",
          gap: "1rem",
        }}
      >
        <h1 style={{ fontSize: "1.25rem", fontWeight: 600 }}>
          3D News Topic Cloud
        </h1>
        <p style={{ fontSize: "0.8rem", color: "#cbd5f5" }}>
          Enter a news/article URL and visualize its key topics in 3D.
        </p>
        <input
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          style={{
            padding: "0.5rem",
            borderRadius: "0.4rem",
            border: "1px solid #334155",
            background: "#1e293b",
            color: "white",
          }}
        />
        <button
          onClick={handleSearch}
          disabled={loading}
          style={{
            background: loading ? "#0f766e" : "#14b8a6",
            border: "none",
            borderRadius: "0.4rem",
            padding: "0.5rem 1rem",
            color: "white",
            fontWeight: 600,
            cursor: "pointer",
          }}
        >
          {loading ? "Searching..." : "Search"}
        </button>

        {SAMPLE_LINKS.map((link) => (
          <button
            key={link}
            onClick={() => setUrl(link)}
            style={{
              background: "transparent",
              border: "1px solid #334155",
              borderRadius: "0.4rem",
              padding: "0.25rem 0.5rem",
              color: "#e2e8f0",
              textAlign: "left",
              fontSize: "0.7rem",
              cursor: "pointer",
            }}
          >
            {link}
          </button>
        ))}

        {error && (
          <p style={{ color: "#f43f5e", fontSize: "0.75rem" }}>{error}</p>
        )}
      </div>

      <div style={{ flex: 1, background: "black" }}>
        <WordCloud3D words={words} />
      </div>
    </div>
  );
}
