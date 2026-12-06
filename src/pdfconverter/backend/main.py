from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from pdfconverter.backend import routes

app = FastAPI()

app.include_router(routes.router, prefix="/api") 

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  
    allow_methods=["*"],
    allow_headers=["*"],
)