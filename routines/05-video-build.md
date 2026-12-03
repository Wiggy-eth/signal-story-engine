---
routine: video-build
schedule: triggered per story with a video in its asset set
reads: the approved script, memory/brand-voice.md, memory/no-go-list.md
writes: outputs/video/*
human_gate: script read aloud and timed before generation; every generated frame reviewed
---

# Routine 05 — Video Build

## Job
Turn an approved 30–45s script into a shot list, a Higgsfield prompt stack, and
an on-screen text sheet. Generate nothing until the script has been read aloud
and timed.

## Order of operations
1. **Time the script.** Read aloud at 150 wpm. 30s ≈ 75 words, 45s ≈ 110 words.
   Over length, cut words, not the proof.
2. **Lock on-screen text first.** Generated video gets text wrong. Every number
   and every word that appears on screen is added in the edit as a real text
   layer, never generated inside the image.
3. **Write the shot list.** One shot per 3–5 seconds. Each shot states: what's
   in frame, camera move, duration, and what the voiceover says over it.
4. **Write the Higgsfield prompt stack** — one prompt per shot, with the negative
   prompt and the motion instruction. Keep a consistent look token across shots
   so the cut doesn't jump.
5. **Review every frame** against `memory/no-go-list.md`: no generated faces
   presented as customers or drivers, no readable generated text, no branded
   vehicle, no depiction of a crash or injury.
6. **Label it.** The asset's metadata records which shots are AI-generated.
   Generated b-roll is never described as customer footage.

## Prompt template
```
SHOT [n] | [duration]s
Prompt: [subject], [setting], [lighting], [lens/framing], [look token]
Motion: [camera move], [subject motion], [speed]
Negative: text, logos, readable signage, human faces in focus, crash, blood,
          watermark, distorted hands, extra wheels
Look token: LOOK-HY-01 (cool blue-grey, overcast morning, 35mm, slight handheld)
```

## Delivery
`outputs/video/<story>-shotlist.md` plus the prompt stack, the on-screen text
sheet, and a one-line note on what in the piece is generated.
