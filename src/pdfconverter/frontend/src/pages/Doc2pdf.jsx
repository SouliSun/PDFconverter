import MergeToPdf from "../components/MergeToPdf";

export default function Word2pdf({ title, description }) {
  return (
    <MergeToPdf
      title={title}
      description={description}
      accept=".docx ,.doc, .ppt, .pptx, .txt"
    />
  );
}