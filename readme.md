## Architecture of the project 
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
 =================================================================
 STEP 1 — Trend Discovery Engine
 -----------------------------------------------------------------
 Goal

    top Google Trends keywords
    cleaned keywords list
    basic ranking score
    ready for next pipeline stage 
-------------------------------------------------------------------
## Important: Google Trends API reality

Google has no official free API.

So we use:

👉 pytrends (unofficial but widely used)
👉 works without key
👉 fully free
👉 good enough for automation


=================================================================
## STEP-2: AI Idea Generator Engine
 -----------------------------------------------------------------
 Goal

    This engine will:
    Expand keyword → multiple video ideas
    Score ideas automatically
    Pick best idea
    Return structured JSON for next pipeline step
-------------------------------------------------------------------

Trend keyword
     ↓
IdeaGeneratorService
     ↓
LLM call (free model)
     ↓
Parse JSON
     ↓
Return best idea

-----------------------------------------------
We’ll implement using:

👉 HuggingFace free inference API
👉 or local open model later
👉 clean structured prompts
👉 strict JSON output

=================================================================
## STEP-3 — Script Generator Engine
 -----------------------------------------------------------------
 Goal

   This will take 

   {
  "title": "...",
  "description": "...",
  "video_type": "short | long"
}

output shuld be 

{
  "hook": "...",
  "narration": "...",
  "scenes": [
    {"scene":1,"visual":"...","duration":4},
    ...
  ],
  "subtitles": [...]
}


This output becomes:

➡ image prompts
➡ video prompts
➡ voice text
➡ editing timeline



This is the core of my automation system.
-------------------------------------------------------------------
## Input 
{
    "title": "Top 5 AI-Powered Robots That Will Change Our Lives",
    "description": "Explore the most advanced AI robots that are transforming industries and revolutionizing the way we live.",
    "video_type": "short"
}

## Output
==================================================================================


=================================================================================
Step 3: Script generation


=================================================================================
Step 4: Image generation


=================================================================================
STEP-5 — Video Generator using AnimateDiff (via Replicate API)

Why Replicate?

✔ Free credits when you sign up
✔ No local GPU needed
✔ Stable API
✔ AnimateDiff already hosted
✔ Easy FastAPI integration



## Architecture After This Step
Script (Step-3)
   ↓
Image (Step-4)
   ↓
Video (Step-5)
   ↓
Final Stitch (Step-6)

ffplay final_output/final_video.mp4