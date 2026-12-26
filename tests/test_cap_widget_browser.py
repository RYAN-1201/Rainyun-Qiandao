"""Browser fixture test for Cap widget inspection and click helpers."""
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


HTML = """<!doctype html>
<html><body>
<cap-widget id="w"></cap-widget>
<script>
class CapWidget extends HTMLElement {
  constructor() {
    super();
    this.token = null;
    const root = this.attachShadow({mode: 'open'});
    root.innerHTML = `
      <div class="captcha">
        <div class="captcha-trigger" role="button">
          <span class="label active">点击验证</span>
        </div>
      </div>`;
    root.querySelector('.captcha-trigger').addEventListener('click', () => {
      const label = root.querySelector('.label.active');
      const captcha = root.querySelector('.captcha');
      label.textContent = '正在验证...';
      captcha.setAttribute('data-state', 'solving');
      root.querySelector('.captcha-trigger').setAttribute('disabled', 'true');
      setTimeout(() => {
        label.textContent = '完成验证';
        captcha.setAttribute('data-state', 'done');
        this.token = 'fixture-token';
        this.dispatchEvent(new CustomEvent('solve', {detail: {token: this.token}}));
      }, 300);
    });
  }
}
customElements.define('cap-widget', CapWidget);
</script>
</body></html>
"""


class FakeLogger:
    def info(self, *_args, **_kwargs):
        pass

    def warning(self, *_args, **_kwargs):
        pass


@unittest.skipUnless(os.path.exists("/usr/bin/google-chrome") or os.path.exists("/usr/local/bin/google-chrome"),
                     "Chrome is required for the Cap widget fixture test")
class CapWidgetBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options

        cls._tmpdir = tempfile.TemporaryDirectory()
        cls.page = Path(cls._tmpdir.name) / "cap.html"
        cls.page.write_text(HTML, encoding="utf-8")
        ops = Options()
        ops.add_argument("--headless=new")
        ops.add_argument("--no-sandbox")
        ops.add_argument("--disable-dev-shm-usage")
        ops.add_argument("--disable-gpu")
        cls.driver = webdriver.Chrome(options=ops)

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()
        cls._tmpdir.cleanup()

    def test_inspect_click_and_solve(self):
        from rainyun import (
            classify_cap_widget_state,
            click_cap_trigger,
            inspect_cap_widgets,
            wait_for_cap_after_click,
        )

        self.driver.get(self.page.as_uri())
        infos = inspect_cap_widgets(self.driver)
        self.assertEqual(len(infos), 1)
        self.assertEqual(classify_cap_widget_state(infos[0]), "ready")
        self.assertTrue(click_cap_trigger(self.driver, 3, FakeLogger()))
        result = wait_for_cap_after_click(self.driver, FakeLogger(), timeout_seconds=5, max_retries=1)
        self.assertEqual(result, "solved")
        solved = inspect_cap_widgets(self.driver)[0]
        self.assertTrue(solved.get("token_present"))
        self.assertEqual(solved.get("kind"), "solved")


if __name__ == "__main__":
    unittest.main()
