import { useState } from "react";

export default function MessageCard({ dm, messageType, tone, onRegenerate, loading }) {
  const [copied, setCopied] = useState(false);

  // For emails, split subject line from body
  let subjectLine = null;
  let body = dm;

  if (messageType === "Email") {
    const lines = dm.split("\n");
    const subjectIdx = lines.findIndex((l) =>
      l.toLowerCase().startsWith("subject:")
    );
    if (subjectIdx !== -1) {
      subjectLine = lines[subjectIdx].replace(/^subject:\s*/i, "").trim();
      body = lines
        .filter((_, i) => i !== subjectIdx)
        .join("\n")
        .trim();
    }
  }

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(dm);
      setCopied(true);
      setTimeout(() => setCopied(false), 2500);
    } catch {
      // Fallback for older browsers
      const ta = document.createElement("textarea");
      ta.value = dm;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      document.body.removeChild(ta);
      setCopied(true);
      setTimeout(() => setCopied(false), 2500);
    }
  };

  return (
    <div className="message-card">
      <div className="message-card-header">
        <div style={{ display: "flex", gap: "0.5rem" }}>
          <span className="badge">{messageType}</span>
          <span className="badge" style={{ opacity: 0.7 }}>
            {tone}
          </span>
        </div>
        <div className="message-card-actions">
          <button
            className="btn btn-secondary"
            onClick={onRegenerate}
            disabled={loading}
          >
            {loading ? "…" : "↻ Regenerate"}
          </button>
          <button className="btn btn-secondary" onClick={handleCopy}>
            {copied ? "✓ Copied!" : "⧉ Copy"}
          </button>
        </div>
      </div>

      {subjectLine && (
        <div className="subject-line">
          <strong>Subject:</strong> {subjectLine}
        </div>
      )}

      <div className="message-body">{body}</div>

      {copied && <div className="toast success">Copied to clipboard</div>}
    </div>
  );
}
