"""Scene-mode tests need no private media or remote data."""
import json
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

import av
import numpy as np
from PIL import Image

from market_cinema import RATE, cues_for, music_segment, render
from scene_view import shortest
from timeline import Timeline, read_points
from visuals import Renderer, font_file

ROOT = Path(__file__).resolve().parent
CSV = ROOT/"examples/island.csv"
OPEN = ROOT/"examples/island.json"
PLAN = ROOT/"examples/island.scene.json"


class SceneTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.config = json.loads(PLAN.read_text(encoding="utf-8"))
        self.scene = self.root/"scene.json"

    def timeline(self, config=None, **kw):
        self.scene.write_text(json.dumps(self.config if config is None else config), encoding="utf8")
        return Timeline(read_points(CSV, linear=True), 104, linear=True,
                        opening=OPEN, scene=self.scene, **kw)

    def font(self):
        try:
            return font_file()
        except ValueError:
            self.skipTest("Install a test font for image integration checks")

    def wav(self, name, seconds=.2):
        with wave.open(str(self.root/(name+".wav")), "wb") as f:
            f.setparams((2, 2, RATE, 0, "NONE", ""))
            pattern = np.arange(round(seconds*RATE))%441
            f.writeframes(np.column_stack((pattern, -pattern)).astype("<i2").tobytes())

    def test_independent_clocks_and_no_duplicate_fade(self):
        self.config["tracks"]["title"].insert(1, [11, self.config["tracks"]["title"][0][1]])
        tl = self.timeline(offset=.23)
        scene = tl.scene
        self.assertEqual(scene.state("title", 11)[1:], (2, 2.5))
        self.assertEqual(scene.state("left", 18)[1], 9)
        self.assertEqual(scene.state("right", 18)[:2], ("grid", .5))
        self.assertEqual(scene.state("relation", 27.75)[0], "恢复送电")
        self.assertIsNone(scene.state("title", 8.99)[0])
        self.assertAlmostEqual(tl.times[3], .23+9*tl.beat)
        self.assertEqual(scene.state("title", 9)[0], tl.data[3].event)

    def test_public_edits_share_cuts_and_prices(self):
        edits = []
        for name in ("island", "island.en"):
            prefix = "examples/" + name
            tr = Timeline(read_points(ROOT/(prefix+".csv"), linear=True), 108, linear=True,
                          opening=ROOT/(prefix+".json"), scene=ROOT/(prefix+".scene.json"))
            self.assertEqual(tr.frames, 617)
            self.assertFalse(tr.scene.audit(tr)["warnings"])
            edits.append(tr)
        a, b = edits
        np.testing.assert_array_equal(a.times, b.times)
        np.testing.assert_array_equal(a.z, b.z)
        self.assertEqual(a.hits, b.hits)
        self.assertEqual({k:v.keys for k,v in a.scene.lanes.items()},
                         {k:v.keys for k,v in b.scene.lanes.items()})
        for i in (3,4):
            np.testing.assert_array_equal(a.scene.comparison[i], b.scene.comparison[i])

    def test_frame_rates_and_camera_direction(self):
        for fps in (24, 30, 60):
            tr = self.timeline(fps=fps)
            time = np.arange(tr.frames)/fps
            rewind = (time >= tr.opening["reverse_at"]) & (time < tr.opening["resume_at"])
            self.assertTrue(np.all(np.diff(tr.pos[rewind]) <= 0))
            self.assertTrue(np.all(np.diff(tr.pos[time >= tr.times[3]]) >= 0))
            self.assertFalse(any(tr.opening["reverse_at"] <= t < tr.times[3] for t, _, _ in tr.hits))
            self.assertTrue(np.all((tr.y > 73) & (tr.y < 349)))
            self.assertFalse(tr.scene.audit(tr)["warnings"])
            for f in range(tr.frames):
                u, x, y, dx, dy = tr.camera(f)
                self.assertAlmostEqual(x+u*dx, tr.x[f])
                self.assertAlmostEqual(y+tr.tip[f]*dy, tr.y[f])

    def test_same_day_prices_are_explicit_and_strict(self):
        p = self.root/"input.csv"
        for start, end in [("10:00","10:00:00"), ("","09:30"), ("12:45","11:00"),
                           ("25:00","26:00"), ("",""), ("09:23+09:00","10:00")]:
            p.write_text(f"date,time,close,beat\n2020-01-01,{start},10,0\n2020-01-01,{end},5,2\n")
            with self.assertRaises(ValueError):
                read_points(p)
        p.write_text("date,time,close,beat\n2020-01-01,09:30,10,0\n2020-01-01,09:30:01,5,2\n")
        self.assertEqual(read_points(p)[1].clock, "09:30:01")

    def test_invalid_inputs_fail_before_render(self):
        for config in [
            dict(version=True), dict(tracks={"unknown": []}),
            dict(tracks={"left": [[1, "ghost"]]}), dict(tracks={"title": [[1,"A"],[1,"B"]]}),
            dict(tracks={"map": [[1, ["grid", "factory", "burst"]]]}),
            dict(tracks={"detail": [[78, "offscreen"]]}), dict(places={"X":[181, 0]}),
            dict(actors={"x": {"name":"X","icon":"../asset.png"}}),
            dict(comparison=dict(self.config["comparison"], start=29)),
            dict(comparison=dict(self.config["comparison"], points=[[9, 8], [8, 9]])),
            dict(comparison=dict(self.config["comparison"], points=[[5, 1], [9, float("nan")]]))
        ]:
            with self.subTest(config=config), self.assertRaises(ValueError):
                self.timeline(dict(self.config, **config))

    def test_comparison_cannot_move_quotes_or_leak_a_future_row(self):
        tr = self.timeline()
        other = self.timeline(dict(version=1, tracks={}))
        for key in ("times", "pos", "z", "tip"):
            np.testing.assert_array_equal(getattr(tr, key), getattr(other, key))
        before = np.arange(tr.frames)/tr.fps < 32*tr.beat
        np.testing.assert_array_equal(tr.y[before], other.y[before])
        f = round(34*tr.beat*tr.fps)
        _, x, y, dx, dy = tr.camera(f)
        rows, prices = tr.scene.comparison[3:5]
        self.assertTrue(np.all((x+rows*dx>=0) & (x+rows*dx<=270)))
        self.assertTrue(np.all((y-prices*dy>=73) & (y-prices*dy<=349)))

    def test_default_scene_has_no_synthetic_fallback(self):
        tr = self.timeline()
        self.assertEqual(list(cues_for(tr, None)), [])
        with self.assertRaises(ValueError):
            list(cues_for(tr, self.root))

    def test_recorded_sweep_and_non_overlapping_tails(self):
        tr = self.timeline()
        for key in ("zoom", "kick", "thunder", "electric", "fireworks"):
            self.wav(key)
        with patch("market_cinema.effects", side_effect=AssertionError("synthesis")):
            clips = list(cues_for(tr, self.root))
        starts = [i for i, _ in clips]
        a, b = [round(tr.opening[k]*RATE) for k in ("reverse_at","resume_at")]
        self.assertEqual(starts, sorted(starts))
        self.assertEqual(sum(a <= i < b for i in starts), 1)
        self.assertTrue(all(i+v.shape[1] <= a for i,v in clips if i < a))
        self.assertTrue(all(i+v.shape[1] <= b for i,v in clips if a <= i < b))
        self.assertTrue(all(v.shape[0] == 2 and np.isfinite(v).all() for _,v in clips))
        self.assertTrue(any(np.any(v[0] != v[1]) for _,v in clips))

    def test_wide_to_close_landing_does_not_throw_tip_offscreen(self):
        # A quiet positive plateau, a deep cross-zero plunge, then a tiny new low.
        from datetime import date, timedelta
        from timeline import Point
        prices = [50+i*.02 for i in range(25)] + [10, 0, -38, -39, 8]
        points = [Point(date(2024, 1, 1)+timedelta(days=i), v, v, v, float(i),
                        "", "strike" if i in (27, 28) else "")
                  for i, v in enumerate(prices)]
        op = self.root/"opening.json"
        op.write_text(json.dumps(dict(start=24, end=28, land=1,
                                       beats=5, rewind=3, hook="Test", back="Back")))
        self.scene.write_text('{"version":1,"tracks":{}}')
        for fps in (24, 30, 60):
            tr = Timeline(points, 104, fps, linear=True, opening=op, scene=self.scene)
            self.assertTrue(np.all((tr.y > 73) & (tr.y < 349)))
            self.assertEqual(tr.scene.audit(tr)["warnings"], [])
            f = round(tr.times[28]*fps)
            self.assertGreater(tr.y[f], tr.y[f-round(.14*fps)])
            for i in range(tr.opening["land"], len(points)):
                shown = int(np.ceil(tr.times[i]*fps-1e-9))
                self.assertEqual(tr.pos[shown], i)
                if tr.times[i] > tr.opening["resume_at"]:
                    self.assertLess(tr.pos[shown-1], i)

    def test_short_caption_report_and_clear(self):
        t = self.timeline(dict(version=1, tracks={"title": [[9, "A"], [9.5, None]]}))
        self.assertIn("title", t.scene.audit(t)["warnings"][0])
        self.assertIsNone(t.scene.state("title", 9.5)[0])

    def test_comparison_marker_must_reference_a_real_sample(self):
        self.config["comparison"]["focus"] = 6
        with self.assertRaisesRegex(ValueError, "focus"):
            self.timeline()
        t = self.timeline(dict(version=1, tracks={"map": [[0, ["port"]]]},
                               places={"port": [179, 58]}))
        self.assertEqual(t.scene.state("map", 3)[0], ("port",))

    def test_invalid_music_offset_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "music-start"):
            render(CSV, self.root/"invalid.mp4", "Test", linear=True, music_start=1)

    def test_music_cut_does_not_loop(self):
        self.wav("song", 1)
        path = self.root/"song.wav"
        whole = np.concatenate(list(music_segment(path, 0)), axis=1)
        part = np.concatenate(list(music_segment(path, .317)), axis=1)
        np.testing.assert_array_equal(whole[:,round(.317*RATE):], part)

    def test_map_icons_and_deterministic_seeking(self):
        self.assertEqual(shortest(-358), 2)
        Image.new("RGBA", (55, 35), (80,120,230,255)).save(self.root/"point.png")
        self.config["actors"]["island"]["icon"] = "point.png"
        tr = self.timeline()
        for width in (540, 1080):
            r = Renderer(tr, "Demo", self.font(), width)
            f = round(18*tr.beat*tr.fps)
            frame = r.frame(f)
            self.assertEqual(frame.shape, (width*16//9, width, 3))
            r.frame(30)
            np.testing.assert_array_equal(frame, r.frame(f))

    def test_render_with_recordings(self):
        p = self.root/"ticks.csv"
        p.write_text("date,close,beat,effect\n2020-01-01,10,0,\n2020-01-02,15,1,lift\n")
        self.scene.write_text('{"version":1,"tracks":{"title":[[0,"Test"]]}}')
        self.wav("kick")
        out = self.root/"demo.mp4"
        render(p, out, "Test", 240, 24, font=self.font(), scene=self.scene, sfx_dir=self.root)
        with av.open(str(out)) as cap:
            self.assertEqual(cap.streams.video[0].frames, 30)
            self.assertEqual(cap.streams.audio[0].sample_rate, RATE)


if __name__ == "__main__":
    unittest.main()