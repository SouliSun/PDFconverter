import { useRef, useState } from "react";

const API_URL = "http://localhost:8000/api/convert";

export function useConvertToPdf() {
  const inputRef = useRef(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const openFilePicker = () => inputRef.current?.click();

  const handleFileChange = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setLoading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const res = await fetch(API_URL, { method: "POST", body: formData });

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Failed to convert file to PDF");
      }

      const blob = await res.blob();
      const pdfName = file.name.replace(/\.[^.]+$/, "") + ".pdf";

      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = pdfName;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError(err.message || "Failed to convert file to PDF");
    } finally {
      setLoading(false);
      e.target.value = "";
    }
  };

  return { inputRef, loading, error, openFilePicker, handleFileChange };
}