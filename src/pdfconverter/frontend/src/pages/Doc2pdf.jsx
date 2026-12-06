import {useConvertToPdf} from "../hooks/userconvertToPdf";

export default function Doc2pdf({ title, description }) {
  const { inputRef, loading, error, openFilePicker, handleFileChange } = useConvertToPdf();
    return (
    <div className="converter-page">
      <h1>{title}</h1>
      <p>{description}</p>

      <input
        type="file"
        ref={inputRef}
        accept=".doc,.docx,.xls,.xlsx,.ppt,.pptx"
        onChange={handleFileChange}
        style={{ display: "none" }}
      />

      <button onClick={openFilePicker} disabled={loading}>
        {loading ? "Converting..." : "Select Files"}
      </button>

      {error && <p style={{ color: "red" }}>{error}</p>}
    </div>
  );
}
