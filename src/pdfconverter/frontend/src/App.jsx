import './App.css'
import { Navigate, Route, Routes } from 'react-router-dom'
import Card from './components/Card.jsx'
import Doc2pdf from './pages/Doc2pdf.jsx'
import Img2pdf from './pages/Img2pdf.jsx'

function App() {
  return (
    <Routes>
      <Route
        path="/"
        element={
          <main className="card-grid">
            <Card
              fileImg="/word-to-pdf.svg"
              fileName="Word to PDF"
              fileDescription="Make DOC and DOCX files easy to read by converting them to PDF."
              to="/doc2pdf"
            />
            <Card
              fileImg="/image-to-pdf.svg"
              fileName="Image to PDF"
              fileDescription="Convert JPG, PNG, and other image files to PDF."
              to="/img2pdf"
            />
          </main>
        }
      />
      <Route
        path="/doc2pdf"
        element={
          <Doc2pdf
            title="Word to PDF"
            description="Make DOC and DOCX files easy to read by converting them to PDF."
          />
        }
      />
      <Route
        path="/img2pdf"
        element={
          <Img2pdf
            title="Image to PDF"
            description="Convert JPG, PNG, and other image files to PDF."
          />
        }
      />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default App
