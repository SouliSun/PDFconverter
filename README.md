# PDF Converter

Convert images and documents to PDF, or combine PDF files, using a local web interface.

## Why use a local converter?

Many online converters require you to upload documents to a website. With this app running on your own computer, the browser sends files to the local service at `127.0.0.1`; they do not need to be sent to a third-party conversion website. Files and intermediate PDFs are stored temporarily during processing and cleaned up afterward.

Only run the app locally when handling private files. If you use a copy hosted by someone else or expose the service to a network, your files are processed by that server instead.

## Run the portable Windows app

1. Extract the entire `PDFConverter` folder from the provided ZIP.
2. Run `PDFConverter.exe`.
3. Use the webpage that opens in your browser at `http://127.0.0.1:8000`.
4. Keep the console window open while using the app. Close it to stop the server.

Share or move the whole folder, not only the `.exe`.

## Build the portable app from source

On a Windows build machine, install Python 3.12 or newer, [uv](https://docs.astral.sh/uv/), and Node.js 22 or newer. From the repository root, run:

```powershell
uv sync --frozen
Set-Location 'src\pdfconverter\frontend'
npm ci
npm run build
Set-Location '..\..\..'
uv run pyinstaller --noconfirm --clean --onedir --name PDFConverter --paths src --add-data "src\pdfconverter\frontend\dist;pdfconverter\frontend\dist" --collect-all dxpdf src\pdfconverter\launcher.py
```

The portable folder is created at `dist\PDFConverter`. Test it by running `dist\PDFConverter\PDFConverter.exe`, then distribute the entire folder or ZIP it.