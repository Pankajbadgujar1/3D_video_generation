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
STEP-2: AI Idea Generator Engine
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
STEP-3 — Script Generator Engine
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

{
  "hook": "From healthcare to manufacturing, AI-powered robots are revolutionizing industries and changing our lives. Let's take a look at the top 5 robots that are making a difference.",
  "narration": "Hello and welcome to our channel. I'm your host, [name], and today we're counting down the top 5 AI-powered robots that are transforming our world.",
  "scenes": [
    {
      "scene": 1,
      "visual": "Robotics lab with scientists working on AI-powered robots",
      "duration": 5,
      "image_prompt": "A futuristic robotics lab with scientists in white coats working on advanced robots",
      "video_prompt": "Zoom in on a scientist holding a tablet with AI-powered robot software"
    },
    {
      "scene": 2,
      "visual": "Boston Dynamics' Spot robot",
      "duration": 7,
      "image_prompt": "A close-up shot of Boston Dynamics' Spot robot with its four legs and sensor suite",
      "video_prompt": "Spot robot navigating through a rugged terrain with ease"
    },
    {
      "scene": 3,
      "visual": "T-HR3 robotic arm",
      "duration": 5,
      "image_prompt": "A high-angle shot of the T-HR3 robotic arm with its flexible joints and gripper",
      "video_prompt": "T-HR3 robotic arm performing a delicate surgery"
    },
    {
      "scene": 4,
      "visual": "Sophia the humanoid robot",
      "duration": 8,
      "image_prompt": "A close-up shot of Sophia's face with her expressive eyes and lips",
      "video_prompt": "Sophia the humanoid robot interacting with a human"
    },
    {
      "scene": 5,
      "visual": "Nursebot healthcare robot",
      "duration": 10,
      "image_prompt": "A shot of the Nursebot healthcare robot with its medical equipment and sensors",
      "video_prompt": "Nursebot robot assisting a patient with medication and care"
    }
  ],
  "subtitles": [
    "1. Boston Dynamics' Spot robot: Designed for search and rescue operations",
    "2. T-HR3 robotic arm: Revolutionizing healthcare and surgery",
    "3. Sophia the humanoid robot: Pioneering AI-powered interaction",
    "4. Nursebot healthcare robot: Transforming patient care",
    "5. Atlas the humanoid robot: Leading the charge in disaster response"
  ]
}