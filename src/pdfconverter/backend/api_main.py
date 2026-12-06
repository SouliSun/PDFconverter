from fastapi import FastAPI

from pdfconverter.backend import routes

app = FastAPI()

app.include_router(routes.router, prefix="/api") 