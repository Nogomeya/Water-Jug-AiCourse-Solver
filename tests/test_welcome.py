"""Exercise the welcome callbacks without starting a graphical display."""
import unittest
from unittest.mock import Mock
from types import SimpleNamespace
from pathlib import Path

try:
    from welcome import WelcomeScreen
except ImportError:
    WelcomeScreen = None


@unittest.skipIf(WelcomeScreen is None, "Tk unavailable")
class WelcomeTests(unittest.TestCase):
    def test_resize_and_single_transition(self):
        self.assertTrue((Path(__file__).resolve().parents[1]/"assets"/"bsnu.png").is_file())
        s = Mock()
        s.busy, s.timer = False, None
        jobs = {}
        def schedule(delay, fn, *args):
            jobs[1] = (fn, args)
            return 1
        s.after = schedule
        s.after_cancel = jobs.pop
        for name in ("rounded", "pulse", "stop_pulse", "confetti"):
            setattr(s, name, getattr(WelcomeScreen, name).__get__(s))
        for w,h in ((912,602),(1272,792)):
            WelcomeScreen.draw(s, SimpleNamespace(width=w,height=h))
        labels = [call.kwargs["text"] for call in s.create_text.call_args_list]
        self.assertIn("Nagm eldin Abdelkader", labels)
        self.assertIn("Award Full Marks to Continue  →", labels)
        WelcomeScreen.celebrate(s)
        WelcomeScreen.celebrate(s)
        for _ in range(50):
            callback, args = jobs.pop(1)
            callback(*args)
        s.enter.assert_called_once()
        self.assertFalse(jobs)
