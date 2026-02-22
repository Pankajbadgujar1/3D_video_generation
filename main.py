from dotenv import load_dotenv
import os
# LOAD ENV FILE FIRST
load_dotenv()

from fastapi import FastAPI
from routes.trends import router as trends_router
from routes.ideas import router as ideas_router

app = FastAPI(title="AI Video Factory")

app.include_router(trends_router) # This router for find trending topic
app.include_router(ideas_router)  # This router for generate script on that topic

@app.get("/")
def home():
    return {"status": "running"}