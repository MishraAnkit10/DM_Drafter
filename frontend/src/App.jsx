import { useState } from "react";
import InputForm from "./components/InputForm.jsx";
import ChatWindow from "./components/ChatWindow.jsx";

const API_URL = import.meta.env.VITE_API_URL || "";

export default function App() {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [lastRequest, setLastRequest] = useState(null);

  const generateDM = async (params) => {
    setLoading(true);
    setError("");
    setLastRequest(params);

    try {
      const res = await fetch(`${API_URL}/api/generate-dm`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(params),
      });

      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        throw new Error(
          data.detail || `Server error (${res.status}). Please try again.`
        );
      }

      const data = await res.json();
      setMessages((prev) => [
        {
          dm: data.dm,
          message_type: data.message_type,
          tone: data.tone,
        },
        ...prev,
      ]);
    } catch (err) {
      setError(err.message || "Something went wrong. Check your connection and try again.");
    } finally {
      setLoading(false);
    }
  };

  const handleRegenerate = () => {
    if (lastRequest) {
      generateDM(lastRequest);
    }
  };

  return (
    <div className="app-container">
      <header className="app-header">
        <h1>DM Drafter</h1>
        <p>Paste a job description. Get a personalized cold outreach message.</p>
      </header>

      <InputForm onGenerate={generateDM} loading={loading} />

      {error && <div className="error-banner">{error}</div>}

      <ChatWindow
        messages={messages}
        onRegenerate={handleRegenerate}
        loading={loading}
      />
    </div>
  );
}
