# From a visible change to a track

[Local rendering](render.en.md) · [Shot menu](expressions.en.md)

Suppose a call ends without agreement. Which frame would incorrectly announce a deal? In the example, beat 4 changes both stage and map. Edit both if the outcome changes. Beat 7 clears the cues. All parties here are fictional.

Use JSON version 1. Each track contains increasing [beat, value] keys. A value lasts until changed or cleared with null. Time in seconds equals offset + beat × 60 / BPM, including the prologue. This is a small scene fragment for a three-way call. Match beats, actors and places to your story before rendering.

```json
{
  "version": 1,
  "actors": {
    "west": {
      "name": "A",
      "bands": [
        "#3e8de6",
        "#fffcee"
      ]
    },
    "east": {
      "name": "B",
      "bands": [
        "#f5dc68",
        "#973145"
      ]
    },
    "grid": {
      "name": "C"
    }
  },
  "places": {
    "west": [
      -25,
      34
    ],
    "east": [
      24,
      36
    ],
    "grid": [
      0,
      52
    ]
  },
  "tracks": {
    "stage": [
      [
        0,
        {
          "action": "call",
          "cast": [
            "west",
            "east",
            "grid"
          ],
          "label": "Talks"
        }
      ],
      [
        4,
        {
          "action": "agree",
          "cast": [
            "west",
            "east",
            "grid"
          ],
          "label": "Deal"
        }
      ],
      [
        7,
        null
      ]
    ],
    "map": [
      [
        0,
        [
          "grid",
          "west",
          "east",
          "fork"
        ]
      ],
      [
        4,
        [
          "west",
          "east"
        ]
      ],
      [
        7,
        null
      ]
    ]
  }
}
```

## Who acts, where and when?

- Define each participant in `actors` with a `name` and optional `icon` file inside the scene folder. Set `left` and `right` by ID. The short `relation` line can change without swapping either participant.

- Define `places` as longitude and latitude in degrees. On the `map` track, use `["a"]` for a point, `["a","b"]` for a link and `["a","b","break"]` for an interruption. The [offline coastline](../renderer/assets/COAST.md) shows no national boundaries.

- Each `tracks.stage` entry is a beat and an object such as `{"action":"call","cast":["west","east","grid"],"label":"Grid calling"}`. This replaces the lower panel during the main timeline until the next key. Use `null` to restore the usual lanes. A longer gap gives the audience more time.

- Use no actors for `fill / cash / ask`, left and right for `offer / refuse`, left, right and top for `call / agree`, and one for `blink / shock`. Keep the same order through a deal. Actors accept one to five hex colors in `bands` or a local `icon` for the face. Expressions and waveforms are illustrative.

- In `tracks.map`, use `["grid","west","east","fork"]` with the source first. These IDs come from `places`. Map timing is independent of the cast. Lines show contact, not quantities.

- A supplied `title` or `detail` track controls that line independently. Use up to 34 or 60 characters respectively. Omit the track to keep the CSV text.

## Which measurements must remain comparable?

- The optional `comparison` uses a beat window (`start`, `end`), a series `name` and at least two increasing `[row, price]` pairs in `points`. Count CSV rows from zero without the header. All referenced rows must already be visible by the start. Use `focus` for a sampled row and `primary` for the main label. Use `--linear` for nonpositive values.

- For repeated dates, include a `time` column with strictly increasing local times on that day, such as `09:30` and `09:30:01`. Normalize time zones before importing.

- Top-level `"runs":[{"row":9,"beats":[24,25,26,27,28,29]}]` distributes the move from row 8 to row 9 over six beats. Rows start at zero. Beats include the opening. Choose at least two increasing beats inside the move, leaving two frames on each side and at least four frames and 0.12 seconds between cues after rounding. Flat moves are invalid. Rising legs use lifts with an optional final CSV burst. Falling legs use lightning. Recorded tails fade before the next hit. These replace the arrival effect on the main pass. The next quote still appears at its original time. Extra impacts add no observations.

- Top-level `"zero":{"start":22.5,"end":32}` requires `--linear`. It fits zero and the moving tip over that interval, with up to 0.6 beats of easing on each side. Avoid comparison shots. Check framing separately for long wicks. Omit it for automatic tracking.

- `--inspect` reports `run_rows`, `hits` and `zero_beat_range_y540`. The last field gives the start and end beats and the zero line's y coordinate at 540 pixels wide.

## Does a rewind clarify the opening?

Use a separate opening JSON for --opening. Row numbers start at zero. Keep land ≤ start < end. beats and rewind last 1–128 beats. hook and back carry the question and the destination date.
```json
{"start": 3, "end": 6, "land": 1, "beats": 6, "rewind": 3, "hook": "How did we get here?", "back": "1999"}
```