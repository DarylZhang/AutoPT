import time
from typing import Dict, Any, List
from playwright.sync_api import sync_playwright, Page, Request

class SmartScanner:
    def __init__(self):
        self.intercepted_apis: List[Dict[str, Any]] = []

    def _handle_request(self, request: Request):
        """
        Callback to intercept network requests.
        Filters for XHR/Fetch requests that might be API calls.
        """
        if request.resource_type in ["xhr", "fetch"]:
            try:
                # Attempt to parse JSON body if it exists
                body = request.post_data_json
            except Exception:
                body = request.post_data

            self.intercepted_apis.append({
                "url": request.url,
                "method": request.method,
                "headers": request.headers,
                "body_sample": body,
                "resource_type": request.resource_type
            })

    def scan(self, url: str) -> Dict[str, Any]:
        """
        Scans the target URL for DOM elements and API endpoints.
        """
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context()
            page = context.new_page()

            # Register request interceptor
            page.on("request", self._handle_request)

            print(f"[*] Scanning {url}...")
            try:
                page.goto(url, wait_until="networkidle")
                # Wait a bit for any delayed JS execution
                time.sleep(2) 
            except Exception as e:
                print(f"[!] Error loading page: {e}")
                browser.close()
                return {"dom": [], "apis": []}

            # Passive DOM parsing
            dom_elements = self._parse_dom(page)

            browser.close()

            return {
                "dom": dom_elements,
                "apis": self.intercepted_apis
            }

    def _parse_dom(self, page: Page) -> List[Dict[str, Any]]:
        """
        Extracts interactive elements (inputs, buttons, forms) from the page.
        """
        elements = []
        
        # Find all input fields
        inputs = page.query_selector_all("input")
        for inp in inputs:
            elements.append({
                "tag": "input",
                "type": inp.get_attribute("type"),
                "name": inp.get_attribute("name"),
                "id": inp.get_attribute("id"),
                "placeholder": inp.get_attribute("placeholder"),
                "outer_html": inp.evaluate("el => el.outerHTML")
            })

        # Find all buttons
        buttons = page.query_selector_all("button")
        for btn in buttons:
            elements.append({
                "tag": "button",
                "text": btn.inner_text(),
                "id": btn.get_attribute("id"),
                "type": btn.get_attribute("type"),
                "outer_html": btn.evaluate("el => el.outerHTML")
            })
            
        # Find all textareas
        textareas = page.query_selector_all("textarea")
        for txt in textareas:
             elements.append({
                "tag": "textarea",
                "name": txt.get_attribute("name"),
                "id": txt.get_attribute("id"),
                "outer_html": txt.evaluate("el => el.outerHTML")
            })

        return elements
