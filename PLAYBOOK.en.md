# Why did prices go negative after a deal?

[中文](PLAYBOOK.md) · [Scene](examples/relay.en.scene.json) · [Prices](examples/relay.csv) · [SSE-03](SSE-03.en.md)

Two fictional islands have more wind power than they can sell. The grid operator calls both. An agreement gets a check mark. The operator blinks and the market falls through zero. Keep the line in view so each successive drop adds to the last.

Follow [Quick start](README.en.md#quick-start), then run `python cinema_demo.py --relay --en` to write `relay.en.scene.mp4`. This demo uses the bundled score. Add `--sfx-dir assets/sfx` to hear your local recordings. For your own licensed music and effects, run the second command below.

```sh
python market_cinema.py examples/relay.csv --linear --scene examples/relay.en.scene.json --bpm 108 --inspect
python market_cinema.py examples/relay.csv --linear --scene examples/relay.en.scene.json --bpm 108 --music song.wav --sfx-dir assets/sfx -o my-relay.mp4
```

## Borrow one shot

| Question | Demo beats | Direction |
| --- | --- | --- |
| Who pays whom? | 0, 2, 4 | Fill a familiar meter, show money coming back, then ask the viewer. Frame analogies as hypotheticals. |
| Who refused? | 6, 9 | Keep the two parties still. Pass a proposal out and back. |
| Who called both sides? | 12 | Put the caller above both recipients. Fork the map and sound waves together. Separate conversations if their order matters. |
| Has the deal worked? | 17, 20, 21 | Check the agreement, blink, react. Let prices move through the cut. Keep dates when timing explains the outcome. |
| How far below zero? | 23–30 | Show zero, score six impacts, then reveal the actual closing quote. Keep the vertical reference steady. |

## Scene settings

- Each `tracks.stage` entry is a beat and an object such as `{"action":"call","cast":["west","east","grid"],"label":"Grid calling"}`. This replaces the lower panel during the main timeline until the next key. Use `null` to restore the usual lanes. A longer gap gives the audience more time.
- Use no actors for `fill / cash / ask`, left and right for `offer / refuse`, left, right and top for `call / agree`, and one for `blink / shock`. Keep the same order through a deal. Actors accept one to five hex colors in `bands` or a local `icon` for the face. Expressions and waveforms are illustrative.
- In `tracks.map`, use `["grid","west","east","fork"]` with the source first. These IDs come from `places`. Map timing is independent of the cast. Lines show contact, not quantities.
- Top-level `"runs":[{"row":9,"beats":[24,25,26,27,28,29]}]` distributes the move from row 8 to row 9 over six beats. Rows start at zero. Beats include the opening. Choose at least two increasing beats inside the move, leaving two frames on each side and at least four frames and 0.12 seconds between cues after rounding. Flat moves are invalid. Rising legs use lifts with an optional final CSV burst. Falling legs use lightning. Recorded tails fade before the next hit. These replace the arrival effect on the main pass. The next quote still appears at its original time. Extra impacts add no observations.
- Top-level `"zero":{"start":22.5,"end":32}` requires `--linear`. It fits zero and the moving tip over that interval, with up to 0.6 beats of easing on each side. Avoid comparison shots. Check framing separately for long wicks. Omit it for automatic tracking.
- `--inspect` reports `run_rows`, `hits` and `zero_beat_range_y540`. The last field gives the start and end beats and the zero line's y coordinate at 540 pixels wide.

See the [scene guide](SCENES.en.md) for recording names and music offsets. The public demo contains fictional prices. No private films or recording files are included.
