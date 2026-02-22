This is out folder structure for now 

routes/
 ├─ pipeline.py        → run full workflow
 ├─ trends.py          → step 1
 ├─ ideas.py           → step 2
 ├─ script.py          → step 3
 ├─ media.py           → step 4–6
services/
 ├─ trend_service.py
 ├─ idea_service.py
 ├─ script_service.py
 ├─ image_service.py
 ├─ video_service.py

 now i implement 1 step : 
 STEP 1 — Trend Discovery Engine
 Goal

    top Google Trends keywords
    cleaned keywords list
    basic ranking score
    ready for next pipeline stage 

## Important: Google Trends API reality

Google has no official free API.

So we use:

👉 pytrends (unofficial but widely used)
👉 works without key
👉 fully free
👉 good enough for automation