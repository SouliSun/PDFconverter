import MergeToPdf from "../components/MergeToPdf";

export default function MergePDFs({ title, description }) {
  return (
    <MergeToPdf
      title={title}
      description={description}
      accept=".pdf"
    />
  );
}