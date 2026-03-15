import { useState, useRef } from "react";

const API_URL = import.meta.env.VITE_API_URL || "";

export default function FileUpload({ onTextExtracted }) {
  const [dragOver, setDragOver] = useState(false);
  const [fileName, setFileName] = useState("");
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const inputRef = useRef(null);

  const handleFile = async (file) => {
    if (!file) return;

    const ext = file.name.split(".").pop().toLowerCase();
    if (!["txt", "pdf", "docx"].includes(ext)) {
      setError("Unsupported file type. Use .txt, .pdf, or .docx");
      return;
    }

    setError("");
    setFileName(file.name);
    setUploading(true);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const res = await fetch(`${API_URL}/api/upload-jd`, {
        method: "POST",
        body: formData,
      });

      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        throw new Error(data.detail || "Upload failed");
      }

      const data = await res.json();
      onTextExtracted(data.text);
    } catch (err) {
      setError(err.message || "Failed to upload file");
      setFileName("");
    } finally {
      setUploading(false);
    }
  };

  const onDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files[0];
    handleFile(file);
  };

  const onDragOver = (e) => {
    e.preventDefault();
    setDragOver(true);
  };

  const onDragLeave = () => setDragOver(false);

  return (
    <div className="form-group full-width">
      <label>Upload JD (optional)</label>
      <div
        className={`file-upload-zone ${dragOver ? "drag-over" : ""}`}
        onDrop={onDrop}
        onDragOver={onDragOver}
        onDragLeave={onDragLeave}
        onClick={() => inputRef.current?.click()}
      >
        <div className="file-icon">📄</div>
        <p>
          {uploading
            ? "Parsing file…"
            : "Drop a .txt, .pdf, or .docx here — or click to browse"}
        </p>
        {fileName && !error && (
          <span className="file-name">✓ {fileName}</span>
        )}
        <input
          ref={inputRef}
          type="file"
          accept=".txt,.pdf,.docx"
          style={{ display: "none" }}
          onChange={(e) => handleFile(e.target.files[0])}
        />
      </div>
      {error && <div className="error-banner">{error}</div>}
    </div>
  );
}
