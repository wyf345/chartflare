import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from timeline import Timeline, read_points
from visuals import Renderer, font_file

ROOT = Path(__file__).parent / "examples"


class RelayTest(unittest.TestCase):
    def setUp(self):
        self.data = read_points(ROOT/"relay.csv", linear=True)
        self.plan = ROOT/"relay.scene.json"

    def test_one_leg_six_hits_same_quotes(self):
        tr = Timeline(self.data, bpm=104, fps=60, offset=.21, linear=True, scene=self.plan)
        hits = [h for h in tr.hits if h[2] == 9]
        self.assertEqual(len(hits), 6)
        for instant, kind, row in hits:
            self.assertEqual(kind, "strike")
            f = round(instant*tr.fps)
            self.assertLess(tr.pos[f], row)
            self.assertGreater(tr.y[f+1], tr.y[f-1])
        self.assertTrue(np.all(np.diff(tr.pos) >= -1e-10))
        arrival = np.ceil(tr.times*tr.fps-1e-9).astype(int)
        np.testing.assert_allclose(tr.pos[arrival], np.arange(len(self.data)))
        self.assertEqual(tr.scene.state("map", 14)[0][-1], "fork")
        beat = (np.arange(tr.frames)/tr.fps-tr.offset)/tr.beat
        zero = tr.y-tr.tip*tr.scale
        locked = zero[(beat>=22.5)&(beat<=32)]
        self.assertLess(np.ptp(locked), 1e-7)
        self.assertTrue(86 < locked[0] < 332)

    def test_invalid_runs_and_roles(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"scene.json"
            for cfg in ({"runs":[{"row":9,"beats":[24,24]}]},
                        {"runs":[{"row":9,"beats":[24,30]}]},
                        {"tracks":{"stage":[[1,{"action":"call","cast":[],"label":"x"}]]}}):
                path.write_text(json.dumps({"version":1,"tracks":{},**cfg}), encoding="utf8")
                with self.assertRaises(ValueError):
                    Timeline(self.data, linear=True, scene=path)

    def test_render_actions(self):
        try:
            font = font_file()
        except ValueError:
            self.skipTest("No display font installed")
        tr = Timeline(self.data, linear=True, scene=ROOT/"relay.en.scene.json")
        renderer = Renderer(tr, "Relay", font)
        for beat in (1,3,5,7,10,14,18,20.5,22,26):
            self.assertEqual(renderer.frame(round(beat*tr.fps*tr.beat)).shape, (960,540,3))
