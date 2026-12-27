"""Headless drawing regression (install Playwright and Chromium to run)."""

import os
from pathlib import Path
import tempfile
import unittest

import pandas as pd

from lightweight_charts.widgets import JupyterChart

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None


@unittest.skipUnless(sync_playwright, "Playwright is required for headless drawing tests")
class DrawingLifecycleTest(unittest.TestCase):
    def test_delete_callback_horizontal_line_stops_hovering_over_detached_primitive(self):
        chart = JupyterChart(toolbox=True)
        chart.set(pd.DataFrame({
            "time": pd.date_range("2025-01-02", periods=5),
            "open": [100] * 5, "high": [102] * 5,
            "low": [98] * 5, "close": [101] * 5,
        }))
        tracked = chart.horizontal_line(101, func=lambda *_: None)
        unrelated = chart.horizontal_line(100)
        chart.run_script(
            f"window.drawingCountBeforeDeletion = {chart.id}.toolBox._drawingTool.drawings.length"
        )
        tracked.delete()
        tracked.delete()
        chart.run_script(f'''
            window.drawingCountAfterDeletion = {chart.id}.toolBox._drawingTool.drawings.length;
            {chart.id}.toolBox._drawingTool._onMouseMove({{point:{{x:50,y:50}}}});
            window.remainingLinePrice = {unrelated.id}.points[0].price;
        ''')

        with tempfile.TemporaryDirectory() as directory:
            html = Path(directory) / "drawing.html"
            html.write_text(chart._html + "\n</script></body></html>", encoding="utf-8")
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    executable_path=os.environ.get("LWC_CHROMIUM_EXECUTABLE"),
                )
                try:
                    page = browser.new_page()
                    errors = []
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    page.goto(html.as_uri())
                    self.assertEqual(page.evaluate("window.drawingCountBeforeDeletion"), 1)
                    self.assertEqual(errors, [])
                    self.assertEqual(page.evaluate("window.drawingCountAfterDeletion"), 0)
                    self.assertEqual(page.evaluate("window.remainingLinePrice"), 100)
                    self.assertNotIn(tracked.id, chart.win.handlers)
                finally:
                    browser.close()
