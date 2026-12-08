#!/usr/bin/env bash
# Render every scene at 1080p60 and copy the videos to animations/out/
set -e
cd "$(dirname "$0")/.."
mkdir -p animations/out
for s in ProtocolStacks LinkBudget SidelinkCongestion AmbulancePreemption; do
  manim -qh --disable_caching animations/scenes.py "$s"
  cp "media/videos/scenes/1080p60/$s.mp4" animations/out/
done
