import unittest

import pandas as pd

from lightweight_charts.abstract import SeriesCommon


class TestDatetimeFormat(unittest.TestCase):
    def setUp(self):
        self.series = SeriesCommon.__new__(SeriesCommon)
        self.series.name = ''
        self.series._interval = 1
        self.series.offset = 0

    def _format_time(self, values):
        df = pd.DataFrame({'time': values, 'value': [1.0] * len(values)})
        return self.series._df_datetime_format(df)['time'].tolist()

    def test_datetime_units(self):
        timestamp = pd.Timestamp('2024-01-02 03:04:05')
        expected = 1704164645
        for unit in ('ns', 'us', 'ms', 's'):
            with self.subTest(unit=unit):
                values = pd.Series([timestamp]).astype(f'datetime64[{unit}]')
                self.assertEqual(self._format_time(values), [expected])

    def test_timezone_aware(self):
        expected = 1704164645
        utc = pd.Timestamp('2024-01-02 03:04:05', tz='UTC')
        for tz in ('UTC', 'America/New_York', 'Europe/Moscow'):
            with self.subTest(tz=tz):
                values = pd.Series([utc.tz_convert(tz)])
                self.assertEqual(self._format_time(values), [expected])

    def test_timezone_aware_strings(self):
        expected = 1704164645
        values = pd.Series(['2024-01-02 03:04:05+00:00'])
        self.assertEqual(self._format_time(values), [expected])


if __name__ == '__main__':
    unittest.main()
