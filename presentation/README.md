# Final presentation

`5GMCS_Team1_Final_Presentation.pptx`: 20 slides, the final version presented (14 Dec 2026), after the team's edits and the independent review (matches report v7). Same design as the first presentation (IBM Plex Sans, navy and off-white). Five videos are embedded and start on the next click (or by clicking the video):

| Slide | Video |
|---|---|
| 8 | `animations/out/ProtocolStacks.mp4` |
| 10 | `animations/out/AmbulancePreemption.mp4` |
| 11 | `animations/out/LinkBudget.mp4` |
| 12 | `animations/out/SidelinkCongestion.mp4` |
| 13 | `map_sim/out/BalmesMapSim.mp4` (one bus down Balmes on the street map) |

Slides 19 (every link, its interface and protocol) and 20 (references) are backup slides after "Thanks". The file is about 19 MB because of the embedded videos.

`5GMCS_Team1_Final_Presentation_novideos.pptx` (2.5 MB) is the same deck with a still frame in place of each video and a small "VIDEO PLACEHOLDER · insert <file>.mp4" tag on each still. It is the file uploaded to Google Slides: insert each video from Drive over its still, then delete the tag. Google Slides drops videos embedded in a .pptx, so to play them either do that or present the video version from PowerPoint or Keynote.

Speaker notes with timings are on every slide.

## Rebuild

The scripts below rebuild the earlier 15-slide version that the team then edited (contents, introduction and scenario slides from the first presentation, a closing slide, the map-simulation slide). Running them overwrites the final deck with that earlier version, so write to another file name if you only need fresh economics figures.

The economics slides (11–14) and their speaker notes take every figure from `economics.json`, which `extract_economics.py` reads from the newest `npv/Balmes_NPV_model_v*.xlsx` (Scenarios, Model and Inputs sheets, found by row label) and from `results/bus_priority.md`. After changing the model (for example passengers per bus), keep Inputs "Scenario selected" on 2 (Base), then:

```bash
cd presentation
npm install pptxgenjs
python3 extract_economics.py                    # writes economics.json
node build.js                                   # writes deck_raw.pptx
python3 add_video_timing.py deck_raw.pptx 5GMCS_Team1_Final_Presentation.pptx
```

`build.js` takes figures from `../figures/` and videos from `../animations/out/`; `assets/` holds the video cover frames, the architecture figure and the traffic-light art from the first deck. `add_video_timing.py` adds the click-to-play timing that pptxgenjs does not write.
