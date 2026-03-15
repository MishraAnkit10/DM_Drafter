import { useState } from "react";
import FileUpload from "./FileUpload.jsx";

export default function InputForm({ onGenerate, loading }) {
  const [jdText, setJdText] = useState("");
  const [tone, setTone] = useState("Professional");
  const [messageType, setMessageType] = useState("LinkedIn DM");
  const [recipientRole, setRecipientRole] = useState("Hiring Manager");
  const [companyName, setCompanyName] = useState("");

  const handleSubmit = () => {
    if (jdText.trim().length < 20) return;
    onGenerate({
      jd_text: jdText.trim(),
      tone,
      message_type: messageType,
      recipient_role: recipientRole || "Hiring Manager",
      company_name: companyName || null,
    });
  };

  const handleFileText = (text) => {
    setJdText(text);
  };

  const isValid = jdText.trim().length >= 20;

  return (
    <div className="form-section">
      {/* File Upload */}
      <FileUpload onTextExtracted={handleFileText} />

      {/* JD Textarea */}
      <div className="form-group full-width" style={{ marginBottom: "1.5rem" }}>
        <label>Job Description</label>
        <textarea
          value={jdText}
          onChange={(e) => setJdText(e.target.value)}
          placeholder="Paste the job description here, or upload a file above…"
        />
        {jdText.length > 0 && jdText.trim().length < 20 && (
          <span style={{ color: "var(--error)", fontSize: "0.8rem" }}>
            Please provide at least 20 characters
          </span>
        )}
      </div>

      {/* Options Grid */}
      <div className="form-grid">
        <div className="form-group">
          <label>Tone</label>
          <select value={tone} onChange={(e) => setTone(e.target.value)}>
            <option value="Professional">Professional</option>
            <option value="Friendly">Friendly</option>
            <option value="Bold">Bold</option>
          </select>
        </div>

        <div className="form-group">
          <label>Message Type</label>
          <select
            value={messageType}
            onChange={(e) => setMessageType(e.target.value)}
          >
            <option value="LinkedIn DM">LinkedIn DM</option>
            <option value="Email">Email</option>
            <option value="Twitter DM">Twitter DM</option>
          </select>
        </div>

        <div className="form-group">
          <label>Recipient Role</label>
          <input
            type="text"
            value={recipientRole}
            onChange={(e) => setRecipientRole(e.target.value)}
            placeholder="e.g., Hiring Manager, CTO"
          />
        </div>

        <div className="form-group">
          <label>Company Name (optional)</label>
          <input
            type="text"
            value={companyName}
            onChange={(e) => setCompanyName(e.target.value)}
            placeholder="e.g., Google, Stripe"
          />
        </div>
      </div>

      {/* Generate Button */}
      <button
        className="btn btn-primary"
        onClick={handleSubmit}
        disabled={!isValid || loading}
      >
        {loading ? (
          <>
            <span className="spinner" /> Generating…
          </>
        ) : (
          "Generate DM ✨"
        )}
      </button>
    </div>
  );
}
