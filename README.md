# Investment Chart Video Skill

An Antigravity / HyperFrames skill for generating high-retention **9:16 vertical stock & crypto timeline videos** (TikTok / Reels / Shorts) powered by real monthly Yahoo Finance data, historical catalyst pins, and synthesized rhythmic audio.

## What's Included
- `SKILL.md` — Full agent instructions & production rules (zero-flicker SVG, zero-jitter line, TikTok safe zones, no-spoiler hooks).
- `scripts/fetch_monthly_prices.py` — Fetches real split-adjusted monthly prices from Yahoo Finance up to the current month (supports single `--ticker` or multi-company `--tickers FPT.VN,VNM.VN` aligned on the same months).
- `scripts/generate_audio.py` — Generates royalty-free 120 BPM suspense BGM + milestone pop/crash SFX using Python + `ffmpeg`.
- `templates/` — Reference `index.html`, single-asset `compositions/race.html`, and 2-company battle `compositions/versus.html`.

## Install Locally
Copy this folder into `~/.agents/skills/investment-chart-video/`.
