import {useConvertToPdf} from "../hooks/userconvertToPdf";

export default function Img2pdf({ title, description }) {
   const { inputRef, loading, error, openFilePicker, handleFileChange } = useConvertToPdf();

  return (
    <div className="converter-page">
      <h1>{title}</h1>
      <p>{description}</p>

      <input
        type="file"
        ref={inputRef}
        accept=".jpg,.jpeg,.png"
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