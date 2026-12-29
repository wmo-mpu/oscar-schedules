import unittest
from datetime import datetime, timedelta

from oscar_schedules import Schedule, number_expected


class TestOffsetSchedules(unittest.TestCase):
    def setUp(self):
        self.midnight = datetime(2021, 10, 14)
        self.hourly = Schedule(interval=3600)

    def test_half_hour_reports_survive_six_hour_windows(self):
        # Issue #5: 24 reports on the hour plus 8 three-hourly reports at :30.
        schedules = [self.hourly, Schedule(min_from=30, interval=3 * 3600)]
        start = self.midnight - timedelta(hours=3)
        for i in range(4):
            lower = start + timedelta(hours=6 * i)
            self.assertEqual(number_expected(schedules, lower, lower + timedelta(hours=6)), 8)
        self.assertEqual(number_expected(schedules, start, start + timedelta(days=1)), 32)

    def test_full_day_starting_on_the_half_hour(self):
        offset = Schedule(
            hour_from=2, min_from=30, hour_to=2, min_to=29, interval=3 * 3600
        )
        schedules = [self.hourly, offset]
        end = self.midnight + timedelta(days=1)
        self.assertEqual(number_expected(schedules, self.midnight, end), 32)
        self.assertEqual(number_expected(schedules[::-1], self.midnight, end), 32)
        self.assertEqual((offset.diurnal_hour, offset.diurnal_min), (0, 0))

    def test_different_diurnal_bases(self):
        offset = Schedule(diurnal_min=30, interval=3 * 3600)
        end = self.midnight + timedelta(days=1)
        self.assertEqual(number_expected([self.hourly, offset], self.midnight, end), 32)

    def test_clipped_bounds_are_half_open(self):
        offset = Schedule(min_from=30, interval=3 * 3600)
        lower = self.midnight + timedelta(hours=3)
        report = lower + timedelta(minutes=30)
        self.assertEqual(number_expected(offset, lower, report), 0)
        self.assertEqual(number_expected(offset, report, report + timedelta(seconds=1)), 1)
        after = report + timedelta(seconds=1)
        self.assertEqual(number_expected(offset, after, report + timedelta(hours=3)), 0)

    def test_coincident_reports_across_midnight_count_once(self):
        # The hourly schedule spans midnight, the second starts on the next day.
        offset = Schedule(min_from=30, interval=1800)
        lower = self.midnight - timedelta(hours=1)
        upper = self.midnight + timedelta(hours=2)
        # 23:00, 23:30, 00:00, 00:30, 01:00, 01:30.
        self.assertEqual(number_expected([self.hourly, offset], lower, upper), 6)
