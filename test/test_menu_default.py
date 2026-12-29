"""Browser regression for top-bar menus (requires Playwright and Chromium)."""
import os
import unittest
from pathlib import Path

from lightweight_charts import AbstractChart, Window


class MenuDefaultTest(unittest.TestCase):
    def test_menu_displays_requested_default(self):
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            self.skipTest('Playwright is not installed')

        scripts = []
        chart = AbstractChart(Window(run_script=scripts.append))
        chart.topbar.menu('timeframe', ('1 min', '5 mins', '1 h'),
                          default='5 mins', func=lambda _: None)
        chart.topbar.menu('interval', ('Daily', 'Weekly'), func=lambda _: None)
        self.assertEqual(chart.topbar['timeframe'].value, '5 mins')

        html = Path(__file__).resolve().parents[1] / 'lightweight_charts/js/index.html'
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(
                executable_path=os.environ.get('LWC_CHROMIUM_EXECUTABLE'))
            try:
                page = browser.new_page()
                page.goto(html.as_uri())
                page.evaluate('window.callbackFunction = (message) => { window.lastCallback = message; }')
                page.add_script_tag(content='\n'.join(scripts))
                page.get_by_role('button', name='Daily ↓', exact=True).wait_for()
                menu = page.get_by_role('button', name='5 mins ↓', exact=True)
                self.assertEqual(page.locator('.topbar-button').first.inner_text(), '5 mins ↓')
                menu.click()
                page.locator('.topbar-menu').get_by_role('button', name='1 h', exact=True).click()
                self.assertEqual(page.locator('.topbar-button').first.inner_text(), '1 h ↓')
                self.assertTrue(page.evaluate('window.lastCallback').endswith('_~_1 h'))
                scripts.clear()
                chart.topbar['timeframe'].update_items('15 mins', '30 mins')
                page.add_script_tag(content='\n'.join(scripts))
                page.get_by_role('button', name='15 mins ↓', exact=True).wait_for()
            finally:
                browser.close()
