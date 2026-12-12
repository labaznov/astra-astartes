---
{"type":"System","title":"ASTRA...ASTARTES","description":"Production pipeline","status":"published","generated":{"by":"OpenAI Codex","at":"2026-12-12T19:34:38+03:00"},"sources":[{"id":"brief","resource":"README.md","title":"Scene overview"}]}
---
The picture and stereo mix share a 24 fps clock.[^brief] The C++ library provides geometry and pose samples. Python renders into off-screen OpenGL buffers and passes raw video to FFmpeg. Each frame maps to 2,000 stereo sample pairs. The 432-frame sequence has 864,000 pairs in total.

[Build instructions](../../README.md) · [Frame and audio cues](../../cues.json) · [Material shader](../../src/world.frag)

[^brief]: Scene overview and timing are in the project README.
