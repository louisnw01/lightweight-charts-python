"""Headless regression for legend updates across sparse, synchronized panes."""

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


@unittest.skipUnless(sync_playwright, "Playwright is required for headless legend tests")
class SynchronizedLegendTest(unittest.TestCase):
    def test_parent_hover_outside_subchart_data_does_not_crash(self):
        chart = JupyterChart(inner_height=0.6)
        child = chart.create_subchart(position="bottom", width=1, height=0.4, sync=True)
        child.legend(visible=True)
        times = pd.date_range("2025-01-02", periods=8)
        chart.set(pd.DataFrame({
            "time": times,
            "open": [100] * 8, "high": [102] * 8,
            "low": [98] * 8, "close": [101] * 8,
        }))
        line = child.create_line("MACD")
        line.set(pd.DataFrame({"time": times[3:], "MACD": [1.0, 2.0, 0.0, 1.0, 2.0]}))
        chart.run_script(f"window.testCharts = {{parent: {chart.id}, child: {child.id}}};")

        with tempfile.TemporaryDirectory() as directory:
            html = Path(directory) / "chart.html"
            scripts = "\n".join(chart.win.final_scripts)
            html.write_text(chart._html + "\n" + scripts + "\n</script></body></html>", encoding="utf-8")
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    executable_path=os.environ.get("LWC_CHROMIUM_EXECUTABLE"),
                )
                try:
                    page = browser.new_page()
                    errors = []
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    page.goto(html.as_uri())
                    page.evaluate("testCharts.parent.chart.timeScale().fitContent()")
                    values = []
                    for i in (0, 3, 5, 0):
                        when = int(times[i].timestamp())
                        x = page.evaluate("(t) => testCharts.parent.chart.timeScale().timeToCoordinate(t)", when)
                        self.assertIsNotNone(x)
                        page.mouse.move(x, 75)
                        values.append(page.evaluate("testCharts.child.legend._lines[0].div.textContent"))
                    self.assertEqual(errors, [])
                    self.assertIn("1.00", values[1])
                    self.assertIn("0.00", values[2])
                    self.assertEqual(values[3], "")
                finally:
                    browser.close()
