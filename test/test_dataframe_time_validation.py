import unittest

import pandas as pd

from lightweight_charts import AbstractChart, Window


class DataFrameTimeValidationTest(unittest.TestCase):
    def setUp(self):
        self.scripts = []
        self.chart = AbstractChart(Window(run_script=self.scripts.append))
        self.scripts.clear()

    def prices(self, timestamps):
        return pd.DataFrame({
            'time': timestamps,
            'open': [10, 11, 12],
            'high': [12, 13, 14],
            'low': [9, 10, 11],
            'close': [11, 12, 13],
        })

    def test_invalid_time_is_rejected_before_sending_candles(self):
        first = '2023-01-01 09:00'
        last = '2023-01-01 11:00'
        for times in (
            [first, 'bad date', last],
            [first, '', last],
            pd.to_datetime([first, None, last]),
        ):
            with self.subTest(times=times):
                with self.assertRaisesRegex(ValueError, "missing or invalid 'time'"):
                    self.chart.set(self.prices(times))
                self.assertEqual(self.scripts, [])

    def test_valid_data_and_missing_datetime_index(self):
        index = pd.date_range('2023-01-01 09:00', periods=3, freq='h')
        valid = self.prices(index).set_index('time')
        self.chart.set(valid)
        self.assertTrue(any('setData' in script for script in self.scripts))
        self.assertEqual(len(self.chart.candle_data), 3)

        self.scripts.clear()
        invalid = valid.set_axis(pd.DatetimeIndex([index[0], pd.NaT, index[2]]))
        with self.assertRaisesRegex(ValueError, "missing or invalid 'time'"):
            self.chart.set(invalid)
        self.assertEqual(self.scripts, [])
        self.assertEqual(len(self.chart.candle_data), 3)


if __name__ == '__main__':
    unittest.main()
