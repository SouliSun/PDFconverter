import MergeToPdf from "../components/MergeToPdf";

export default function Img2pdf({ title, description }) {
  return (
    <MergeToPdf
      title={title}
      description={description}
      accept=".jpg,.jpeg,.png"
    />
  );
}