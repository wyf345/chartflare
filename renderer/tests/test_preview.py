import unittest
from pathlib import Path

from preview import keyframes, sheet
from timeline import Timeline, read_points
from visuals import Renderer, font_file


class PreviewTests(unittest.TestCase):
    def setUp(self):
        points = read_points(Path(__file__).parent/"fixtures/example.csv")
        self.track = Timeline(points, 108, 30, 0)

    def test_storyboard(self):
        frames = keyframes(self.track)
        self.assertEqual(frames, [104, 234, 338, self.track.frames - 1])
        image = sheet(Renderer(self.track, "Demo", font_file(None)), frames)
        self.assertEqual(image.size, (1600, 974))

    def test_no_effects_after_intro(self):
        track = Timeline(self.track.data, 108, 30, 40)
        track.hits = []
        frames = keyframes(track)
        self.assertEqual(len(set(frames)), 4)
        self.assertGreater(min(frames), 40 * track.fps)

    def test_custom_times(self):
        self.assertEqual(keyframes(self.track, [0, 1, 2, 3]), [0, 30, 60, 90])
        for end in [-1, float("nan"), self.track.duration]:
            with self.assertRaises(ValueError):
                keyframes(self.track, [0, 1, 2, end])