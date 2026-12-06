import { useRef, useState } from "react";

const API_URL = "http://localhost:8000/api/merge";

export default function useMergeToPdf() {
  const inputRef = useRef(null);
  const [files, setFiles] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const openFilePicker = () => inputRef.current?.click();

  const addFiles = (e) => {
    const picked = Array.from(e.target.files || []);
    setFiles((prev) => [...prev, ...picked]);
    e.target.value = "";
  };

  const removeFile = (index) =>
    setFiles((prev) => prev.filter((_, i) => i !== index));

  const moveFile = (index, direction) =>
    setFiles((prev) => {
      const next = [...prev];
      const target = index + direction;
      if (target < 0 || target >= next.length) return prev;
      [next[index], next[target]] = [next[target], next[index]];
      return next;
    });

    const sortFiles = () =>
    setFiles((prev) =>
        [...prev].sort((a, b) =>
        a.name.localeCompare(b.name, undefined, { numeric: true })
        )
    );
    
  const merge = async () => {
    if (files.length === 0) return;
    setLoading(true);
    setError(null);

    try {
      const formData = new FormData();
      files.forEach((f) => formData.append("files", f)); 

      const res = await fetch(API_URL, { method: "POST", body: formData });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || "Failed to merge files");
      }

      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "merged.pdf";
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError(err.message || "Failed to merge files");
    } finally {
      setLoading(false);
    }
  };

  return { inputRef, files, loading, error,
           openFilePicker, addFiles, removeFile, moveFile, merge };
}