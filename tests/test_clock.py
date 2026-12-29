import unittest

from control_your_time.clock import IDLE, PAUSED, RUNNING, Clock, format_elapsed


class FakeTime:
    def __init__(self):
        self.value = 100.0

    def __call__(self):
        return self.value


class FormatTest(unittest.TestCase):
    def test_minutes_and_seconds_wrap_at_sixty(self):
        self.assertEqual(format_elapsed(3723), "01:02:03")

    def test_hours_go_past_a_day(self):
        self.assertEqual(format_elapsed(90000), "25:00:00")


class ClockTest(unittest.TestCase):
    def setUp(self):
        self.time = FakeTime()
        self.clock = Clock(self.time)

    def wait(self, seconds):
        self.time.value += seconds

    def test_pause_is_not_counted(self):
        self.clock.start()
        self.wait(10)
        self.clock.toggle_pause()
        self.wait(50)
        self.clock.toggle_pause()
        self.wait(5)
        self.assertEqual(self.clock.elapsed(), 15)
        self.assertEqual(self.clock.state, RUNNING)

    def test_time_is_kept_while_paused(self):
        self.clock.start()
        self.wait(10)
        self.clock.toggle_pause()
        self.wait(50)
        self.assertEqual(self.clock.elapsed(), 10)
        self.assertEqual(self.clock.state, PAUSED)

    def test_pause_before_start_does_nothing(self):
        self.clock.toggle_pause()
        self.clock.toggle_pause()
        self.assertEqual(self.clock.state, IDLE)
        self.assertEqual(self.clock.elapsed(), 0)

    def test_second_start_keeps_the_session(self):
        self.clock.start()
        self.wait(10)
        self.clock.start()
        self.assertEqual(self.clock.elapsed(), 10)

    def test_reset_returns_to_idle(self):
        self.clock.start()
        self.wait(10)
        self.clock.reset()
        self.assertEqual(self.clock.state, IDLE)
        self.assertEqual(self.clock.elapsed(), 0)


if __name__ == "__main__":
    unittest.main()
