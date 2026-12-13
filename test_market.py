"""Regression tests use synthetic data and local temporary files only."""
import tempfile
import unittest
import wave
from pathlib import Path

import av
import numpy as np

from market_cinema import RATE, effects, render
from timeline import Timeline, read_points
from visuals import font_file


class CinemaTests(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.src = Path(td.name) / "story.csv"
        self.out = self.src.with_suffix(".mp4")
        self.header = "date,close,beat,effect\n"
        self.rows = "2020-01-01,10,0,\n2020-01-02,22,1,burst\n2020-01-03,14,2,strike\n"
        self.src.write_text(self.header+self.rows, encoding="utf-8")

    def test_invalid_input(self):
        for row in ["2020-01-03,13,3,", "2020-01-04,12,2,",
                    "2020-01-04,nan,3,", "2020-01-04,0,3,",
                    "2020-01-04,20,3,strike", "2020-01-04,11,3,burst",
                    "2020-01-04,11,3,invalid"]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                self.src.write_text(self.header+self.rows+row, encoding="utf-8")
                read_points(self.src)

    def test_wick_validation(self):
        self.src.write_text("date,close,beat,low,high\n2020-01-01,5,0,1,4\n",encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "low"):
            read_points(self.src)

    def test_timing(self):
        track = Timeline(read_points(self.src), 120, 60, .25)
        np.testing.assert_allclose(track.pos[[15,45,75]], [0,1,2])
        self.assertTrue(np.all(np.diff(track.pos)>=0))
        self.assertTrue(np.isfinite(track.scale).all())
        self.assertEqual([s for s, _ in effects(track)], [36000,60000])
        for f in range(track.frames):
            pos,cx,cy,dx,dy = track.camera(f)
            self.assertAlmostEqual(cx+pos*dx,track.x[f])
            self.assertAlmostEqual(cy+track.tip[f]*dy,track.y[f])

    def test_flat_series_and_dense_input(self):
        self.src.write_text("date,close,beat\n2020-01-01,6,0\n2020-01-02,6,1\n",encoding="utf-8")
        data = read_points(self.src)
        self.assertTrue(np.isfinite(Timeline(data).scale).all())
        self.src.write_text(self.src.read_text().replace(",6,1",",6,0.001"),encoding="utf-8")
        with self.assertRaises(ValueError):
            Timeline(read_points(self.src))

    def test_preserve_output(self):
        self.out.write_bytes(b"existing")
        with self.assertRaises(FileExistsError):
            render(self.src,self.out,"TEST")
        self.assertEqual(self.out.read_bytes(),b"existing")

    def test_mux_and_short_song(self):
        try:
            font_file()
        except ValueError:
            self.skipTest("Install a supported system font for the rendering test")
        wav = self.src.with_suffix(".wav")
        for seconds in (.1, 2):
            with wave.open(str(wav),"wb") as w:
                w.setparams((1,2,RATE,0,"NONE",""))
                w.writeframes(bytes(2*round(RATE*seconds)))
            if seconds < 1:
                with self.assertRaisesRegex(ValueError,"音乐不足"):
                    render(self.src,self.out,"TEST",240,24,music=wav)
                self.assertFalse(self.out.exists())
            else:
                render(self.src,self.out,"TEST",240,24,music=wav)
        with av.open(str(self.out)) as movie:
            self.assertEqual(movie.streams.audio[0].sample_rate,RATE)
            frames = list(movie.decode(video=0))
            self.assertEqual(len(frames),36)
            self.assertEqual((frames[0].width,frames[0].height),(540,960))
            self.assertTrue(all(a.pts<b.pts for a,b in zip(frames,frames[1:])))


if __name__=="__main__":
    unittest.main()

