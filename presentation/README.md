# Final presentation

`5GMCS_Team1_Final_Presentation.pptx`: 15 slides (14 + references backup), same design as the first presentation (IBM Plex Sans, navy and off-white). The four animations from `animations/out/` are embedded in slides 5, 8, 9 and 10 and start on the next click (or by clicking the video). Speaker notes with timings are on every slide.

Videos play in PowerPoint and Keynote. Google Slides drops embedded videos when it converts a .pptx, so present from the .pptx file.

## Rebuild

The economics slides (11–14) and their speaker notes take every figure from `economics.json`, which `extract_economics.py` reads from the newest `npv/Balmes_NPV_model_v*.xlsx` (Scenarios, Model and Inputs sheets, found by row label) and from `results/bus_priority.md`. After changing the model (for example passengers per bus), keep Inputs "Scenario selected" on 2 (Base), then:

```bash
cd presentation
npm install pptxgenjs
python3 extract_economics.py                    # writes economics.json
node build.js                                   # writes deck_raw.pptx
python3 add_video_timing.py deck_raw.pptx 5GMCS_Team1_Final_Presentation.pptx
```

`build.js` takes figures from `../figures/` and videos from `../animations/out/`; `assets/` holds the video cover frames, the architecture figure and the traffic-light art from the first deck. `add_video_timing.py` adds the click-to-play timing that pptxgenjs does not write.
