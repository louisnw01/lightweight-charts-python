"""Exercise the webview worker's error formatting without a GUI."""
import unittest
from unittest.mock import Mock

from webview.errors import JavascriptException

from lightweight_charts.chart import PyWV


class JavascriptErrorReportingTest(unittest.TestCase):
    def test_webview_errors_keep_the_script_and_available_details(self):
        cases = [
            ({"name": "ReferenceError", "message": "probe is not defined"},
             "ReferenceError[?:?]", "probe is not defined"),
            ({"name": "NotFoundError", "line": 6, "column": 55,
              "stack": "removeChild@[native code]"},
             "NotFoundError[6:55]", "removeChild@[native code]"),
            ({"name": "TypeError", "line": 7, "column": 2,
              "message": "not callable"},
             "TypeError[7:2]", "not callable"),
            ("plain error", "plain error", "plain error"),
        ]
        for payload, location, message in cases:
            with self.subTest(payload=payload):
                script = "probe()"
                original = JavascriptException(payload)
                worker = PyWV.__new__(PyWV)
                worker.is_alive = True
                worker.queue = Mock()
                worker.queue.get.return_value = (0, script)
                window = Mock()
                window.evaluate_js.side_effect = original
                worker.windows = [window]

                with self.assertRaises(JavascriptException) as exc:
                    worker.loop()

                self.assertIn(script, str(exc.exception))
                self.assertIn(location, str(exc.exception))
                self.assertIn(message, str(exc.exception))
                self.assertIs(exc.exception.__cause__, original)
                window.evaluate_js.assert_called_once_with(script)
