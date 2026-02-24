from dotenv import load_dotenv
import os
# LOAD ENV FILE FIRST
load_dotenv()

from fastapi import FastAPI
from routes.trends import router as trends_router
from routes.ideas import router as ideas_router
from routes.script import router as script_router
from routes.image import router as image_router
from routes.video import router as video_router
from routes.final_video import router as final_router
app = FastAPI(title="AI Video Factory")



app.include_router(trends_router) # This router for find trending topic / keyword
app.include_router(ideas_router)  # This router for generate title on that topic
app.include_router(script_router) # This is router for generate script for video and audio 
app.include_router(image_router)  # This is image generator route
app.include_router(video_router) #This route is used for video generation 
app.include_router(final_router) # this route can combine the clips and adding the audio 


@app.get("/")
def home():
    return {"status": "running"}