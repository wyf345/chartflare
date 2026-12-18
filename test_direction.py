"""Signed markets, time direction, audio and bilingual demo regressions."""
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np

from direction import load_opening
from market_cinema import RATE, soundtrack
from timeline import read_points, Timeline
from visuals import Renderer, font_file


class DirectionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)
        self.stem = Path(__file__).parent / "examples" / "island"
        self.plan = self.stem.with_suffix(".json")
        self.csv = self.stem.with_suffix(".csv")
        self.data = read_points(self.csv, linear=True)

    def timeline(self, **kw):
        return Timeline(self.data, linear=True, opening=self.plan, **kw)

    def test_linear_is_opt_in(self):
        with self.assertRaises(ValueError):
            read_points(self.csv)
        track = Timeline(self.data, linear=True)
        self.assertEqual(track.z[12], 0)
        self.assertEqual(track.z[13], 22)
        self.assertTrue(np.isfinite(track.scale).all())

    def test_forward_reverse_forward(self):
        for fps in (24, 30, 60):
            t = self.timeline(fps=fps, offset=.275)
            rev = t.opening["reverse_at"]
            end = t.opening["resume_at"]
            clock = np.arange(t.frames)/fps
            self.assertTrue(np.all(np.diff(t.pos[clock<rev]) >= -1e-9))
            self.assertTrue(np.all(np.diff(t.pos[(clock>=rev)&(clock<end)]) <= 1e-9))
            self.assertTrue(np.all(np.diff(t.pos[clock>=end]) >= -1e-9))
            self.assertAlmostEqual(t.pos[0], 10)
            self.assertAlmostEqual(t.pos[-1], len(self.data)-1)
            self.assertAlmostEqual(t.times[3], end)
            self.assertFalse(any(rev <= s < end for s,_,_ in t.hits))
            self.assertTrue(np.allclose(t.tip, np.interp(t.pos, np.arange(len(t.z)), t.z)))
            self.assertTrue(np.all(np.isfinite(t.y)))
            self.assertTrue(np.all((t.y>73) & (t.y<349)))

    def test_cue_order(self):
        t = self.timeline(bpm=120)
        cues = list(soundtrack(t))
        starts = [j for j,_ in cues]
        self.assertEqual(starts, sorted(starts))
        a, b = (round(t.opening[k]*RATE) for k in ("reverse_at", "resume_at"))
        self.assertEqual(starts.count(a), 1)
        self.assertEqual(len(cues[starts.index(a)][1]), b-a)
        self.assertTrue(all(j+len(x)<=a for j,x in cues if j<a))
        self.assertTrue(all(np.isfinite(x).all() for j,x in cues))

    def test_en_and_zh_prices_match(self):
        alt = read_points(self.stem.with_name("island.en.csv"), linear=True)
        self.assertEqual([(p.close,p.beat,p.effect) for p in self.data],
                         [(p.close,p.beat,p.effect) for p in alt])
        self.assertNotEqual(self.data[3].chapter, alt[3].chapter)
        self.assertEqual(len(self.timeline().chapters), 5)

    def test_invalid_plan_and_overspeed(self):
        cfg = load_opening(self.plan)
        file = self.tmp / "bad.json"
        for bad in [dict(end=99),dict(start=3,end=2),dict(land=-1),dict(land=12),
                    dict(hook=""),dict(rewind=0),dict(start=True),dict(beats=1,start=0,end=18)]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                file.write_text(json.dumps(dict(cfg, **bad)))
                Timeline(self.data,300,24,linear=True,opening=file)

    def test_all_zero_and_signed_start(self):
        target = self.tmp / "zero.csv"
        try:
            path = font_file()
        except ValueError:
            self.skipTest("No matching font")
        for start in (0,-3):
            target.write_text(f"date,close,beat\n2020-01-01,{start},0\n2020-01-02,0,1\n")
            t = Timeline(read_points(target, linear=True),linear=True)
            self.assertTrue(np.all(np.isfinite(t.scale)))
            self.assertEqual(Renderer(t,"Zero",path).frame(0).shape, (960,540,3))

    def test_csv_guardrails(self):
        target = self.tmp / "bad.csv"
        for last in ("2020-01-02,-2,1,,orphan", "2020-01-01,0,1,,", "2020-01-02,inf,1,,"):
            target.write_text("date,close,beat,event,detail\n2020-01-01,0,0,,\n"+last+"\n")
            with self.assertRaises(ValueError):
                read_points(target, linear=True)
