# SOLID LIGHT: CO-CREATE — demo video v4 script

File: `recordings/solid-light-xr-demo-v4.mp4` — **161.5 s (2:41.5)**, 1280×720 H.264 30 fps / AAC 48 kHz stereo, burned-in captions, matching `solid-light-xr-demo-v4.srt`. Recorded 15 Nov 2026 in the official IWSDK IWER Quest 3 emulator with hand input (not a physical headset). Narrator: OpenAI gpt-4o-mini-tts, voice marin (AI-generated; same voice as v2/v3). LUMA's lines are the app's own bundled offline voice files, recorded in-app.

## What the rules ask for (checked 15 Nov 2026, Devpost Official Rules §4 and §6)

- Demo video under 3 minutes, public on YouTube or Vimeo, showing the project on a Quest or via an XR simulator/emulator. Judges need not watch past 3:00.
- Four equally weighted criteria (25% each): **Innovation & Creativity**, **Experience Design**, **Technical Implementation**, **Polish & Presentation**.
- Polish & Presentation on video: *show real gameplay that honestly represents the experience; lead with the story and what makes the project distinct; don't lean on AI-generated video to carry the pitch.* → every frame is real in-app footage; no generated imagery; the narration discloses the emulator capture and that on-headset testing is next.

Design rules for this cut: story first (hook in the first 2 s), the full product flow end to end, narrator and LUMA never overlap (≥0.3 s of silence either side; measured minimum gap 1.22 s), and no claim that the code does not support.

## Timed script (video time)

| Time | Voice | Words | On screen | Criterion |
|---|---|---|---|---|
| 0:00.8–0:16.7 | Narrator | What if your AI partner couldn't just do the work for you? In Solid Light: Co-Create, a seated, hands-first VR puzzle, you and an AI named LUMA each own half of one shape. You draw the outline. LUMA chooses the depth. Neither can finish alone. | Chapter 1, The First Bridge, in XR. Replay example pressed by hand ray at 0:01.9; the gold dashed GHOST EXAMPLE cursor loops around the ribbon twice. | Innovation & Creativity; Polish & Presentation (story first) |
| 0:18.2–0:27.2 | LUMA (in-app voice) | Hello, I am LUMA. Your outline gives us length and height. I will find the depth. Pinch and hold, trace a closed loop around the ribbon, then release. | Help pressed by hand ray (toolbar) — LUMA's spoken onboarding replays; narrator silent. | Experience Design (spoken guidance); Polish & Presentation (sound design) |
| 0:28.3–0:41.4 | Narrator | The opening teaches itself: a gold cursor showed the gesture, and LUMA just explained it out loud. Pinch, hold, loop around the ribbon, release. No controller, no wall of text. | Real hand pinch on Your outline at 0:29.3, closed loop at 0:34.6, released at 0:42.7 (after the narration ends). | Experience Design (self-teaching onboarding, seated, hands-first); Technical Implementation (hand tracking) |
| 0:44.6–0:47.9 | LUMA (in-app voice) | We found a safe route. Watch our traveler cross the light. | LUMA commits a depth; the amber solid builds and the traveler starts across. | Experience Design (spoken guidance); Polish & Presentation (sound design) |
| 0:49.2–0:52.2 | LUMA (in-app voice) | We made it together. Choose Next level when you are ready. | Traveler reaches the far bank; status panel shows the level complete. | Experience Design (spoken guidance); Polish & Presentation (sound design) |
| 0:53.4–1:04.4 | Narrator | That amber solid is real geometry, and the traveler crosses only when its path truly holds. Turn your head right: LUMA's panel is the true side silhouette. Depth you discover by looking. | The built amber solid and the traveler at the far bank; head leans and turns right to LUMA's depth panel at 0:57.8 (INSPECT DEPTH cue above it), back at 1:07.1. | Technical Implementation (real voxel solid, walkability check); Innovation & Creativity (spatial depth by head movement) |
| 1:07.4–1:18.7 | Narrator | How LUMA thinks keeps the AI honest. It's a local, deterministic planner, not a chatbot, and it shows how many depths it tested and why it chose this one. | How LUMA thinks opened from the toolbar at 1:08.7; lean in to read the real decision (24 candidate side profiles in ~80 ms, budget 24 / 800 ms, committed depth and score); closed at 1:22.6. | Innovation & Creativity (transparent agentic partner); Technical Implementation (local deterministic planner) |
| 1:23.5–1:29.1 | LUMA (in-app voice) | First draw around the short ribbon. Let us see how far our light can reach. | Next level pressed at 1:24.2; Chapter 2 loads. | Experience Design (spoken guidance); Polish & Presentation (sound design) |
| 1:30.3–1:36.1 | Narrator | Chapter two turns this into a real collaboration. I loop around the short ribbon and let go. | Chapter 2, The Incomplete Span: hand loop around the short ribbon only. | Experience Design (progression into true collaboration) |
| 1:39.0–1:45.0 | LUMA (in-app voice) | I can add depth, but I cannot add missing length. Extend your cyan outline across the amber marks. | Planner state needs-user / DISCONNECTED_SPAN: LUMA's solid stops short, amber marks show the missing stretch. | Experience Design (spoken guidance); Polish & Presentation (sound design) |
| 1:46.3–1:56.2 | Narrator | LUMA marks the missing stretch in amber and hands it back, because only I can add length. Same gesture: I extend my outline to the far bank. | LUMA's amber missing-length marks; the hand draws a longer loop to B and releases after the narration ends. | Innovation & Creativity (asymmetric co-creation: only the human can add length); Experience Design (actionable failure + repair) |
| 1:59.3–2:02.5 | LUMA (in-app voice) | We found a safe route. Watch our traveler cross the light. | LUMA commits a depth; the amber solid builds and the traveler starts across. | Experience Design (spoken guidance); Polish & Presentation (sound design) |
| 2:04.6–2:07.6 | LUMA (in-app voice) | We made it together. Choose Next level when you are ready. | Traveler reaches the far bank; status panel shows the level complete. | Experience Design (spoken guidance); Polish & Presentation (sound design) |
| 2:08.8–2:18.1 | Narrator | Settings stays in one comfortable view: high contrast, reduced motion, sound, recenter, and a Sturdy or Efficient preference for LUMA. | Settings opened at 2:10.0 (LUMA's depth panel hides while the modal menu is open); lean in; High contrast on at 2:13.3 and off at 2:16.8; menu closed at 2:22.8. | Experience Design (FoV-aware controls, accessibility); Polish & Presentation (UI) |
| 2:23.1–2:39.9 | Narrator | Four chapters, saved progress and workshop remixes bring you back. Built on the Immersive Web SDK, captured in its Quest 3 emulator with hand input; on-headset testing is next. Your outline, LUMA's depth: one creation neither could make alone. | The finished Chapter 2 crossing from the default seated head pose: Your outline, LUMA's depth panel, the solid, the toolbar. | Polish & Presentation (honest capture disclosure, closing line); Experience Design (reason to come back); Technical Implementation (IWSDK) |

End of video 2:41.5. Narration: 8 clips, 239 words, 93.0 s; LUMA: 7 lines, 33.1 s.

## Criterion mapping

| Criterion (25% each) | What the video shows | Where |
|---|---|---|
| Innovation & Creativity | Asymmetric human–AI co-creation: you own the front outline, LUMA owns depth, neither can finish alone; depth is discovered by turning your head (spatial, not a flat UI); LUMA hands back what only the human can fix (missing length); a transparent, local, non-LLM agent. | 0:00.8, 0:53.4, 1:07.4, 1:46.3 |
| Experience Design | Self-teaching opening (gold example cursor + LUMA's spoken guidance via Help); one pinch-and-loop gesture, seated, no controller, no text wall; actionable failure → repair loop; controls in one comfortable row; Settings with high contrast, reduced motion, sound, recenter, Sturdy/Efficient; four chapters, saved progress, workshop remixes. | 0:00.8–0:28.3, 1:30.3–1:46.3, 2:08.8, 2:23.1 |
| Technical Implementation | Real hand-tracking input in the IWER Quest 3 emulator; the solid is real voxel geometry from both silhouettes and the traveler only crosses a validated walkable path; How LUMA thinks shows the planner's actual search (24 candidates / 800 ms budget, chosen depth and score); built on the Immersive Web SDK. No hardware FPS claim. | 0:28.3, 0:53.4, 1:07.4, 2:23.1 |
| Polish & Presentation | Story-first hook; 100% real in-app footage, no generated imagery; LUMA's voice and the narrator never overlap; captions for both voices (LUMA in amber); clean mix (−17.3 LUFS, true peak −4.7 dBFS, no clipping); honest disclosure of emulator capture. | whole video |

## Feature claims checked against the code (commit 5c84cd6 + this commit)

- Gold dashed EXAMPLE cursor, Replay example (`startExample`, `EXAMPLE_LOOP_DURATION` 5 s × 2) — `src/game/game.ts`, `src/game/feedback.ts`.
- Help replays LUMA's chapter voice (`soundtrack.speak(chapterVoice(), true)`).
- Voxel intersection of the two masks and walkability/clearance validation; traveler crosses only on `level-complete` — `src/game/engine.ts`, planner worker.
- INSPECT DEPTH cue and the depth panel to the right (`XR_DEPTH_PANEL`, `XR_INSPECT_CUE`) — `src/game/hud-layout.ts`.
- How LUMA thinks: `LUMA_LIMITS` (deterministic local search planner, not an LLM), `LUMA_BUDGET` 24 candidates / 800 ms, decision text — `src/game/luma-explain.ts`.
- DISCONNECTED_SPAN → LUMA asks for more length (`length` cue) — Chapter 2.
- Settings: Reduced motion, High contrast, Mute (sound on/off), Recenter, Sturdy / Efficient, Level 1–4 — spatial controls in `game.ts`.
- Four chapters, saved progress (Continue / New game), workshop remixes after The Last Spark — `game.ts`, `src/game/progress.ts`.
- "Built on the Immersive Web SDK" — `@iwsdk/core` 1.1.0-rc.2; capture via `@iwsdk/cli` IWER Quest 3 emulator.

## No-overlap verification

Method: Separate stems rendered from the same placement data as the final mix: narration stem (all marin clips at their slots) and LUMA stem (bundled in-app voice files at the page-time voice log, which matched the recorded game audio by cross-correlation). Both are analysed in 10 ms windows; a window is "speaking" above -50.0 dBFS RMS. Also ffmpeg silencedetect (-50 dB, 0.25 s) on each stem. Results: windows with both voices **0**; narration windows within 0.3 s of LUMA **0**; minimum narrator↔LUMA gap **1.22 s**. The recorded game audio was also scanned for every bundled LUMA voice file by normalised cross-correlation: 7 lines found, all matching the log (unlogged 0, missing 0). Every narrator clip and LUMA line was located in the final MP4's decoded audio within 6 ms of its planned position. Final mix: peak -4.7 dBFS, true peak -4.7 dBFS, -17.3 LUFS, clipped samples 0. Captions vs audio: 66 captions, 98.5% of caption words heard within 0.5 s of their caption (whisper-1 transcription of the final audio), 0 overlapping captions. Full data: `xr-demo-v4-verification.json`.

## Reproduce

```
node scripts/create-xr-voiceover-v4.mjs          # OPENAI_API_KEY; marin clips -> .tmp/xr-voice-v4, xr-voice-timing-v4.json
npx @iwsdk/cli dev up --headless --allow-browser-automation
node scripts/record-xr-demo-v4.mjs               # raw capture + LUMA voice log -> xr-demo-v4-timeline.json
python3 scripts/render-xr-demo-v4.py             # places narration in LUMA's silences, captions, MP4, stems
python3 scripts/verify-xr-demo-v4.py             # stems overlap / LUMA scan / clipping -> xr-demo-v4-verification.json
python3 scripts/check-captions-v4.py             # captions vs transcription of the final audio
```

## Caveats

- Emulator capture (IWER Quest 3 profile, SwiftShader software rendering, ~15 fps canvas capture upsampled to 30 fps); not a physical headset and no FPS claim.
- Narrator is AI-generated speech; disclose it in the YouTube description. All footage is real.
- The How LUMA thinks panel and the Settings menu are modal overlays that cover the centre board while open (by design); LUMA's side panel now hides while either is open so no two panels intersect.
- Opening dead air before the first line (4.4 s of capture start-up) is trimmed; nothing else is cut, so the footage is one continuous take.

## App changes made for this take (XR only, `src/game/game.ts`)

- LUMA's depth panel, its companion and the INSPECT DEPTH cue hide while the Settings menu or How LUMA thinks is open, so the modal panels never intersect the side panel.
- The spatial Replay example button hides while Settings or How LUMA thinks is open, and the meaningless spatial Preview XR button no longer appears inside an XR session (pressing it there would have exited XR).
- The How LUMA thinks canvas is cleared before each repaint; its translucent background previously left earlier explanations faintly visible behind the new text.
