export default function Img2pdf({ title, description }) {
  return (
    <div className="converter-page">
      <h1>{title}</h1>
      <p>{description}</p>
      <button>Select Files</button>
    </div>
  )
}