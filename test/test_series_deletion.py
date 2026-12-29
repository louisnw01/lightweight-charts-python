"""Run with Playwright and Chromium to check legend-backed series deletion."""
import os
import unittest
from pathlib import Path

from lightweight_charts import AbstractChart, Window


class SeriesDeletionTest(unittest.TestCase):
    def test_delete_series_with_legend_rows(self):
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            self.skipTest("Playwright is not installed")

        scripts = []
        chart = AbstractChart(Window(run_script=scripts.append))
        chart.legend(visible=True)
        line = chart.create_line("Remove line")
        histogram = chart.create_histogram("Remove histogram")
        chart.create_line("Keep line")

        html = Path(__file__).resolve().parents[1] / "lightweight_charts/js/index.html"
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                executable_path=os.environ.get("LWC_CHROMIUM_EXECUTABLE")
            )
            try:
                page = browser.new_page()
                page.goto(html.as_uri())
                page.add_script_tag(content="\n".join(scripts))
                names = f"{chart.id}.legend._lines.map(item => item.name)"
                self.assertEqual(
                    page.evaluate(names), ["Remove line", "Remove histogram", "Keep line"]
                )
                page.evaluate(f"window.legendRows = {chart.id}.legend._lines.map(item => item.row)")
                scripts.clear()
                line.delete()
                histogram.delete()
                self.assertEqual([s.name for s in chart.lines()], ["Keep line"])
                page.evaluate("() => {" + "\n".join(scripts) + "}")
                self.assertEqual(page.evaluate(names), ["Keep line"])
                self.assertEqual(
                    page.evaluate("window.legendRows.map(row => row.isConnected)"),
                    [False, False, True],
                )
            finally:
                browser.close()
