from fastapi import FastAPI
from routes.trends import router as trends_router

app = FastAPI(title="AI Video Factory")

app.include_router(trends_router)

@app.get("/")
def home():
    return {"status": "running"}