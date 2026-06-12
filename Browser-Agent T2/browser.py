from playwright.sync_api import sync_playwright


class Browser:
    def __init__(self):
        self.p = sync_playwright().start()

        self.browser = self.p.chromium.launch(
            headless=False,
            args=["--start-maximized"]
        )

        self.context = self.browser.new_context()
        self.page = self.context.new_page()

    def goto(self, url):
        self.page.goto(url, wait_until="domcontentloaded", timeout=60000)

    def click(self, selector):
        self.page.wait_for_selector(selector, timeout=60000)
        self.page.click(selector)

    def type(self, selector, text):
        self.page.wait_for_selector(selector, timeout=60000)
        self.page.fill(selector, text)

    def press_enter(self):
        self.page.keyboard.press("Enter")

    def get_text(self, selector):
        self.page.wait_for_selector(selector, timeout=60000)
        return self.page.inner_text(selector)

    def close(self):
        self.context.close()
        self.browser.close()
        self.p.stop()