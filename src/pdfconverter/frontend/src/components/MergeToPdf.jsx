import { useEffect, useRef } from "react";
import useMergetoPdf from "../hooks/userMergeToPDF";

const IMAGE_EXTS = ["jpg", "jpeg", "png"];

function FileCard({ file, onRemove }) {
  const ext = file.name.split(".").pop().toLowerCase();
  const isImage = IMAGE_EXTS.includes(ext);
  const previewRef = useRef(null);

  useEffect(() => {
    if (!isImage || !previewRef.current) return;

    const url = URL.createObjectURL(file);
    const image = previewRef.current;
    image.src = url;
    return () => {
      image.removeAttribute("src");
      URL.revokeObjectURL(url);
    };
  }, [file, isImage]);

  return (
    <div className="file-card">
      <button className="file-remove" onClick={onRemove} aria-label={`Remove ${file.name}`}>
        ×
      </button>
      <div className="file-preview">
        {isImage ? (
          <img ref={previewRef} alt={file.name} />
        ) : (
          <span className={`file-badge badge-${ext}`}>{ext.toUpperCase()}</span>
        )}
      </div>
      <span className="file-name" title={file.name}>{file.name}</span>
    </div>
  );
}

export default function MergeToPdf({
  title = "Word to PDF",
  description = "Convert your files to PDF",
  accept = ".docx,.txt",
}) {
  const { inputRef, files, loading, error,
          openFilePicker, addFiles, removeFile, sortFiles, merge } = useMergetoPdf();

  const hiddenInput = (
    <input type="file" ref={inputRef} multiple accept={accept}
           onChange={addFiles} style={{ display: "none" }} />
  );

  if (files.length === 0) {
    return (
      <div className="converter-empty">
        <h1>{title}</h1>
        <p>{description}</p>
        {hiddenInput}
        <button className="btn-primary btn-large" onClick={openFilePicker}>
          Select files
        </button>
      </div>
    );
  }

  return (
    <div className="converter-workspace">
      {hiddenInput}

      <div className="workspace-main">
        <div className="floating-actions">
          <button className="fab" onClick={openFilePicker} aria-label="Add more files">
            +
            <span className="fab-badge">{files.length}</span>
          </button>
        </div>

        <div className="file-grid">
          {files.map((file, i) => (
            <FileCard key={`${file.name}-${file.size}-${i}`}
                      file={file} onRemove={() => removeFile(i)} />
          ))}
        </div>
      </div>

      <aside className="workspace-sidebar">
        <h2>{title}</h2>
        <div className="sidebar-body">
          {error && <p className="error">{error}</p>}
        </div>
        <div className="sidebar-footer">
          <button className="btn-primary btn-block" onClick={merge} disabled={loading}>
            {loading ? "Converting..." : "Convert to PDF"}
          </button>
        </div>
      </aside>
    </div>
  );
}