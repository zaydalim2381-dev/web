#!/usr/bin/env python3
"""
UNIVERSAL WEBSITE EXTRACTOR V36
Multi-threaded | Universal Browser | Full Sitemap | Internal Links | Per-Page Dynamic Height | Anti-Hang Protection | CSS Import Fix | Asset Paths | Router SPA | Head Meta | JSX Sanitize | Auto SPA Configs | Progress Save | PyAutoGUI Human Interaction | CAROUSEL & ANIMATION CAPTURE

Works with ANY website platform: WordPress, Shopify, Wix, Squarespace, Webflow, custom HTML, etc.
Uses SeleniumBase UC Mode + Playwright Stealth + Nodriver + curl_cffi
to bypass ALL bot protection and download complete websites.

STRICT RULES:
1. True React/Vite project
2. NO dangerouslySetInnerHTML  3. NO innerHTML  4. NO outerHTML
5. NO insertAdjacentHTML  6. NO DOMParser  7. NO createContextualFragment
8. NO __html  9. NO raw HTML blobs  10. Real JSX components only
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import re
import hashlib
import base64
import time
import math
import random
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse, urljoin, unquote
from datetime import datetime
from typing import Dict, List, Any, Optional, Set, Tuple
from dataclasses import dataclass, field
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
import numpy as np
from PIL import Image

STEALTH_AVAILABLE = {}
try:
    from seleniumbase import SB, Driver
    STEALTH_AVAILABLE["seleniumbase"] = True
except ImportError:
    STEALTH_AVAILABLE["seleniumbase"] = False
    print("WARN: SeleniumBase not installed. pip install seleniumbase")
try:
    from playwright.sync_api import sync_playwright
    STEALTH_AVAILABLE["playwright"] = True
except ImportError:
    STEALTH_AVAILABLE["playwright"] = False
    print("WARN: Playwright not installed. pip install playwright && playwright install")
try:
    from patchright.sync_api import sync_playwright as patchright_sync_playwright
    STEALTH_AVAILABLE["patchright"] = True
except ImportError:
    STEALTH_AVAILABLE["patchright"] = False
    print("WARN: Patchright not installed. npm i patchright && npx patchright install chromium")
try:
    import nodriver as uc_nd
    STEALTH_AVAILABLE["nodriver"] = True
except ImportError:
    STEALTH_AVAILABLE["nodriver"] = False
    print("WARN: Nodriver not installed. pip install nodriver")
try:
    from curl_cffi import requests as curl_requests
    STEALTH_AVAILABLE["curl_cffi"] = True
except ImportError:
    STEALTH_AVAILABLE["curl_cffi"] = False
    print("WARN: curl_cffi not installed. pip install curl_cffi")
try:
    import pyautogui
    STEALTH_AVAILABLE["pyautogui"] = True
    pyautogui.FAILSAFE = True  # Move mouse to corner to abort
except ImportError:
    STEALTH_AVAILABLE["pyautogui"] = False
    print("WARN: PyAutoGUI not installed. pip install pyautogui")
import requests
from bs4 import BeautifulSoup

DEFAULT_VIEWPORT = {"width": 1920, "height": 1080}
MAX_ITERATIONS = 25
PIXEL_THRESHOLD = 0.08
DEV_SERVER_PORT = 5173
SERVER_TIMEOUT = 30
SITEMAP_TIMEOUT = 15
LAZY_LOAD_WAIT = 5
LAZY_LOAD_EXTRA_SCROLLS = 30
FULL_PAGE_SCROLL_DELAY = 0.8
PARALLEL_WORKERS = 10


def log(msg, level="INFO"):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] [{level}] {msg}")


@dataclass
class DOMNode:
    tag: str
    children: List['DOMNode'] = field(default_factory=list)
    attributes: Dict[str, str] = field(default_factory=dict)
    text_content: str = ""
    computed_styles: Dict[str, str] = field(default_factory=dict)
    inline_styles: str = ""
    bounding_box: Dict[str, float] = field(default_factory=dict)
    is_svg: bool = False
    node_id: int = 0


class PyAutoGUIHelper:
    """V29: PyAutoGUI integration for human-like interactions and CAPTCHA handling."""

    def __init__(self):
        self.enabled = STEALTH_AVAILABLE.get("pyautogui", False)
        self.screen_w, self.screen_h = 1920, 1080
        if self.enabled:
            try:
                self.screen_w, self.screen_h = pyautogui.size()
            except:
                pass

    def human_click(self, x, y, duration=0.3):
        """Move mouse like a human and click."""
        if not self.enabled:
            return False
        try:
            pyautogui.moveTo(x, y, duration=duration, tween=pyautogui.easeInOutQuad)
            time.sleep(random.uniform(0.1, 0.3))
            pyautogui.click()
            return True
        except Exception as e:
            log(f"PyAutoGUI click failed: {e}", "WARN")
            return False

    def human_scroll(self, amount, duration=0.5):
        """Scroll with human-like speed variation."""
        if not self.enabled:
            return False
        try:
            steps = max(1, abs(amount) // 50)
            direction = 1 if amount > 0 else -1
            for i in range(steps):
                pyautogui.scroll(direction * 50)
                time.sleep(random.uniform(0.05, 0.15))
            return True
        except Exception as e:
            log(f"PyAutoGUI scroll failed: {e}", "WARN")
            return False

    def handle_captcha_click(self, region=None):
        """V29: Attempt to click on common CAPTCHA checkbox locations."""
        if not self.enabled:
            return False
        try:
            # Common CAPTCHA locations (center-ish of screen, or specified region)
            if region:
                x, y, w, h = region
                click_x = x + w // 2 + random.randint(-10, 10)
                click_y = y + h // 2 + random.randint(-10, 10)
            else:
                # Try common CAPTCHA positions
                candidates = [
                    (self.screen_w // 2, self.screen_h // 2 - 50),
                    (self.screen_w // 2 - 100, self.screen_h // 2),
                    (self.screen_w // 2 + 100, self.screen_h // 2),
                    (self.screen_w // 2, self.screen_h // 2 + 100),
                ]
                click_x, click_y = random.choice(candidates)

            log(f"PyAutoGUI: Attempting CAPTCHA click at ({click_x}, {click_y})")
            self.human_click(click_x, click_y, duration=0.5)
            time.sleep(3)
            return True
        except Exception as e:
            log(f"PyAutoGUI CAPTCHA handling failed: {e}", "WARN")
            return False

    def type_like_human(self, text, interval=0.05):
        """Type text with human-like speed variation."""
        if not self.enabled:
            return False
        try:
            for char in text:
                pyautogui.typewrite(char, interval=random.uniform(interval * 0.5, interval * 1.5))
            return True
        except Exception as e:
            log(f"PyAutoGUI type failed: {e}", "WARN")
            return False

    def press_key(self, key):
        """Press a single key."""
        if not self.enabled:
            return False
        try:
            pyautogui.press(key)
            return True
        except Exception as e:
            log(f"PyAutoGUI keypress failed: {e}", "WARN")
            return False

    def screenshot_region(self, region=None, save_path=None):
        """Take a screenshot of a region for debugging."""
        if not self.enabled:
            return None
        try:
            if region:
                screenshot = pyautogui.screenshot(region=region)
            else:
                screenshot = pyautogui.screenshot()
            if save_path:
                screenshot.save(save_path)
            return screenshot
        except Exception as e:
            log(f"PyAutoGUI screenshot failed: {e}", "WARN")
            return None

    def find_and_click(self, image_path, confidence=0.8):
        """Find an image on screen and click it."""
        if not self.enabled:
            return False
        try:
            location = pyautogui.locateOnScreen(image_path, confidence=confidence)
            if location:
                center = pyautogui.center(location)
                self.human_click(center.x, center.y)
                return True
            return False
        except Exception as e:
            log(f"PyAutoGUI find_and_click failed: {e}", "WARN")
            return False


class StealthBrowserManager:
    def __init__(self):
        self.engine = None
        self.sb = None
        self.playwright = None
        self.page = None
        self.nodriver_browser = None
        self.nodriver_page = None
        self.cookies = {}
        self.user_agent = ""
        self.pyautogui = PyAutoGUIHelper()

    def launch(self, engine_priority=None, headless=False, viewport=None):
        viewport = viewport or DEFAULT_VIEWPORT
        if engine_priority is None:
            engine_priority = ["patchright", "seleniumbase", "playwright", "nodriver", "selenium"]
        for engine in engine_priority:
            if engine == "patchright" and STEALTH_AVAILABLE.get("patchright"):
                try:
                    self._launch_patchright(headless, viewport)
                    self.engine = "patchright"
                    log(f"Stealth engine: Patchright (Undetected Playwright)")
                    return self
                except Exception as e:
                    log(f"Patchright failed: {e}", "WARN")
            elif engine == "seleniumbase" and STEALTH_AVAILABLE.get("seleniumbase"):
                try:
                    self._launch_seleniumbase(headless, viewport)
                    self.engine = "seleniumbase"
                    log(f"Stealth engine: SeleniumBase UC Mode")
                    return self
                except Exception as e:
                    log(f"SeleniumBase failed: {e}", "WARN")
            elif engine == "playwright" and STEALTH_AVAILABLE.get("playwright"):
                try:
                    self._launch_playwright(headless, viewport)
                    self.engine = "playwright"
                    log(f"Stealth engine: Playwright Stealth")
                    return self
                except Exception as e:
                    log(f"Playwright failed: {e}", "WARN")
            elif engine == "nodriver" and STEALTH_AVAILABLE.get("nodriver"):
                try:
                    log("Nodriver available but async - will use for asset downloads")
                    pass
                except Exception as e:
                    log(f"Nodriver failed: {e}", "WARN")
        log("Using standard Selenium as fallback", "WARN")
        self._launch_standard_selenium(headless, viewport)
        self.engine = "selenium"
        return self

    def _launch_seleniumbase(self, headless, viewport):
        log("Launching SeleniumBase UC Mode...")
        # V24 FIX: Properly enter context manager and get the driver object
        self._sb_context = SB(uc=True, test=True, headless=headless)
        self.sb = self._sb_context.__enter__()
        if not headless:
            self.sb.driver.set_window_size(viewport["width"], viewport["height"])
        try:
            self.user_agent = self.sb.get_user_agent()
        except:
            self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        log(f"UA: {self.user_agent[:60]}...")

    def _launch_playwright(self, headless, viewport):
        log("Launching Playwright Stealth...")
        self.playwright = sync_playwright().start()
        browser = self.playwright.chromium.launch(
            headless=headless,
            channel="chrome",
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-dev-shm-usage",
            ]
        )
        context = browser.new_context(
            viewport={"width": viewport["width"], "height": viewport["height"]},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            locale="en-US",
            timezone_id="America/New_York",
        )
        context.add_init_script("""
            delete Object.getPrototypeOf(navigator).webdriver;
            window.chrome = { runtime: {} };
            Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
        """)
        self.page = context.new_page()
        self.user_agent = self.page.evaluate("() => navigator.userAgent")
        log(f"UA: {self.user_agent[:60]}...")

        def _launch_patchright(self, headless, viewport):
        log("Launching Patchright (Undetected Playwright)...")
        self.playwright = patchright_sync_playwright().start()
        # Patchright best practice: use Chrome without fingerprint injection
        browser = self.playwright.chromium.launch(
            headless=headless,
            channel="chrome",
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-dev-shm-usage",
            ]
        )
        context = browser.new_context(
            viewport={"width": viewport["width"], "height": viewport["height"]},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            locale="en-US",
            timezone_id="America/New_York",
        )
        # Patchright handles stealth automatically - no need for manual init scripts
        # but we keep them for extra hardening
        context.add_init_script("""
            delete Object.getPrototypeOf(navigator).webdriver;
            window.chrome = { runtime: {} };
            Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
        """)
        self.page = context.new_page()
        self.user_agent = self.page.evaluate("() => navigator.userAgent")
        log(f"UA: {self.user_agent[:60]}...")
        log("Patchright stealth patches active: Runtime.enable leak fixed, Console.enable leak fixed, Command flags patched")

def _launch_standard_selenium(self, headless, viewport):
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.firefox.options import Options as FirefoxOptions
        from selenium.webdriver.edge.options import Options as EdgeOptions

        options = Options()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument(f"--window-size={viewport['width']},{viewport['height']}")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)

        try:
            self.sb = webdriver.Chrome(options=options)
            log("Using Chrome (standard Selenium)")
        except Exception as e1:
            log(f"Chrome failed: {e1}, trying Edge...", "WARN")
            try:
                edge_options = EdgeOptions()
                if headless:
                    edge_options.add_argument("--headless=new")
                edge_options.add_argument(f"--window-size={viewport['width']},{viewport['height']}")
                self.sb = webdriver.Edge(options=edge_options)
                log("Using Edge (standard Selenium)")
            except Exception as e2:
                log(f"Edge failed: {e2}, trying Firefox...", "WARN")
                try:
                    ff_options = FirefoxOptions()
                    if headless:
                        ff_options.add_argument("--headless")
                    self.sb = webdriver.Firefox(options=ff_options)
                    log("Using Firefox (standard Selenium)")
                except Exception as e3:
                    raise RuntimeError(f"No browser available. Tried Chrome, Edge, Firefox. Last error: {e3}")

        self.sb.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined});")

    def goto(self, url, wait_for_network_idle=True):
        if self.engine == "seleniumbase":
            try:
                self.sb.uc_open_with_reconnect(url, 4)
            except Exception as e:
                log(f"uc_open failed: {e}, trying standard open...", "WARN")
                try:
                    self.sb.open(url)
                except Exception as e2:
                    log(f"Standard open also failed: {e2}", "WARN")
                    self.sb.get(url)
            time.sleep(4)
            # V29: Try SeleniumBase CAPTCHA handler first, then PyAutoGUI fallback
            try:
                self.sb.uc_gui_handle_captcha()
            except:
                pass
            # V29: PyAutoGUI fallback for CAPTCHA clicks
            if self.pyautogui.enabled:
                html = self.sb.get_page_source()
                if "captcha" in html.lower() or "challenge" in html.lower() or "verify" in html.lower():
                    log("PyAutoGUI: CAPTCHA detected, attempting human-like click...")
                    self.pyautogui.handle_captcha_click()
                    time.sleep(5)
            return self.sb.get_page_source()
        elif self.engine in ("playwright", "patchright"):
            self.page.goto(url, wait_until="networkidle" if wait_for_network_idle else "domcontentloaded")
            time.sleep(3)
            return self.page.content()
        elif self.engine == "selenium":
            self.sb.get(url)
            time.sleep(3)
            return self.sb.page_source

    def refresh_and_wait(self):
        if self.engine == "seleniumbase":
            self.sb.refresh()
        elif self.engine in ("playwright", "patchright"):
            self.page.reload(wait_until="networkidle")
        elif self.engine == "selenium":
            self.sb.refresh()
        time.sleep(3)

    def deep_scroll_and_trigger_all(self):
        if self.engine == "seleniumbase":
            self._scroll_seleniumbase()
        elif self.engine in ("playwright", "patchright"):
            self._scroll_playwright()
        elif self.engine == "selenium":
            self._scroll_selenium()
        # V29: PyAutoGUI human-like scroll as extra trigger
        if self.pyautogui.enabled:
            log("PyAutoGUI: Performing human-like scroll trigger...")
            self.pyautogui.human_scroll(-500, duration=0.5)
            time.sleep(0.5)
            self.pyautogui.human_scroll(500, duration=0.5)
            time.sleep(1)

    def _scroll_seleniumbase(self):
        log("Deep scrolling (SeleniumBase) - per-page dynamic height + lazy load triggers...")
        try:
            # V24: Wait for page to settle
            time.sleep(3)

            # V24: Per-page dynamic height detection
            total_height = self.sb.execute_script("return document.body.scrollHeight")
            viewport_height = self.sb.execute_script("return window.innerHeight")

            # V28: If height equals viewport, page might not be fully loaded
            if total_height <= viewport_height:
                log(f"  Page height ({total_height}px) equals viewport, waiting for content...")
                time.sleep(5)
                # V28: Try scrolling to force layout recalculation
                self.sb.execute_script("window.scrollTo(0, 100);")
                time.sleep(1)
                self.sb.execute_script("window.scrollTo(0, 0);")
                time.sleep(1)
                total_height = self.sb.execute_script("return document.body.scrollHeight")
                viewport_height = self.sb.execute_script("return window.innerHeight")
                # V28: If still equal, wait longer
                if total_height <= viewport_height:
                    log(f"  Still equal after scroll trigger, waiting 3 more seconds...")
                    time.sleep(3)
                    total_height = self.sb.execute_script("return document.body.scrollHeight")
                    viewport_height = self.sb.execute_script("return window.innerHeight")

            log(f"  Page height: {total_height}px, Viewport: {viewport_height}px")
            viewport_height = self.sb.execute_script("return window.innerHeight")
            log(f"  Page height: {total_height}px, Viewport: {viewport_height}px")

            # V23: Calculate steps dynamically based on THIS page's actual height
            # Short pages (< 2000px): 8-12 steps
            # Medium pages (2000-6000px): 15-25 steps  
            # Tall pages (6000-15000px): 25-40 steps
            # Very tall pages (> 15000px): 40-60 steps
            if total_height < 2000:
                steps = max(8, total_height // max(viewport_height, 300) + 3)
            elif total_height < 6000:
                steps = max(15, total_height // max(viewport_height, 400) + 5)
            elif total_height < 15000:
                steps = max(25, total_height // max(viewport_height, 500) + 5)
            else:
                steps = max(40, total_height // max(viewport_height, 600) + 8)

            log(f"  Calculated {steps} scroll steps for this page (height: {total_height}px)")

            # First: scroll to all major sections to trigger section-based lazy loads
            sections = self.sb.execute_script("""
                return Array.from(document.querySelectorAll(
                    'section, .section, .elementor-section, .et_pb_section, .wpb_row, .row, .container, main, article, .lazy, [data-src], [loading="lazy"]'
                )).map(el => ({
                    top: el.getBoundingClientRect().top + window.scrollY,
                    height: el.offsetHeight
                }));
            """)
            for el in sections:
                target_y = max(0, el['top'] - 300)
                self.sb.execute_script(f"window.scrollTo(0, {target_y});")
                time.sleep(0.8)

            # Second: systematic full-page scroll with dynamic step count
            for i in range(steps):
                pos = int((total_height / steps) * i)
                self.sb.execute_script(f"window.scrollTo(0, {pos});")
                time.sleep(FULL_PAGE_SCROLL_DELAY)

            # Scroll to bottom to ensure everything is triggered
            self.sb.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1.5)
            self.sb.execute_script("window.scrollTo(0, 0);")
            time.sleep(2)

            # Trigger all lazy loading mechanisms
            self.sb.execute_script("""
                document.querySelectorAll('img[data-src], img[data-lazy-src], img[data-original]').forEach(img => {
                    const src = img.dataset.src || img.dataset.lazySrc || img.dataset.original;
                    if (src) { img.src = src; img.removeAttribute('data-src'); img.removeAttribute('data-lazy-src'); img.removeAttribute('data-original'); }
                });
                document.querySelectorAll('[data-bg]').forEach(el => {
                    if (el.dataset.bg) el.style.backgroundImage = 'url(' + el.dataset.bg + ')';
                });
                document.querySelectorAll('.lazy, .lazyload, .lazyloaded').forEach(el => {
                    el.classList.remove('lazy', 'lazyload');
                    el.classList.add('lazyloaded');
                    el.loading = 'eager';
                });
                document.querySelectorAll('*').forEach(el => {
                    const rect = el.getBoundingClientRect();
                    if (rect.top < window.innerHeight && rect.bottom > 0) {
                        el.dispatchEvent(new Event('scroll'));
                        el.dispatchEvent(new Event('load'));
                    }
                });
                if (window.AOS) window.AOS.refresh();
                if (window.ScrollTrigger) window.ScrollTrigger.refresh();
                if (window.waypoint) window.waypoint.refreshAll();
                window.dispatchEvent(new Event('scroll'));
                window.dispatchEvent(new Event('resize'));
                window.dispatchEvent(new Event('load'));
            """)
            time.sleep(LAZY_LOAD_WAIT)

            # V23: Check if page grew and recalculate steps for second pass
            new_height = self.sb.execute_script("return document.body.scrollHeight")
            if new_height > total_height:
                growth = new_height - total_height
                log(f"  Page grew from {total_height} to {new_height}px (+{growth}px), scrolling again with recalculated steps...")
                # Recalculate steps based on new height
                if new_height < 2000:
                    extra_steps = max(8, new_height // max(viewport_height, 300) + 3)
                elif new_height < 6000:
                    extra_steps = max(15, new_height // max(viewport_height, 400) + 5)
                elif new_height < 15000:
                    extra_steps = max(25, new_height // max(viewport_height, 500) + 5)
                else:
                    extra_steps = max(40, new_height // max(viewport_height, 600) + 8)
                log(f"  Second pass: {extra_steps} scroll steps for new height {new_height}px")
                for i in range(extra_steps):
                    pos = int((new_height / extra_steps) * i)
                    self.sb.execute_script(f"window.scrollTo(0, {pos});")
                    time.sleep(0.5)
                self.sb.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1.5)
                self.sb.execute_script("window.scrollTo(0, 0);")
                time.sleep(LAZY_LOAD_WAIT)
        except Exception as e:
            log(f"Scroll error: {e}", "WARN")

    def _scroll_playwright(self):
        log("Deep scrolling (Playwright) - per-page dynamic height + lazy load triggers...")
        try:
            # V24: Wait for page to be fully loaded before measuring
            self.page.wait_for_load_state("networkidle", timeout=10000)
            time.sleep(2)

            # V24: Per-page dynamic height detection
            total_height = self.page.evaluate("document.body.scrollHeight")
            viewport_height = self.page.evaluate("window.innerHeight")

            # V28: If height equals viewport, page might not be fully loaded
            if total_height <= viewport_height:
                log(f"  Page height ({total_height}px) equals viewport, waiting for content...")
                time.sleep(5)
                # V28: Try scrolling to force layout recalculation
                self.page.evaluate("window.scrollTo(0, 100);")
                time.sleep(1)
                self.page.evaluate("window.scrollTo(0, 0);")
                time.sleep(1)
                total_height = self.page.evaluate("document.body.scrollHeight")
                viewport_height = self.page.evaluate("window.innerHeight")
                if total_height <= viewport_height:
                    log(f"  Still equal after scroll trigger, waiting 3 more seconds...")
                    time.sleep(3)
                    total_height = self.page.evaluate("document.body.scrollHeight")
                    viewport_height = self.page.evaluate("window.innerHeight")

            log(f"  Page height: {total_height}px, Viewport: {viewport_height}px")
            viewport_height = self.page.evaluate("window.innerHeight")
            log(f"  Page height: {total_height}px, Viewport: {viewport_height}px")

            # V23: Calculate steps dynamically based on THIS page's actual height
            if total_height < 2000:
                steps = max(8, total_height // max(viewport_height, 300) + 3)
            elif total_height < 6000:
                steps = max(15, total_height // max(viewport_height, 400) + 5)
            elif total_height < 15000:
                steps = max(25, total_height // max(viewport_height, 500) + 5)
            else:
                steps = max(40, total_height // max(viewport_height, 600) + 8)

            log(f"  Calculated {steps} scroll steps for this page (height: {total_height}px)")

            # Systematic full-page scroll with dynamic step count
            for i in range(steps):
                self.page.evaluate(f"window.scrollTo(0, document.body.scrollHeight * {i/steps});")
                time.sleep(FULL_PAGE_SCROLL_DELAY)

            # Scroll to bottom then back to top
            self.page.evaluate("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1.5)
            self.page.evaluate("window.scrollTo(0, 0);")
            time.sleep(2)

            # Trigger all lazy loading mechanisms
            self.page.evaluate("""
                document.querySelectorAll('img[data-src], img[data-lazy-src], img[data-original]').forEach(img => {
                    const src = img.dataset.src || img.dataset.lazySrc || img.dataset.original;
                    if (src) { img.src = src; img.removeAttribute('data-src'); img.removeAttribute('data-lazy-src'); img.removeAttribute('data-original'); }
                });
                document.querySelectorAll('[data-bg]').forEach(el => {
                    if (el.dataset.bg) el.style.backgroundImage = 'url(' + el.dataset.bg + ')';
                });
                document.querySelectorAll('.lazy, .lazyload, .lazyloaded').forEach(el => {
                    el.classList.remove('lazy', 'lazyload');
                    el.classList.add('lazyloaded');
                    el.loading = 'eager';
                });
                document.querySelectorAll('*').forEach(el => {
                    const rect = el.getBoundingClientRect();
                    if (rect.top < window.innerHeight && rect.bottom > 0) {
                        el.dispatchEvent(new Event('scroll'));
                        el.dispatchEvent(new Event('load'));
                    }
                });
                if (window.AOS) window.AOS.refresh();
                if (window.ScrollTrigger) window.ScrollTrigger.refresh();
                window.dispatchEvent(new Event('scroll'));
                window.dispatchEvent(new Event('resize'));
                window.dispatchEvent(new Event('load'));
            """)
            time.sleep(LAZY_LOAD_WAIT)

            # V23: Check if page grew and recalculate steps for second pass
            new_height = self.page.evaluate("document.body.scrollHeight")
            if new_height > total_height:
                growth = new_height - total_height
                log(f"  Page grew from {total_height} to {new_height}px (+{growth}px), scrolling again with recalculated steps...")
                if new_height < 2000:
                    extra_steps = max(8, new_height // max(viewport_height, 300) + 3)
                elif new_height < 6000:
                    extra_steps = max(15, new_height // max(viewport_height, 400) + 5)
                elif new_height < 15000:
                    extra_steps = max(25, new_height // max(viewport_height, 500) + 5)
                else:
                    extra_steps = max(40, new_height // max(viewport_height, 600) + 8)
                log(f"  Second pass: {extra_steps} scroll steps for new height {new_height}px")
                for i in range(extra_steps):
                    self.page.evaluate(f"window.scrollTo(0, {new_height} * {i/extra_steps});")
                    time.sleep(0.5)
                self.page.evaluate("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1.5)
                self.page.evaluate("window.scrollTo(0, 0);")
                time.sleep(LAZY_LOAD_WAIT)
        except Exception as e:
            log(f"Scroll error: {e}", "WARN")

    def _scroll_selenium(self):
        log("Deep scrolling (Selenium) - per-page dynamic height...")
        try:
            # V24: Wait for page to settle
            time.sleep(3)

            # V24: Per-page dynamic height detection
            total_height = self.sb.execute_script("return document.body.scrollHeight")
            viewport_height = self.sb.execute_script("return window.innerHeight")

            # V28: If height equals viewport, page might not be fully loaded
            if total_height <= viewport_height:
                log(f"  Page height ({total_height}px) equals viewport, waiting for content...")
                time.sleep(5)
                # V28: Try scrolling to force layout recalculation
                self.sb.execute_script("window.scrollTo(0, 100);")
                time.sleep(1)
                self.sb.execute_script("window.scrollTo(0, 0);")
                time.sleep(1)
                total_height = self.sb.execute_script("return document.body.scrollHeight")
                viewport_height = self.sb.execute_script("return window.innerHeight")
                # V28: If still equal, wait longer
                if total_height <= viewport_height:
                    log(f"  Still equal after scroll trigger, waiting 3 more seconds...")
                    time.sleep(3)
                    total_height = self.sb.execute_script("return document.body.scrollHeight")
                    viewport_height = self.sb.execute_script("return window.innerHeight")

            log(f"  Page height: {total_height}px, Viewport: {viewport_height}px")
            viewport_height = self.sb.execute_script("return window.innerHeight")
            log(f"  Page height: {total_height}px, Viewport: {viewport_height}px")

            # V23: Calculate steps dynamically based on THIS page's actual height
            if total_height < 2000:
                steps = max(8, total_height // max(viewport_height, 300) + 3)
            elif total_height < 6000:
                steps = max(15, total_height // max(viewport_height, 400) + 5)
            elif total_height < 15000:
                steps = max(25, total_height // max(viewport_height, 500) + 5)
            else:
                steps = max(40, total_height // max(viewport_height, 600) + 8)

            log(f"  Calculated {steps} scroll steps for this page (height: {total_height}px)")

            for i in range(steps):
                pos = int((total_height / steps) * i)
                self.sb.execute_script(f"window.scrollTo(0, {pos});")
                time.sleep(FULL_PAGE_SCROLL_DELAY)

            self.sb.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1.5)
            self.sb.execute_script("window.scrollTo(0, 0);")
            time.sleep(2)

            # V23: Check if page grew and recalculate
            new_height = self.sb.execute_script("return document.body.scrollHeight")
            if new_height > total_height:
                growth = new_height - total_height
                log(f"  Page grew from {total_height} to {new_height}px (+{growth}px), scrolling again...")
                if new_height < 2000:
                    extra_steps = max(8, new_height // max(viewport_height, 300) + 3)
                elif new_height < 6000:
                    extra_steps = max(15, new_height // max(viewport_height, 400) + 5)
                elif new_height < 15000:
                    extra_steps = max(25, new_height // max(viewport_height, 500) + 5)
                else:
                    extra_steps = max(40, new_height // max(viewport_height, 600) + 8)
                for i in range(extra_steps):
                    pos = int((new_height / extra_steps) * i)
                    self.sb.execute_script(f"window.scrollTo(0, {pos});")
                    time.sleep(0.5)
                self.sb.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1.5)
                self.sb.execute_script("window.scrollTo(0, 0);")
                time.sleep(2)
        except Exception as e:
            log(f"Scroll error: {e}", "WARN")

    def wait_for_fonts(self):
        log("Waiting for fonts...")
        try:
            if self.engine == "seleniumbase":
                self.sb.execute_script("return document.fonts.ready.then(() => true);")
            elif self.engine in ("playwright", "patchright"):
                self.page.evaluate("() => document.fonts.ready")
            time.sleep(2)
        except:
            time.sleep(3)
        log("Fonts ready")

    def get_page_source(self):
        if self.engine == "seleniumbase":
            return self.sb.get_page_source()
        elif self.engine in ("playwright", "patchright"):
            return self.page.content()
        elif self.engine == "selenium":
            return self.sb.page_source

    def execute_script(self, script):
        if self.engine == "seleniumbase":
            return self.sb.execute_script(script)
        elif self.engine in ("playwright", "patchright"):
            return self.page.evaluate(script)
        elif self.engine == "selenium":
            return self.sb.execute_script(script)

    def screenshot(self, path):
        if self.engine == "seleniumbase":
            self.sb.save_screenshot(path)
        elif self.engine in ("playwright", "patchright"):
            self.page.screenshot(path=path, full_page=True)
        elif self.engine == "selenium":
            self.sb.save_screenshot(path)

    def get_cookies(self):
        if self.engine == "seleniumbase":
            return self.sb.get_cookies()
        elif self.engine in ("playwright", "patchright"):
            return self.page.context.cookies()
        elif self.engine == "selenium":
            return self.sb.get_cookies()

    def close(self):
        try:
            if self.engine == "seleniumbase" and hasattr(self, '_sb_context'):
                self._sb_context.__exit__(None, None, None)
            elif self.engine in ("playwright", "patchright") and self.playwright:
                self.playwright.stop()
            elif self.engine == "selenium" and self.sb:
                self.sb.quit()
        except Exception as e:
            log(f"Close error: {e}", "WARN")


class BulletproofAssetDownloader:
    def __init__(self, base_url: str, domain: str, cookies: list = None, user_agent: str = ""):
        self.base = base_url
        self.domain = domain
        self.cookies = cookies or []
        self.user_agent = user_agent or "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        if STEALTH_AVAILABLE.get("curl_cffi"):
            self.session = curl_requests.Session()
            self.session.impersonate = "chrome131"
        else:
            self.session = requests.Session()
        self.cookie_dict = {}
        for cookie in self.cookies:
            if isinstance(cookie, dict):
                name = cookie.get("name", cookie.get("Name", ""))
                value = cookie.get("value", cookie.get("Value", ""))
                if name and value:
                    self.cookie_dict[name] = value
        self.session.headers.update({
            "User-Agent": self.user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "Referer": self.base,
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "same-origin",
            "Sec-Fetch-User": "?1",
            "Cache-Control": "max-age=0",
        })
        if self.cookie_dict:
            self.session.cookies.update(self.cookie_dict)

    def download(self, url: str, output_path: Path, max_retries: int = 5) -> bool:
        if url.startswith("data:"):
            return False
        output_path.parent.mkdir(parents=True, exist_ok=True)
        if output_path.exists():
            return True
        for attempt in range(max_retries):
            try:
                if STEALTH_AVAILABLE.get("curl_cffi"):
                    r = self.session.get(url, timeout=60)
                else:
                    r = self.session.get(url, timeout=60, headers={
                        "User-Agent": self.user_agent,
                        "Accept": "*/*",
                        "Referer": self.base,
                    })
                if r.status_code == 200 and len(r.content) > 0:
                    output_path.write_bytes(r.content)
                    return True
                elif r.status_code in (403, 429, 503):
                    wait_time = (2 ** attempt) + random.uniform(1, 3)
                    log(f"  Blocked ({r.status_code}), waiting {wait_time:.1f}s...", "WARN")
                    time.sleep(wait_time)
                else:
                    log(f"  HTTP {r.status_code} for {url}", "WARN")
            except Exception as e:
                if attempt < max_retries - 1:
                    wait_time = (2 ** attempt) + random.uniform(1, 3)
                    log(f"  Error: {e}, retrying in {wait_time:.1f}s...", "WARN")
                    time.sleep(wait_time)
                else:
                    log(f"  Failed after {max_retries} attempts: {url}", "ERROR")
        return False


class SitemapDiscovery:
    def __init__(self, base_url: str, domain: str, downloader: BulletproofAssetDownloader):
        self.base_url = base_url
        self.domain = domain
        self.downloader = downloader

    def discover_all_pages(self, max_pages: int = 0) -> List[str]:
        all_urls = set()
        log("Checking robots.txt for sitemaps...")
        robots_sitemaps = self._get_sitemaps_from_robots()
        for sitemap_url in robots_sitemaps:
            urls = self._parse_sitemap(sitemap_url)
            all_urls.update(urls)
            log(f"  robots.txt sitemap: {len(urls)} URLs")

        common_sitemaps = [
            "/sitemap.xml", "/sitemap_index.xml", "/sitemap-index.xml",
            "/wp-sitemap.xml", "/sitemap1.xml", "/post-sitemap.xml",
            "/page-sitemap.xml", "/product-sitemap.xml", "/category-sitemap.xml",
            "/sitemap/sitemap.xml", "/sitemap/sitemap-index.xml",
            "/sitemaps.xml", "/sitemap.php", "/sitemap.html", "/sitemap/",
            "/blog-sitemap.xml", "/author-sitemap.xml", "/tag-sitemap.xml",
            "/sitemap-news.xml", "/sitemap-video.xml", "/sitemap-image.xml",
        ]
        for sitemap_path in common_sitemaps:
            if max_pages > 0 and len(all_urls) >= max_pages * 2:
                break
            sitemap_url = urljoin(self.base_url, sitemap_path)
            urls = self._parse_sitemap(sitemap_url)
            if urls:
                all_urls.update(urls)
                log(f"  {sitemap_path}: {len(urls)} URLs")

        log("Checking RSS/Atom feeds...")
        feed_urls = self._discover_feeds()
        for feed_url in feed_urls:
            urls = self._parse_feed(feed_url)
            all_urls.update(urls)
            if urls:
                log(f"  Feed {feed_url}: {len(urls)} URLs")

        log("Checking JSON sitemaps...")
        json_sitemaps = [
            "/sitemap.json", "/api/sitemap", "/sitemap/data.json",
            "/wp-json/wp/v2/pages", "/wp-json/wp/v2/posts",
            "/wp-json/wp/v2/pages?per_page=100",
            "/wp-json/wp/v2/posts?per_page=100",
        ]
        for json_path in json_sitemaps:
            if max_pages > 0 and len(all_urls) >= max_pages * 2:
                break
            json_url = urljoin(self.base_url, json_path)
            urls = self._parse_json_sitemap(json_url)
            all_urls.update(urls)
            if urls:
                log(f"  JSON sitemap {json_path}: {len(urls)} URLs")

        # V22: Also discover links from homepage
        log("Discovering links from homepage...")
        try:
            r = requests.get(self.base_url, timeout=SITEMAP_TIMEOUT, headers={"User-Agent": self.downloader.user_agent})
            if r.status_code == 200:
                soup = BeautifulSoup(r.text, 'html.parser')
                for a in soup.find_all('a', href=True):
                    href = a['href']
                    if href.startswith('http') and urlparse(href).netloc == self.domain:
                        all_urls.add(href.split('#')[0].rstrip('/'))
                    elif href.startswith('/'):
                        all_urls.add(urljoin(self.base_url, href).split('#')[0].rstrip('/'))
        except Exception as e:
            log(f"  Homepage link discovery error: {e}", "WARN")

        filtered = [u for u in all_urls if urlparse(u).netloc == self.domain]
        filtered = [u.split('#')[0].rstrip('/') for u in filtered]
        seen = set()
        unique = []
        for u in filtered:
            if u not in seen and u.startswith('http'):
                seen.add(u)
                unique.append(u)

        if max_pages > 0:
            unique = unique[:max_pages]

        log(f"Total unique pages discovered: {len(unique)}")
        return unique

    def _get_sitemaps_from_robots(self) -> List[str]:
        sitemaps = []
        try:
            robots_url = urljoin(self.base_url, "/robots.txt")
            r = requests.get(robots_url, timeout=SITEMAP_TIMEOUT, headers={"User-Agent": self.downloader.user_agent})
            if r.status_code == 200:
                for line in r.text.split('\n'):
                    line = line.strip().lower()
                    if line.startswith('sitemap:'):
                        url = line.split(':', 1)[1].strip()
                        sitemaps.append(url)
        except Exception as e:
            log(f"  robots.txt error: {e}", "WARN")
        return sitemaps

    def _parse_sitemap(self, sitemap_url: str) -> List[str]:
        urls = []
        try:
            r = requests.get(sitemap_url, timeout=SITEMAP_TIMEOUT, headers={"User-Agent": self.downloader.user_agent})
            if r.status_code != 200:
                return urls
            if '<sitemapindex' in r.text.lower() or '<sitemap>' in r.text.lower():
                nested_sitemaps = re.findall(r'<loc>([^<]+)</loc>', r.text)
                for nested_url in nested_sitemaps:
                    if 'sitemap' in nested_url.lower() and nested_url.endswith('.xml'):
                        nested_urls = self._parse_sitemap(nested_url)
                        urls.extend(nested_urls)
                    else:
                        urls.append(nested_url)
            else:
                urls = re.findall(r'<loc>([^<]+)</loc>', r.text)
        except Exception as e:
            log(f"  Sitemap parse error {sitemap_url}: {e}", "WARN")
        return urls

    def _discover_feeds(self) -> List[str]:
        feeds = []
        try:
            r = requests.get(self.base_url, timeout=SITEMAP_TIMEOUT, headers={"User-Agent": self.downloader.user_agent})
            if r.status_code == 200:
                feed_patterns = [
                    r'<link[^>]*type="application/rss\+xml"[^>]*href="([^"]+)"',
                    r'<link[^>]*type="application/atom\+xml"[^>]*href="([^"]+)"',
                    r'<link[^>]*href="([^"]+)"[^>]*type="application/rss\+xml"',
                    r'<link[^>]*href="([^"]+)"[^>]*type="application/atom\+xml"',
                ]
                for pattern in feed_patterns:
                    matches = re.findall(pattern, r.text, re.IGNORECASE)
                    for match in matches:
                        abs_url = urljoin(self.base_url, match)
                        feeds.append(abs_url)
                common_feeds = ["/feed", "/rss", "/feed.xml", "/index.xml", "/atom.xml", "/feeds", "/blog/feed"]
                for feed_path in common_feeds:
                    feeds.append(urljoin(self.base_url, feed_path))
        except:
            pass
        return list(set(feeds))

    def _parse_feed(self, feed_url: str) -> List[str]:
        urls = []
        try:
            r = requests.get(feed_url, timeout=SITEMAP_TIMEOUT, headers={"User-Agent": self.downloader.user_agent})
            if r.status_code == 200:
                links = re.findall(r'<link>([^<]+)</link>', r.text)
                links += re.findall(r'<link[^>]*href="([^"]+)"', r.text)
                for link in links:
                    if link.startswith('http') and urlparse(link).netloc == self.domain:
                        urls.append(link)
        except:
            pass
        return urls

    def _parse_json_sitemap(self, json_url: str) -> List[str]:
        urls = []
        try:
            r = requests.get(json_url, timeout=SITEMAP_TIMEOUT, headers={"User-Agent": self.downloader.user_agent})
            if r.status_code == 200:
                data = r.json()
                if isinstance(data, list):
                    for item in data:
                        if isinstance(item, str) and item.startswith('http'):
                            urls.append(item)
                        elif isinstance(item, dict):
                            for key in ['url', 'loc', 'href', 'link', 'permalink', 'slug']:
                                if key in item and isinstance(item[key], str) and item[key].startswith('http'):
                                    urls.append(item[key])
                                elif key in item and isinstance(item[key], str) and not item[key].startswith('http'):
                                    urls.append(urljoin(self.base_url, item[key]))
                elif isinstance(data, dict):
                    for key in ['urls', 'pages', 'links', 'sitemap']:
                        if key in data and isinstance(data[key], list):
                            for item in data[key]:
                                if isinstance(item, str) and item.startswith('http'):
                                    urls.append(item)
                                elif isinstance(item, dict):
                                    for subkey in ['url', 'loc', 'href', 'link']:
                                        if subkey in item and isinstance(item[subkey], str):
                                            urls.append(item[subkey])
        except:
            pass
        return urls


class UniversalWebsiteExtractor:
    # V36 PATCH: Animation reset CSS for carousel/animation content
    ANIMATION_RESET_CSS = """/* === ANIMATION RESET (auto-generated by wp_extractor) === */
.animate, .fadeIn, .fade-in, .fade-up, .fade-down, .slide-in, [data-animate], [data-animation], [data-scroll], .wow, .animated, .aos-animate, .reveal, .scroll-reveal, .gs_reveal, .elementor-invisible, [class*="elementor-animation-"] {
  opacity: 1 !important;
  transform: none !important;
  visibility: visible !important;
  animation: none !important;
  transition: none !important;
}

[class*="elementor-animation-"] {
  animation: none !important;
  opacity: 1 !important;
  transform: none !important;
}

[data-aos] {
  opacity: 1 !important;
  transform: none !important;
}

[data-scroll], .scroll-triggered {
  opacity: 1 !important;
  transform: none !important;
}

.wow {
  visibility: visible !important;
  animation: none !important;
}

img[data-lazy], img[data-src], img.lazyload, img.lazy {
  opacity: 1 !important;
  visibility: visible !important;
}

/* Ensure all carousel items are visible */
[class*="carousel"] > * {
  display: block !important;
  opacity: 1 !important;
  visibility: visible !important;
}
"""

    def __init__(self, url, output, mode="react", viewport=None, iterations=25, max_pages=50, engine=None, parallel=10):
        self.url = url
        self.parsed = urlparse(url)
        self.base = f"{self.parsed.scheme}://{self.parsed.netloc}"
        self.domain = self.parsed.netloc
        self.output = Path(output)
        self.mode = mode
        self.viewport = viewport or DEFAULT_VIEWPORT
        self.max_iterations = iterations
        self.max_pages = max_pages
        self.parallel = parallel
        self.engine_priority = engine
        self.browser = None
        self.downloader = None
        self.pages = {}
        self.discovered_urls = []
        self.assets = {}
        self.fonts = []
        self.vars = {}
        self.iteration = 0
        self.best_mismatch = 100.0
        self.best_ssim = 0.0
        self._url_to_component_map = {}  # V22: Cache for component names
        self._route_map = {}  # V22: URL -> route mapping
        self._lock = threading.Lock()
        self._css_cache = {}
        self._parsed_css_sources = set()
        self.requests_mode = False

    def clone(self):
        log("=" * 70)
        log("UNIVERSAL WEBSITE EXTRACTOR V36")
        log("=" * 70)
        log(f"Target: {self.url}")
        log(f"Mode: {self.mode}")
        log(f"Max pages: {'Unlimited' if self.max_pages == 0 else self.max_pages}")
        log(f"Parallel workers: {self.parallel}")
        log(f"Stealth engines: {', '.join(k for k,v in STEALTH_AVAILABLE.items() if v)}")
        self.output.mkdir(parents=True, exist_ok=True)
        self._ensure_base_files()

        browser_ready = not (self.engine_priority == ["requests"])
        self.browser = None
        self.downloader = None

        if browser_ready:
            try:
                self.browser = StealthBrowserManager()
                self.browser.launch(engine_priority=self.engine_priority, headless=False, viewport=self.viewport)
                cookies = self.browser.get_cookies()
                self.downloader = BulletproofAssetDownloader(self.base, self.domain, cookies, self.browser.user_agent)
            except Exception as e:
                log(f"Browser launch failed, switching to requests recovery mode: {e}", "WARN")
                browser_ready = False
                self.browser = None

        if self.downloader is None:
            self.downloader = BulletproofAssetDownloader(self.base, self.domain, [], "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

        try:
            if browser_ready:
                self._discover_all_pages()
                self._extract_all_pages_parallel()
            else:
                self.requests_mode = True
                self._clone_via_requests_recovery()

            self._download_all_assets()
            if self.mode == "static":
                self._static_mode()
            else:
                self._react_mode()
                if browser_ready:
                    self._audit_and_correct()
                else:
                    self._report()
        except Exception as e:
            log(f"CRITICAL ERROR: {e}", "ERROR")
            log("Attempting emergency fallback...", "WARN")
            try:
                self._emergency_static_fallback()
            except Exception as e2:
                log(f"Emergency fallback also failed: {e2}", "ERROR")
        finally:
            if self.browser:
                self.browser.close()
        log("=" * 70)
        log(f"DONE: {self.output.absolute()}")
        if self.mode == "react":
            log(f"Best: {self.best_mismatch:.3f}% mismatch, SSIM: {self.best_ssim:.6f}")
        log(f"Pages cloned: {len(self.pages)}")
        log("=" * 70)
        log("\nNext steps:")
        log(f"  cd {self.output}")
        log("  npm install")
        log("  npm run dev")

    def _make_request_session(self):
        session = requests.Session()
        session.headers.update({
            "User-Agent": self.downloader.user_agent if self.downloader else "Mozilla/5.0",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Referer": self.base + "/",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
        })
        return session

    def _request_variants(self, url: str) -> List[str]:
        variants = [url]
        parsed = urlparse(url)
        path = parsed.path or "/"
        last = path.rstrip('/').split('/')[-1]
        file_like = '.' in last
        if path != "/" and not file_like:
            if path.endswith('/'):
                variants.append(url.rstrip('/'))
            else:
                variants.append(url + '/')
        deduped = []
        seen = set()
        for variant in variants:
            if variant not in seen:
                seen.add(variant)
                deduped.append(variant)
        return deduped

    def _requests_get(self, session, url: str, expect_html: bool = False, max_retries: int = 4):
        last = None
        for variant in self._request_variants(url):
            for attempt in range(max_retries):
                try:
                    r = session.get(variant, timeout=30, allow_redirects=True)
                    last = r
                    if r.status_code == 200:
                        if expect_html and 'text/html' not in r.headers.get('content-type', ''):
                            return r
                        return r
                    if r.status_code in (403, 429, 503):
                        wait = 2.5 + attempt * 3 + random.uniform(0.4, 1.2)
                        log(f"  Requests fallback retry {attempt+1}/{max_retries} for {variant} ({r.status_code}) in {wait:.1f}s", "WARN")
                        time.sleep(wait)
                        continue
                    break
                except Exception as e:
                    wait = 1.5 + attempt * 2 + random.uniform(0.3, 0.9)
                    log(f"  Requests fallback error for {variant}: {e} (retrying in {wait:.1f}s)", "WARN")
                    time.sleep(wait)
        return last

    def _normalize_internal_url(self, url: str) -> str:
        parsed = urlparse(url)
        if parsed.netloc and parsed.netloc != self.domain:
            return ""
        path = parsed.path or "/"
        last = path.rstrip('/').split('/')[-1]
        file_like = '.' in last
        if path != "/" and not file_like:
            path = path.rstrip('/')
        norm = f"{self.base}{path}"
        return norm.rstrip('/') if path != "/" else self.base

    def _discover_pages_from_html_hubs(self, session) -> List[str]:
        hubs = [
            self.base + '/site-map/',
            self.base + '/',
            self.base + '/blogs/',
            self.base + '/press-and-media/',
        ]
        found = []
        seen = set()
        for hub in hubs:
            r = self._requests_get(session, hub, expect_html=True)
            if not r or r.status_code != 200:
                continue
            soup = BeautifulSoup(r.text, 'html.parser')
            for a in soup.find_all('a', href=True):
                href = urljoin(r.url, a['href']).split('#')[0]
                norm = self._normalize_internal_url(href)
                if not norm:
                    continue
                parsed = urlparse(norm)
                if any(parsed.path.startswith(p) for p in ('/thank-you',)):
                    continue
                if norm not in seen:
                    seen.add(norm)
                    found.append(norm)
            time.sleep(0.6)
        if self.base not in seen:
            found.insert(0, self.base)
        return found

    def _clone_via_requests_recovery(self):
        log("[REQUESTS] Running fallback recovery mode...")
        session = self._make_request_session()

        try:
            self._discover_all_pages()
        except Exception as e:
            log(f"Standard discovery failed in requests mode: {e}", "WARN")
            self.discovered_urls = []

        hub_urls = self._discover_pages_from_html_hubs(session)
        merged = []
        seen = set()
        for url in [self.base] + self.discovered_urls + hub_urls:
            norm = self._normalize_internal_url(url)
            if not norm:
                continue
            if norm not in seen:
                seen.add(norm)
                merged.append(norm)

        if self.max_pages > 0:
            merged = merged[:self.max_pages]

        self.discovered_urls = merged
        for url in self.discovered_urls:
            self._route_map[url] = self._url_to_route(url)

        total = len(self.discovered_urls)
        log(f"[REQUESTS] Pages to process: {total}")
        for idx, page_url in enumerate(self.discovered_urls, start=1):
            r = self._requests_get(session, page_url, expect_html=True)
            ctype = r.headers.get('content-type', '') if r else ''
            if not r or r.status_code != 200 or 'text/html' not in ctype:
                log(f"  [Requests {idx}/{total}] SKIP {page_url} -> status={getattr(r, 'status_code', None)} type={ctype}", "WARN")
                continue
            html = r.text
            dom = self._extract_dom_from_source(html)
            css = self._extract_css_from_page(html)
            assets = self._extract_assets_from_page(html)
            assets.extend(self._extract_assets_from_css_sheets(css))
            self.pages[page_url] = {
                "dom": dom, "css": css, "assets": assets,
                "title": "", "path": self._url_to_route(page_url),
                "is_main": page_url == self.base, "html": html
            }
            log(f"  [Requests {idx}/{total}] Extracted: {self._count(dom)} nodes, {len(css)} CSS sheets, {len(assets)} assets")
            time.sleep(0.45 + random.uniform(0.05, 0.25))


    def _extract_head_meta(self) -> dict:
        """V28: Extract real meta tags from homepage for index.html"""
        meta = {"title": "Website Clone", "lang": "en", "description": "", "favicon": "", "extra_meta": ""}
        try:
            if self.url in self.pages and "html" in self.pages[self.url]:
                html = self.pages[self.url]["html"]
            else:
                # Fetch homepage quickly
                r = requests.get(self.url, headers={"User-Agent": self.downloader.user_agent if self.downloader else "Mozilla/5.0"}, timeout=15)
                html = r.text

            soup = BeautifulSoup(html, 'html.parser')

            # Title
            title_tag = soup.find('title')
            if title_tag and title_tag.string:
                meta["title"] = title_tag.string.strip()[:100]

            # Description
            desc = soup.find('meta', attrs={'name': 'description'})
            if desc and desc.get('content'):
                meta["description"] = '<meta name="description" content="' + desc["content"][:200] + '" />'

            # Favicon
            favicon = soup.find('link', rel=lambda x: x and 'icon' in x.lower())
            if favicon and favicon.get('href'):
                fav_url = urljoin(self.base, favicon['href'])
                meta["favicon"] = '<link rel="icon" href="' + fav_url + '" />'

            # OG tags and other important meta
            extras = []
            for tag in soup.find_all('meta'):
                prop = tag.get('property', '')
                name = tag.get('name', '')
                if prop.startswith('og:') or name in ('twitter:card', 'twitter:title', 'theme-color', 'robots'):
                    attrs = ' '.join(k + '="' + v + '"' for k, v in tag.attrs.items())
                    extras.append('<meta ' + attrs + ' />')
            if extras:
                meta["extra_meta"] = "\n  ".join(extras[:10])

            # Language
            html_tag = soup.find('html')
            if html_tag and html_tag.get('lang'):
                meta["lang"] = html_tag['lang']

        except Exception as e:
            log(f"Head meta extraction failed: {e}", "WARN")
        return meta

    def _ensure_base_files(self):
        log("Pre-generating base project files...")
        (self.output / "src").mkdir(parents=True, exist_ok=True)
        (self.output / "src" / "pages").mkdir(parents=True, exist_ok=True)
        (self.output / "public" / "assets").mkdir(parents=True, exist_ok=True)
        (self.output / "public" / "fonts").mkdir(parents=True, exist_ok=True)
        (self.output / "public" / "videos").mkdir(parents=True, exist_ok=True)


        # V27: SPA fallback configs for React Router (auto-created)
        vercel_json = '{"rewrites": [{"source": "/(.*)", "destination": "/index.html"}]}'
        (self.output / "vercel.json").write_text(vercel_json, encoding="utf-8")
        (self.output / "public" / "_redirects").write_text("/* /index.html 200", encoding="utf-8")
        netlify_lines = ["[[redirects]]", '  from = "/*"', '  to = "/index.html"', '  status = 200', ""]
        (self.output / "netlify.toml").write_text("\n".join(netlify_lines), encoding="utf-8")
        htaccess = r"RewriteEngine On\nRewriteBase /\nRewriteRule ^index\.html$ - [L]\nRewriteCond %{REQUEST_FILENAME} !-f\nRewriteCond %{REQUEST_FILENAME} !-d\nRewriteRule . /index.html [L]"
        (self.output / "public" / ".htaccess").write_text(htaccess, encoding="utf-8")

        
        pkg = """{
  "name": "website-clone",
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.20.0"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.2.0",
    "vite": "^5.0.0"
  }
        }"""
        (self.output / "package.json").write_text(pkg, encoding="utf-8")
        vite = """import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: { port: 5173, host: true },
  build: { outDir: 'dist', assetsDir: 'assets', minify: false, cssCodeSplit: true, chunkSizeWarningLimit: 10000 },
  appType: 'spa'
})"""
        (self.output / "vite.config.js").write_text(vite, encoding="utf-8")
        # V28: Extract real head meta from homepage for index.html
        head_meta = self._extract_head_meta()
        html = f"""<!DOCTYPE html>
<html lang="{head_meta.get('lang', 'en')}" dir="auto">
<head>
  <meta charset="UTF-8">
  <meta http-equiv="Content-Type" content="text/html; charset=UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{head_meta.get('title', 'Website Clone')}</title>
  {head_meta.get('description', '')}
  {head_meta.get('favicon', '')}
  {head_meta.get('extra_meta', '')}
</head>
<body>
  <div id="root"></div>
  <script type="module" src="/src/main.jsx"></script>
</body>
</html>"""
        (self.output / "index.html").write_text(html, encoding="utf-8")
        main = """import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import App from './App.jsx'

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </React.StrictMode>,
)"""
        (self.output / "src" / "main.jsx").write_text(main, encoding="utf-8")
        (self.output / "src" / "global.css").write_text("/* Global styles */", encoding="utf-8")
        (self.output / "src" / "fonts.css").write_text("/* Fonts */", encoding="utf-8")
        (self.output / "src" / "variables.css").write_text(":root {}", encoding="utf-8")
        self._write_runtime_files()
        log("Base files ready")

    def _write_runtime_files(self):
        runtime_css = """/* Runtime fixes for cloned theme behavior */
.animate,
.fadeIn,
.animated,
.zoomIn,
.slideInUp,
.slideInDown,
.slideInLeft,
.slideInRight,
.fadeInUp,
.fadeInDown,
.fadeInLeft,
.fadeInRight {
  opacity: 1 !important;
  transform: none !important;
  animation: none !important;
}
.fromLeft,
.fromRight,
.fromTop,
.fromBottom {
  transform: none !important;
}
#mobile-menu .dropdown-menu {
  display: none;
}
#mobile-menu .dropdown-menu.show {
  display: block;
}
.twentytwenty-container,
.before-after-container {
  position: relative !important;
  overflow: hidden !important;
}
.twentytwenty-before,
.before-after-before {
  position: absolute !important;
  top: 0 !important;
  left: 0 !important;
  width: 50% !important;
  overflow: hidden !important;
}
.modal {
  display: none;
  background: rgba(0,0,0,.55);
}
.modal.show {
  display: block;
  opacity: 1;
}
body.menu-open,
body.mobile-menu-open,
body.popup-open {
  overflow: hidden;
}
"""
        (self.output / "src" / "runtime-fixes.css").write_text(runtime_css, encoding="utf-8")

        site_runtime = """import { useEffect } from 'react'
import { useLocation } from 'react-router-dom'

function clearDesktopMenu() {
  document.body.classList.remove('menu-open')
  document.querySelector('#main-menu-sub')?.classList.remove('open')
  document.querySelectorAll('#desktop-menu .current-link').forEach(el => el.classList.remove('current-link'))
  document.querySelectorAll('#main-menu-sub .sub-menu.current').forEach(el => el.classList.remove('current'))
  document.querySelectorAll('#menu-outer .bg-img.show').forEach(el => el.classList.remove('show'))
}

function clearMobileMenu() {
  document.body.classList.remove('mobile-menu-open')
  document.querySelector('#mobile-menu')?.classList.remove('active')
  document.querySelectorAll('.hamburger.is-active').forEach(el => el.classList.remove('is-active'))
}

function clearConsultation() {
  document.body.classList.remove('popup-open')
  document.querySelector('#consultation')?.classList.remove('open')
}

function clearModals() {
  document.body.classList.remove('modal-open')
  document.querySelectorAll('.modal.show').forEach(el => {
    el.classList.remove('show')
    el.setAttribute('aria-hidden', 'true')
  })
}

function visibleCountFor(carousel) {
  const width = window.innerWidth
  const cls = carousel.className
  if (cls.includes('accreditation-carousel')) return width >= 992 ? 5 : 2
  if (cls.includes('media-carousel')) return width >= 992 ? 5 : 2
  if (cls.includes('treatment-carousel')) return width >= 992 ? 3 : 1
  return 1
}

function initCarousels() {
  const carousels = Array.from(document.querySelectorAll('.carousel'))
  const cleanups = []

  carousels.forEach((carousel) => {
    const items = Array.from(carousel.children).filter(el => el.nodeType === 1)
    if (!items.length) return

    const cls = Array.from(carousel.classList).find(c => c.endsWith('-carousel') && c !== 'carousel') || ''
    const prefix = cls.replace(/-carousel$/, '')
    const prevButtons = prefix ? Array.from(document.querySelectorAll('.' + prefix + '-prev')) : []
    const nextButtons = prefix ? Array.from(document.querySelectorAll('.' + prefix + '-next')) : []
    let index = 0

    const render = () => {
      const visible = Math.max(1, visibleCountFor(carousel))
      if (index > Math.max(0, items.length - visible)) index = Math.max(0, items.length - visible)
      carousel.style.display = 'flex'
      carousel.style.flexWrap = 'nowrap'
      carousel.style.gap = '1rem'
      items.forEach((item, i) => {
        const show = i >= index && i < index + visible
        item.style.display = show ? 'block' : 'none'
        item.style.flex = show ? `0 0 ${100 / visible}%` : '0 0 auto'
        item.style.maxWidth = show ? `${100 / visible}%` : 'none'
      })
    }

    const onPrev = (e) => {
      e.preventDefault()
      const visible = Math.max(1, visibleCountFor(carousel))
      index = Math.max(0, index - visible)
      render()
    }
    const onNext = (e) => {
      e.preventDefault()
      const visible = Math.max(1, visibleCountFor(carousel))
      index = Math.min(Math.max(0, items.length - visible), index + visible)
      render()
    }

    prevButtons.forEach(btn => btn.addEventListener('click', onPrev))
    nextButtons.forEach(btn => btn.addEventListener('click', onNext))
    window.addEventListener('resize', render)
    render()

    cleanups.push(() => {
      prevButtons.forEach(btn => btn.removeEventListener('click', onPrev))
      nextButtons.forEach(btn => btn.removeEventListener('click', onNext))
      window.removeEventListener('resize', render)
    })
  })

  return () => cleanups.forEach(fn => fn())
}

export default function SiteRuntime() {
  const location = useLocation()

  useEffect(() => {
    document.body.classList.add('active')
    window.scrollTo({ top: 0, behavior: 'auto' })
    document.querySelectorAll('.animate').forEach(el => el.classList.add('ani-trigger'))
    clearDesktopMenu()
    clearMobileMenu()
    clearConsultation()
    clearModals()

    const destroyCarousels = initCarousels()

    const onScroll = () => {
      if (window.scrollY > 10) document.body.classList.add('is-scrolled')
      else document.body.classList.remove('is-scrolled')
    }
    onScroll()

    const onClick = (e) => {
      const target = e.target.closest('a, button')
      if (!target) return

      if (target.closest('.smooth-scroll')) {
        e.preventDefault()
        const sel = target.closest('.smooth-scroll')?.getAttribute('data-target')
        if (sel) document.querySelector(sel)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
        return
      }

      if (target.closest('.consultation-trigger')) {
        e.preventDefault()
        const box = document.querySelector('#consultation')
        if (!box) return
        const open = !box.classList.contains('open')
        box.classList.toggle('open', open)
        document.body.classList.toggle('popup-open', open)
        return
      }

      const hamburger = target.closest('.hamburger')
      if (hamburger) {
        e.preventDefault()
        const mobile = document.querySelector('#mobile-menu')
        const open = !document.body.classList.contains('mobile-menu-open')
        document.body.classList.toggle('mobile-menu-open', open)
        mobile?.classList.toggle('active', open)
        hamburger.classList.toggle('is-active', open)
        return
      }

      const ddToggle = target.closest('#mobile-menu .dropdown-toggle')
      if (ddToggle) {
        e.preventDefault()
        ddToggle.classList.toggle('show')
        ddToggle.setAttribute('aria-expanded', ddToggle.classList.contains('show') ? 'true' : 'false')
        const menu = ddToggle.parentElement?.querySelector('.dropdown-menu')
        menu?.classList.toggle('show')
        return
      }

      const desktopLink = target.closest('#desktop-menu .hasSub > a')
      if (desktopLink) {
        e.preventDefault()
        const href = desktopLink.getAttribute('href') || ''
        const id = href.startsWith('#') ? href.slice(1) : ''
        if (!id) return
        clearDesktopMenu()
        document.body.classList.add('menu-open')
        document.querySelector('#main-menu-sub')?.classList.add('open')
        desktopLink.classList.add('current-link')
        document.getElementById(id)?.classList.add('current')
        document.getElementById(id + '-img')?.classList.add('show')
        return
      }

      if (target.closest('.close-sub')) {
        e.preventDefault()
        clearDesktopMenu()
        return
      }

      const modalOpen = target.closest('[data-bs-target]')
      if (modalOpen) {
        const modalId = modalOpen.getAttribute('data-bs-target')
        if (modalId?.startsWith('#')) {
          e.preventDefault()
          const modal = document.querySelector(modalId)
          modal?.classList.add('show')
          modal?.setAttribute('aria-hidden', 'false')
          document.body.classList.add('modal-open')
          return
        }
      }

      if (target.closest('[data-bs-dismiss="modal"], .close-video')) {
        e.preventDefault()
        clearModals()
      }
    }

    const onMouseOver = (e) => {
      const desktopLink = e.target.closest('#desktop-menu .hasSub > a')
      if (!desktopLink) return
      const href = desktopLink.getAttribute('href') || ''
      const id = href.startsWith('#') ? href.slice(1) : ''
      if (!id) return
      clearDesktopMenu()
      document.body.classList.add('menu-open')
      document.querySelector('#main-menu-sub')?.classList.add('open')
      desktopLink.classList.add('current-link')
      document.getElementById(id)?.classList.add('current')
      document.getElementById(id + '-img')?.classList.add('show')
    }

    const onKeyDown = (e) => {
      if (e.key === 'Escape') {
        clearDesktopMenu()
        clearMobileMenu()
        clearConsultation()
        clearModals()
      }
    }

    document.addEventListener('click', onClick)
    document.addEventListener('mouseover', onMouseOver)
    document.addEventListener('keydown', onKeyDown)
    window.addEventListener('scroll', onScroll, { passive: true })

    return () => {
      destroyCarousels()
      document.removeEventListener('click', onClick)
      document.removeEventListener('mouseover', onMouseOver)
      document.removeEventListener('keydown', onKeyDown)
      window.removeEventListener('scroll', onScroll)
    }
  }, [location.pathname])

  return null
}
"""
        (self.output / "src" / "SiteRuntime.jsx").write_text(site_runtime, encoding="utf-8")


    def _discover_all_pages(self):
        log("\n[DISCOVER] Finding all pages via sitemaps...")
        discovery = SitemapDiscovery(self.base, self.domain, self.downloader)
        self.discovered_urls = discovery.discover_all_pages(self.max_pages)
        if self.url not in self.discovered_urls:
            self.discovered_urls.insert(0, self.url)
        # Build route map for internal links
        for url in self.discovered_urls:
            self._route_map[url] = self._url_to_route(url)
        log(f"Total pages to process: {len(self.discovered_urls)}")

    def _extract_all_pages_parallel(self):
        total = len(self.discovered_urls)
        log(f"[EXTRACT] Processing {total} pages with {self.parallel} parallel workers...")

        # V28: Check for previous progress
        progress = self._load_progress()
        if progress and progress.get("url") == self.url:
            already_done = set(progress.get("pages", {}).keys())
            skip_count = len(already_done.intersection(set(self.discovered_urls)))
            if skip_count > 0:
                log(f"  Resuming: {skip_count} pages already extracted (will re-verify)")

        # Extract homepage first (single-threaded for cookies/session)
        log(f"[EXTRACT] Page 1/{total}: Homepage - {self.url}")
        self._extract_page_single(self.url, is_main=True, current=1, total=total)

        # Extract remaining pages in parallel batches
        remaining = [u for u in self.discovered_urls[1:] if u != self.url and u not in self.pages]
        if not remaining:
            return

        # V24: Dynamic batch sizing - start with smaller batches to avoid blocks
        effective_parallel = self.parallel
        failed_count = 0
        success_count = 0

        batch_size = min(effective_parallel, 5)  # V24: Start with max 5 parallel
        for batch_start in range(0, len(remaining), batch_size):
            batch = remaining[batch_start:batch_start + batch_size]
            end_page = min(batch_start + len(batch) + 1, total)
            log(f"[EXTRACT] Batch {batch_start//batch_size + 1}: Pages {batch_start+2}-{end_page} of {total} (workers: {batch_size})")

            with ThreadPoolExecutor(max_workers=batch_size) as executor:
                futures = {}
                for idx, page_url in enumerate(batch, start=batch_start+2):
                    if self.max_pages > 0 and len(self.pages) >= self.max_pages:
                        break
                    future = executor.submit(self._extract_page_worker, page_url, False, idx, total)
                    futures[future] = page_url

                for future in as_completed(futures):
                    page_url = futures[future]
                    try:
                        result = future.result(timeout=240)  # V24: 4 minute timeout per page
                        if result:
                            with self._lock:
                                self.pages.update(result)
                            success_count += 1
                            failed_count = max(0, failed_count - 1)  # Reduce penalty on success
                        else:
                            failed_count += 1
                    except Exception as e:
                        log(f"  Failed to extract {page_url}: {e}", "WARN")
                        failed_count += 1

            # V28: Save progress after each batch
            self._save_progress()

            # V24: Adaptive batch sizing - reduce parallel if too many failures
            if failed_count >= batch_size * 2:
                new_size = max(1, batch_size // 2)
                if new_size < batch_size:
                    log(f"  [ADAPTIVE] Too many failures, reducing parallel workers: {batch_size} -> {new_size}", "WARN")
                    batch_size = new_size
                    failed_count = 0
            elif success_count >= batch_size * 3 and batch_size < effective_parallel:
                # Gradually increase if things are going well
                new_size = min(effective_parallel, batch_size + 1)
                if new_size > batch_size:
                    log(f"  [ADAPTIVE] Success rate good, increasing parallel workers: {batch_size} -> {new_size}")
                    batch_size = new_size

        # V24: Fallback - extract any missing pages single-threaded
        missing = [u for u in remaining if u not in self.pages]
        if missing:
            log(f"[EXTRACT] Fallback: {len(missing)} pages failed in parallel, extracting single-threaded...")
            for idx, page_url in enumerate(missing, start=total - len(missing) + 1):
                log(f"  [Fallback {idx}/{total}] {page_url}")
                result = self._extract_page_worker(page_url, False, idx, total)
                if result:
                    self.pages.update(result)
                time.sleep(3)  # Be gentle with single-threaded fallback

    def _extract_page_worker(self, page_url: str, is_main: bool, current: int, total: int) -> dict:
        """V28: Worker with anti-hang protection, retry logic, content validation, and crash safety."""
        try:
            return self._extract_page_worker_inner(page_url, is_main, current, total)
        except Exception as e:
            log(f"  [Page {current}/{total}] CRITICAL WORKER CRASH: {e}", "ERROR")
            return {}

    def _extract_page_worker_inner(self, page_url: str, is_main: bool, current: int, total: int) -> dict:
        """V24: Worker with anti-hang protection, retry logic, and content validation."""
        max_retries = 3
        for attempt in range(max_retries):
            try:
                browser = StealthBrowserManager()
                browser.launch(engine_priority=self.engine_priority, headless=True, viewport=self.viewport)
                try:
                    # V24: Longer initial wait for slow/protected pages
                    browser.goto(page_url)
                    time.sleep(5)  # Increased from 3 to 5

                    # V36 PATCH: Force all hidden elements visible
                    browser.execute_script('''
                        document.querySelectorAll('*').forEach(el => {
                            const style = window.getComputedStyle(el);
                            if (style.display === 'none') el.style.setProperty('display', 'block', 'important');
                            if (style.visibility === 'hidden') el.style.setProperty('visibility', 'visible', 'important');
                            if (parseFloat(style.opacity) === 0) el.style.setProperty('opacity', '1', 'important');
                        });
                        const style = document.createElement('style');
                        style.id = 'extractor-force-visible';
                        style.textContent = `
                            *, *::before, *::after { animation: none !important; transition: none !important; opacity: 1 !important; visibility: visible !important; }
                            .animate, .fadeIn, .fade-in, .fade-up, .fade-down, .slide-in, [data-animate], [data-animation], [data-scroll], .wow, .animated, .aos-animate, .reveal, .scroll-reveal, .gs_reveal, .elementor-invisible, [class*="elementor-animation-"] { opacity: 1 !important; transform: none !important; visibility: visible !important; }
                            [data-aos] { opacity: 1 !important; transform: none !important; }
                            .collapse:not(.show) { display: block !important; height: auto !important; }
                            .tab-pane, [role="tabpanel"] { display: block !important; opacity: 1 !important; }
                        `;
                        document.head.appendChild(style);
                        document.querySelectorAll('.collapse:not(.show), .accordion-collapse').forEach(el => { el.classList.add('show'); el.style.display = 'block'; el.style.height = 'auto'; });
                        document.querySelectorAll('.tab-pane, [role="tabpanel"]').forEach(el => { el.classList.add('active', 'show'); el.style.display = 'block'; el.style.opacity = '1'; });
                        document.querySelectorAll('details').forEach(el => { el.open = true; });
                    ''')
                    # V36 PATCH: Scroll to trigger animations
                    total_height = browser.execute_script("return document.body.scrollHeight")
                    viewport_height = browser.execute_script("return window.innerHeight")
                    if total_height > viewport_height:
                        scroll_step = viewport_height // 2
                        current_scroll = 0
                        while current_scroll < total_height:
                            browser.execute_script(f"window.scrollTo(0, {current_scroll})")
                            time.sleep(0.2)
                            current_scroll += scroll_step
                        browser.execute_script("window.scrollTo(0, 0)")
                        time.sleep(0.3)
                    # V36 PATCH: Expand all carousels
                    browser.execute_script('''
                        if (typeof Swiper !== 'undefined') {
                            document.querySelectorAll('.swiper').forEach(swiper => { if (swiper.swiper) swiper.swiper.destroy(true, true); });
                        }
                        document.querySelectorAll('.swiper').forEach(swiper => {
                            swiper.style.overflow = 'visible'; swiper.style.transform = 'none';
                            const wrapper = swiper.querySelector('.swiper-wrapper');
                            if (wrapper) { wrapper.style.display = 'flex'; wrapper.style.flexWrap = 'wrap'; wrapper.style.transform = 'none'; wrapper.style.transition = 'none'; }
                            swiper.querySelectorAll('.swiper-slide').forEach(slide => { slide.style.display = 'block'; slide.style.opacity = '1'; slide.style.visibility = 'visible'; slide.style.transform = 'none'; slide.style.width = 'auto'; slide.style.flex = '0 0 auto'; });
                            swiper.querySelectorAll('.swiper-pagination, .swiper-button-next, .swiper-button-prev').forEach(el => el.remove());
                        });
                        document.querySelectorAll('.owl-carousel').forEach(owl => {
                            owl.style.display = 'flex'; owl.style.flexWrap = 'wrap';
                            owl.querySelectorAll('.owl-item').forEach(item => { item.style.display = 'block'; item.style.opacity = '1'; item.style.visibility = 'visible'; item.style.transform = 'none'; item.style.width = 'auto'; });
                            owl.querySelectorAll('.owl-nav, .owl-dots').forEach(el => el.remove());
                        });
                        document.querySelectorAll('.slick-slider').forEach(slick => {
                            slick.style.display = 'flex'; slick.style.flexWrap = 'wrap';
                            slick.querySelectorAll('.slick-slide').forEach(slide => { slide.style.display = 'block'; slide.style.opacity = '1'; slide.style.visibility = 'visible'; slide.style.transform = 'none'; });
                            slick.querySelectorAll('.slick-dots, .slick-prev, .slick-next').forEach(el => el.remove());
                        });
                        document.querySelectorAll('.flickity-enabled').forEach(flick => {
                            flick.classList.remove('flickity-enabled'); flick.style.overflow = 'visible';
                            flick.querySelectorAll('.flickity-viewport').forEach(vp => { vp.style.overflow = 'visible'; vp.style.height = 'auto'; });
                            flick.querySelectorAll('.carousel-cell').forEach(cell => { cell.style.display = 'block'; cell.style.opacity = '1'; cell.style.visibility = 'visible'; cell.style.transform = 'none'; });
                        });
                        document.querySelectorAll('.splide').forEach(splide => {
                            splide.style.overflow = 'visible';
                            splide.querySelectorAll('.splide__slide').forEach(slide => { slide.style.display = 'block'; slide.style.opacity = '1'; slide.style.visibility = 'visible'; slide.style.transform = 'none'; });
                        });
                        document.querySelectorAll('[class*="carousel"]').forEach(carousel => {
                            carousel.style.overflow = 'visible'; carousel.style.display = 'flex'; carousel.style.flexWrap = 'wrap';
                            Array.from(carousel.children).forEach(child => { if (child.nodeType === 1) { child.style.display = 'block'; child.style.opacity = '1'; child.style.visibility = 'visible'; child.style.transform = 'none'; }});
                        });
                        document.querySelectorAll('.elementor-carousel').forEach(carousel => {
                            carousel.style.overflow = 'visible';
                            carousel.querySelectorAll('.swiper-slide, .slick-slide').forEach(slide => { slide.style.display = 'block'; slide.style.opacity = '1'; slide.style.visibility = 'visible'; });
                        });
                    ''')
                    # V36 PATCH: Wait for images to load
                    time.sleep(2)
                    # V36 PATCH: Force visible again
                    browser.execute_script('''
                        document.querySelectorAll('*').forEach(el => {
                            const style = window.getComputedStyle(el);
                            if (style.display === 'none') el.style.setProperty('display', 'block', 'important');
                            if (style.visibility === 'hidden') el.style.setProperty('visibility', 'visible', 'important');
                            if (parseFloat(style.opacity) === 0) el.style.setProperty('opacity', '1', 'important');
                        });
                    ''')

                    # V24: Validate page actually loaded (not a block page)
                    html = browser.get_page_source()
                    if len(html) < 500 or "cloudflare" in html.lower() or "checking your browser" in html.lower():
                        log(f"  [Page {current}/{total}] Blocked or empty page detected, waiting longer...", "WARN")
                        time.sleep(8)
                        html = browser.get_page_source()
                        if len(html) < 500:
                            log(f"  [Page {current}/{total}] Still blocked after wait, retry {attempt+1}/{max_retries}", "WARN")
                            browser.close()
                            time.sleep(3 + attempt * 2)  # Progressive delay
                            continue

                    browser.deep_scroll_and_trigger_all()
                    browser.wait_for_fonts()
                    browser.refresh_and_wait()
                    time.sleep(3)
                    browser.deep_scroll_and_trigger_all()
                    browser.wait_for_fonts()
                    time.sleep(2)

                    html = browser.get_page_source()
                    dom = self._extract_dom_from_source(html)
                    css = self._extract_css_from_page(html)
                    assets = self._extract_assets_from_page(html)
                    assets.extend(self._extract_assets_from_css_sheets(css))

                    # V24: Validate extraction quality
                    node_count = self._count(dom)
                    if node_count < 50:
                        log(f"  [Page {current}/{total}] Low node count ({node_count}), may be incomplete. Retrying...", "WARN")
                        browser.close()
                        time.sleep(3 + attempt * 2)
                        continue

                    title = ""
                    try:
                        title = browser.execute_script("return document.title;")
                    except:
                        pass
                    page_path = self._url_to_route(page_url)
                    log(f"  [Page {current}/{total}] Extracted: {node_count} nodes, {len(css)} CSS sheets, {len(assets)} assets")
                    return {
                        page_url: {
                            "dom": dom, "css": css, "assets": assets,
                            "title": title, "path": page_path,
                            "is_main": is_main, "html": html
                        }
                    }
                finally:
                    browser.close()
            except Exception as e:
                log(f"  [Page {current}/{total}] Attempt {attempt+1} error: {e}", "WARN")
                if attempt < max_retries - 1:
                    time.sleep(3 + attempt * 2)
                else:
                    log(f"  [Page {current}/{total}] Failed after {max_retries} attempts", "ERROR")
        return {}

    def _extract_page_single(self, page_url: str, is_main: bool, current: int, total: int):
        # V24: Retry loop for homepage extraction
        for attempt in range(3):
            self.browser.goto(page_url)
            time.sleep(5)  # V24: Longer wait for homepage

            # V36 PATCH: Force all hidden elements visible
            self._force_all_visible()
            # V36 PATCH: Scroll to trigger animations
            self._scroll_entire_page_for_animations()
            # V36 PATCH: Expand all carousels
            self._expand_all_carousels()
            # V36 PATCH: Wait for images to load
            time.sleep(2)
            # V36 PATCH: Force visible again
            self._force_all_visible()

            # V24: Validate page loaded
            html = self.browser.get_page_source()
            if len(html) < 500:
                log(f"  [Page {current}/{total}] Homepage seems empty, retrying...", "WARN")
                time.sleep(5)
                continue

            self.browser.deep_scroll_and_trigger_all()
            self.browser.wait_for_fonts()
            self.browser.refresh_and_wait()
            time.sleep(3)
            self.browser.deep_scroll_and_trigger_all()
            self.browser.wait_for_fonts()
            time.sleep(2)
            html = self.browser.get_page_source()
            dom = self._extract_dom_from_source(html)
            css = self._extract_css_from_page(html)
            assets = self._extract_assets_from_page(html)
            assets.extend(self._extract_assets_from_css_sheets(css))
            self._download_page_assets(assets)
            title = ""
            try:
                title = self.browser.execute_script("return document.title;")
            except:
                pass
            page_path = self._url_to_route(page_url)
            self.pages[page_url] = {
                "dom": dom, "css": css, "assets": assets,
                "title": title, "path": page_path,
                "is_main": is_main, "html": html
            }
            log(f"  [Page {current}/{total}] Extracted: {self._count(dom)} nodes, {len(css)} CSS sheets, {len(assets)} assets")
            return
        log(f"  [Page {current}/{total}] Homepage extraction failed after retries", "ERROR")


    def _save_progress(self):
        """V28: Save extraction progress to resume later"""
        try:
            progress = {
                "url": self.url,
                "pages": {k: {"title": v.get("title", ""), "path": v.get("path", ""), 
                             "node_count": self._count(v.get("dom")), "assets": len(v.get("assets", [])),
                             "css": len(v.get("css", []))} for k, v in self.pages.items()},
                "discovered": self.discovered_urls,
                "timestamp": datetime.now().isoformat()
            }
            progress_file = self.output / "_extraction_progress.json"
            progress_file.write_text(json.dumps(progress, indent=2), encoding="utf-8")
            log(f"  Progress saved: {len(self.pages)} pages extracted")
        except Exception as e:
            log(f"  Progress save failed: {e}", "WARN")

    def _load_progress(self):
        """V28: Load previous extraction progress"""
        progress_file = self.output / "_extraction_progress.json"
        if progress_file.exists():
            try:
                data = json.loads(progress_file.read_text(encoding="utf-8"))
                if data.get("url") == self.url:
                    log(f"  Found previous progress: {len(data.get('pages', {}))} pages")
                    return data
            except:
                pass
        return None

    def _normalize_attr_value(self, value):
        if value is None:
            return ""
        if isinstance(value, (list, tuple, set)):
            return " ".join(str(v) for v in value if v is not None)
        if isinstance(value, dict):
            try:
                return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
            except Exception:
                return str(value)
        if value is True:
            return "true"
        if value is False:
            return "false"
        return str(value)


    def _extract_dom_from_source(self, html: str) -> DOMNode:
        soup = None
        last_error = None
        for parser in ['lxml', 'html.parser', 'html5lib']:
            try:
                soup = BeautifulSoup(html, parser)
                break
            except Exception as e:
                last_error = e
                continue
        if soup is None:
            log(f"All parsers failed: {last_error}. Using basic fallback.", "WARN")
            return DOMNode(tag="div", attributes={"class": "fallback-container"},
                          text_content="Content extraction failed")

        def soup_to_node(element):
            if getattr(element, 'name', None) is None:
                return None
            if element.name in ('script', 'noscript', 'style'):
                return None

            attrs = {}
            for key, value in dict(element.attrs).items():
                attrs[key] = self._normalize_attr_value(value)

            inline_styles = attrs.get("style", "")
            node = DOMNode(
                tag=element.name,
                attributes=attrs,
                text_content="",
                inline_styles=inline_styles,
                is_svg=(element.name == 'svg')
            )

            text_chunks = []
            for child in element.children:
                if getattr(child, 'name', None) is not None:
                    c = soup_to_node(child)
                    if c:
                        node.children.append(c)
                elif isinstance(child, str):
                    cleaned = self._sanitize_text_content(child, parent_tag=element.name)
                    if cleaned:
                        text_chunks.append(cleaned)

            if text_chunks:
                if element.name in {"pre", "textarea", "code", "samp", "kbd", "var"}:
                    node.text_content = "".join(text_chunks)
                else:
                    node.text_content = " ".join(text_chunks).strip()

            return node

        body = soup.find('body') or soup.find('html') or soup
        return soup_to_node(body)


    def _extract_css_from_page(self, html: str) -> List[Dict]:
        css_data = []
        soup = None
        for parser in ['lxml', 'html.parser', 'html5lib']:
            try:
                soup = BeautifulSoup(html, parser)
                break
            except:
                continue
        if soup is None:
            return css_data

        for style_tag in soup.find_all('style'):
            style_text = style_tag.string or style_tag.get_text() or ''
            if style_text:
                css_data.append({"source": "inline", "text": style_text})
                self._parse_css(style_text, "inline")

        for link_tag in soup.find_all('link', rel=lambda x: x and 'stylesheet' in str(x).lower()):
            href = link_tag.get('href', '')
            if not href:
                continue
            abs_url = urljoin(self.base, href)
            cached = self._css_cache.get(abs_url)
            if cached is None:
                try:
                    r = requests.get(abs_url, headers={"User-Agent": self.downloader.user_agent}, timeout=30)
                    cached = r.text if r.status_code == 200 else ''
                except Exception:
                    cached = ''
                self._css_cache[abs_url] = cached
            if cached:
                css_data.append({"source": abs_url, "text": cached})
                if abs_url not in self._parsed_css_sources:
                    self._parse_css(cached, abs_url)
                    self._parsed_css_sources.add(abs_url)
        return css_data


    def _extract_assets_from_page(self, html: str) -> List[Dict]:
        assets = []
        soup = None
        for parser in ['lxml', 'html.parser', 'html5lib']:
            try:
                soup = BeautifulSoup(html, parser)
                break
            except:
                continue
        if soup is None:
            return assets
        for img in soup.find_all('img'):
            for attr in ['src', 'data-src', 'data-lazy-src', 'data-original']:
                src = img.get(attr)
                if src and not src.startswith('data:'):
                    assets.append({"url": urljoin(self.base, src), "type": "image"})
            srcset = img.get('srcset')
            if srcset:
                for entry in srcset.split(','):
                    url = entry.strip().split()[0]
                    if url:
                        assets.append({"url": urljoin(self.base, url), "type": "image"})
        for tag in soup.find_all(style=True):
            style = tag['style']
            urls = re.findall(r'url\(["\']?([^"\')]+)["\']?\)', style)
            for url in urls:
                if not url.startswith('data:'):
                    assets.append({"url": urljoin(self.base, url), "type": "image"})
        for link in soup.find_all('link', rel='preload', attrs={'as': 'font'}):
            href = link.get('href')
            if href:
                assets.append({"url": urljoin(self.base, href), "type": "font"})
        for video in soup.find_all(['video', 'source']):
            src = video.get('src')
            if src:
                assets.append({"url": urljoin(self.base, src), "type": "video"})
            poster = video.get('poster')
            if poster:
                assets.append({"url": urljoin(self.base, poster), "type": "image"})
        return assets

    def _extract_assets_from_css_sheets(self, css_data: List[Dict]) -> List[Dict]:
        assets = []
        seen = set()
        font_exts = {".woff", ".woff2", ".ttf", ".otf", ".eot"}
        image_exts = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".bmp", ".avif"}
        video_exts = {".mp4", ".webm", ".ogg", ".mov", ".m4v"}

        for sheet in css_data:
            source = sheet.get("source", self.base)
            base_url = self.base if source == "inline" else source
            for match in re.findall(r'url\(["\']?([^"\')]+)["\']?\)', sheet.get("text", "")):
                if not match or match.startswith("data:") or match.startswith("#"):
                    continue
                abs_url = urljoin(base_url, match)
                if abs_url in seen:
                    continue
                seen.add(abs_url)
                ext = Path(urlparse(abs_url).path).suffix.lower()
                if ext in font_exts:
                    asset_type = "font"
                elif ext in video_exts:
                    asset_type = "video"
                elif ext in image_exts:
                    asset_type = "image"
                else:
                    asset_type = "asset"
                assets.append({"url": abs_url, "type": asset_type})
        return assets

    def _download_all_assets(self):
        total = 0
        for page_data in self.pages.values():
            page_assets = page_data.get("assets", [])
            total += len(page_assets)
            self._download_page_assets(page_assets)
        if total:
            log(f"Downloaded asset references from all pages: {total}")


    def _download_page_assets(self, assets: List[Dict]):
        for asset in assets:
            url = asset["url"]
            if url in self.assets or url.startswith("data:"):
                continue
            filename = self._filename(url)
            is_font = asset.get("type") == "font" or any(e in filename.lower() for e in [".woff",".woff2",".ttf",".eot"])
            is_video = asset.get("type") == "video"
            folder = "fonts" if is_font else ("videos" if is_video else "assets")
            filepath = self.output / "public" / folder / filename
            local = f"{folder}/{filename}"
            if filepath.exists():
                self.assets[url] = local
                continue
            log(f"  Downloading: {url[:80]}...")
            success = self.downloader.download(url, filepath)
            if success:
                self.assets[url] = local
                log(f"    -> {local}")
            else:
                log(f"    FAILED", "WARN")

    def _parse_css(self, text, source):
        for m in re.finditer(r'@font-face\s*\{([^}]+)\}', text, re.DOTALL):
            ff = {"_source": source}
            for p in re.finditer(r'([\w-]+)\s*:\s*([^;]+)', m.group(1)):
                ff[p.group(1).strip()] = p.group(2).strip()
            if ff.get("font-family"):
                self.fonts.append(ff)
        for m in re.finditer(r'(?::root|html|body)\s*\{([^}]+)\}', text, re.DOTALL):
            for p in re.finditer(r'--([\w-]+)\s*:\s*([^;]+)', m.group(1)):
                self.vars[f"--{p.group(1)}"] = p.group(2).strip()

    def _filename(self, url):
        parsed = urlparse(url)
        path = unquote(parsed.path)
        name = Path(path).name or "asset"
        if not Path(name).suffix:
            name += ".bin"
        h = hashlib.md5(url.encode()).hexdigest()[:8]
        safe = re.sub(r'[^a-zA-Z0-9._-]', '_', name)
        return f"{h}_{safe}"

    def _url_to_route(self, url: str) -> str:
        parsed = urlparse(url)
        path = parsed.path.strip('/')
        if not path:
            return "/"
        if not path.startswith('/'):
            path = '/' + path
        return path

    def _count(self, node):
        if not node:
            return 0
        return 1 + sum(self._count(c) for c in node.children)


    # ============================================================
    # V36 PATCH METHODS: Force visible, scroll animations, expand carousels
    # ============================================================
    def _force_all_visible(self):
        """Force ALL hidden elements to be visible before DOM capture."""
        self.browser.execute_script("""
            // Remove all display:none and visibility:hidden
            document.querySelectorAll('*').forEach(el => {
                const style = window.getComputedStyle(el);
                if (style.display === 'none') {
                    el.style.setProperty('display', 'block', 'important');
                }
                if (style.visibility === 'hidden') {
                    el.style.setProperty('visibility', 'visible', 'important');
                }
                if (parseFloat(style.opacity) === 0) {
                    el.style.setProperty('opacity', '1', 'important');
                }
            });

            // Remove all CSS animations and transitions
            const style = document.createElement('style');
            style.id = 'extractor-force-visible';
            style.textContent = `
                *, *::before, *::after { 
                    animation: none !important; 
                    transition: none !important;
                    opacity: 1 !important;
                    visibility: visible !important;
                }
                .animate, .fadeIn, .fade-in, .fade-up, .fade-down, .slide-in,
                [data-animate], [data-animation], [data-scroll],
                .wow, .animated, .aos-animate, .reveal, .scroll-reveal, .gs_reveal,
                .elementor-invisible, [class*="elementor-animation-"] {
                    opacity: 1 !important;
                    transform: none !important;
                    visibility: visible !important;
                }
                [data-aos] { opacity: 1 !important; transform: none !important; }
                .collapse:not(.show) { display: block !important; height: auto !important; }
                .tab-pane, [role="tabpanel"] { display: block !important; opacity: 1 !important; }
            `;
            document.head.appendChild(style);

            // Expand all collapsed/accordion content
            document.querySelectorAll('.collapse:not(.show), .accordion-collapse').forEach(el => {
                el.classList.add('show');
                el.style.display = 'block';
                el.style.height = 'auto';
            });

            // Show all tabs content
            document.querySelectorAll('.tab-pane, [role="tabpanel"]').forEach(el => {
                el.classList.add('active', 'show');
                el.style.display = 'block';
                el.style.opacity = '1';
            });

            // Expand all details/summary elements
            document.querySelectorAll('details').forEach(el => {
                el.open = true;
            });
        """)
        log("  ✅ Forced all elements visible")

    def _scroll_entire_page_for_animations(self):
        """Scroll the entire page to trigger IntersectionObserver animations."""
        total_height = self.browser.execute_script("return document.body.scrollHeight")
        viewport_height = self.browser.execute_script("return window.innerHeight")

        if total_height <= viewport_height:
            log("  Page fits in viewport, no scrolling needed")
            return

        scroll_step = viewport_height // 2
        current = 0
        scroll_count = 0

        while current < total_height:
            self.browser.execute_script(f"window.scrollTo(0, {current})")
            time.sleep(0.2)
            current += scroll_step
            scroll_count += 1

        # Scroll back to top
        self.browser.execute_script("window.scrollTo(0, 0)")
        time.sleep(0.3)

        # Force everything visible after scroll
        self._force_all_visible()

        log(f"  ✅ Scrolled {scroll_count} steps ({total_height}px total)")

    def _expand_all_carousels(self):
        """Expand ALL carousel types to show all slides."""
        self.browser.execute_script("""
            // === SWIPER.JS ===
            if (typeof Swiper !== 'undefined') {
                document.querySelectorAll('.swiper').forEach(swiper => {
                    if (swiper.swiper) {
                        swiper.swiper.destroy(true, true);
                    }
                });
            }
            document.querySelectorAll('.swiper').forEach(swiper => {
                swiper.style.overflow = 'visible';
                swiper.style.transform = 'none';
                const wrapper = swiper.querySelector('.swiper-wrapper');
                if (wrapper) {
                    wrapper.style.display = 'flex';
                    wrapper.style.flexWrap = 'wrap';
                    wrapper.style.transform = 'none';
                    wrapper.style.transition = 'none';
                }
                swiper.querySelectorAll('.swiper-slide').forEach(slide => {
                    slide.style.display = 'block';
                    slide.style.opacity = '1';
                    slide.style.visibility = 'visible';
                    slide.style.transform = 'none';
                    slide.style.width = 'auto';
                    slide.style.flex = '0 0 auto';
                });
                swiper.querySelectorAll('.swiper-pagination, .swiper-button-next, .swiper-button-prev').forEach(el => el.remove());
            });

            // === OWL CAROUSEL ===
            document.querySelectorAll('.owl-carousel').forEach(owl => {
                owl.style.display = 'flex';
                owl.style.flexWrap = 'wrap';
                owl.querySelectorAll('.owl-item').forEach(item => {
                    item.style.display = 'block';
                    item.style.opacity = '1';
                    item.style.visibility = 'visible';
                    item.style.transform = 'none';
                    item.style.width = 'auto';
                });
                owl.querySelectorAll('.owl-nav, .owl-dots').forEach(el => el.remove());
            });

            // === SLICK CAROUSEL ===
            document.querySelectorAll('.slick-slider').forEach(slick => {
                slick.style.display = 'flex';
                slick.style.flexWrap = 'wrap';
                slick.querySelectorAll('.slick-slide').forEach(slide => {
                    slide.style.display = 'block';
                    slide.style.opacity = '1';
                    slide.style.visibility = 'visible';
                    slide.style.transform = 'none';
                });
                slick.querySelectorAll('.slick-dots, .slick-prev, .slick-next').forEach(el => el.remove());
            });

            // === FLICKITY ===
            document.querySelectorAll('.flickity-enabled').forEach(flick => {
                flick.classList.remove('flickity-enabled');
                flick.style.overflow = 'visible';
                flick.querySelectorAll('.flickity-viewport').forEach(vp => {
                    vp.style.overflow = 'visible';
                    vp.style.height = 'auto';
                });
                flick.querySelectorAll('.carousel-cell').forEach(cell => {
                    cell.style.display = 'block';
                    cell.style.opacity = '1';
                    cell.style.visibility = 'visible';
                    cell.style.transform = 'none';
                });
            });

            // === SPLIDE ===
            document.querySelectorAll('.splide').forEach(splide => {
                splide.style.overflow = 'visible';
                splide.querySelectorAll('.splide__slide').forEach(slide => {
                    slide.style.display = 'block';
                    slide.style.opacity = '1';
                    slide.style.visibility = 'visible';
                    slide.style.transform = 'none';
                });
            });

            // === GENERIC CAROUSELS ===
            document.querySelectorAll('[class*="carousel"]').forEach(carousel => {
                carousel.style.overflow = 'visible';
                carousel.style.display = 'flex';
                carousel.style.flexWrap = 'wrap';
                Array.from(carousel.children).forEach(child => {
                    if (child.nodeType === 1) {
                        child.style.display = 'block';
                        child.style.opacity = '1';
                        child.style.visibility = 'visible';
                        child.style.transform = 'none';
                    }
                });
            });

            // === ELEMENTOR CAROUSELS ===
            document.querySelectorAll('.elementor-carousel').forEach(carousel => {
                carousel.style.overflow = 'visible';
                carousel.querySelectorAll('.swiper-slide, .slick-slide').forEach(slide => {
                    slide.style.display = 'block';
                    slide.style.opacity = '1';
                    slide.style.visibility = 'visible';
                });
            });
        """)
        log("  ✅ Expanded all carousel types")

    def _detect_carousel_type(self, cls):
        """Detect carousel type from class name."""
        cls_lower = cls.lower()
        if "accreditation" in cls_lower: return "accreditation"
        if "media" in cls_lower: return "media"
        if "treatment" in cls_lower: return "treatment"
        if "testimonial" in cls_lower: return "testimonial"
        if "certification" in cls_lower: return "certification"
        if "video" in cls_lower: return "video"
        if "blog" in cls_lower: return "blog"
        if "team" in cls_lower: return "team"
        if "gallery" in cls_lower: return "gallery"
        if "review" in cls_lower: return "review"
        if "hero" in cls_lower: return "hero"
        if "before" in cls_lower or "after" in cls_lower: return "before-after"
        if "case" in cls_lower: return "case"
        if "proc" in cls_lower: return "procedure"
        if "pat" in cls_lower: return "patient"
        return "generic"


    def _static_mode(self):
        log("\n[STATIC] Creating exact mirror...")
        for page_url, page_data in self.pages.items():
            try:
                soup = None
                for parser in ['lxml', 'html.parser', 'html5lib']:
                    try:
                        soup = BeautifulSoup(page_data["html"], parser)
                        break
                    except:
                        continue
                if soup is None:
                    log(f"  Parser failed for {page_url}", "WARN")
                    continue
                self._fix_soup_urls(soup)
                if page_data["is_main"]:
                    output_path = self.output / "index.html"
                else:
                    route = page_data["path"].strip('/')
                    if not route:
                        route = "index"
                    output_path = self.output / f"{route}.html"
                    output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_text(str(soup), encoding="utf-8")
                log(f"  Saved: {output_path}")
            except Exception as e:
                log(f"  Failed to save {page_url}: {e}", "WARN")
        self._save_css_files()
        log("Static mirror complete.")

    def _emergency_static_fallback(self):
        log("EMERGENCY: Creating static fallback...")
        try:
            if not self.pages:
                log("No pages extracted. Creating minimal fallback...", "WARN")
                minimal_html = """<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"><title>Clone Fallback</title></head>
<body><h1>Extraction Failed</h1><p>Please check the logs and try again.</p></body>
</html>"""
                (self.output / "index.html").write_text(minimal_html, encoding="utf-8")
                log("Minimal fallback saved")
                return
            main_page = list(self.pages.values())[0]
            soup = None
            for parser in ['lxml', 'html.parser', 'html5lib']:
                try:
                    soup = BeautifulSoup(main_page["html"], parser)
                    break
                except:
                    continue
            if soup is None:
                log("All parsers failed for emergency fallback", "ERROR")
                return
            (self.output / "index.html").write_text(str(soup), encoding="utf-8")
            log("Emergency static fallback saved")
        except Exception as e:
            log(f"Emergency fallback failed: {e}", "ERROR")

    def _fix_soup_urls(self, soup):
        for img in soup.find_all("img"):
            if img.get("src"): img["src"] = self._rewrite(img.get("src"))
            if img.get("srcset"): img["srcset"] = self._rewrite_srcset(img.get("srcset"))
        for link in soup.find_all("link"):
            if link.get("href"): link["href"] = self._rewrite(link.get("href"))
        for script in soup.find_all("script"):
            if script.get("src"): script["src"] = self._rewrite(script.get("src"))
        for a in soup.find_all("a"):
            if a.get("href"):
                href = a["href"]
                # V22: Map internal links to local routes
                if href.startswith("http") and urlparse(href).netloc == self.domain:
                    local_route = self._url_to_route(href)
                    a["href"] = local_route
                elif href.startswith('/'):
                    a["href"] = href
        for tag in soup.find_all(style=True):
            tag["style"] = self._fix_css_url(tag["style"])

    def _rewrite(self, url):
        if not url or url.startswith("#") or url.startswith("javascript:"):
            return url
        if url in self.assets:
            path = self.assets[url]
            if not path.startswith("/"):
                path = "/" + path
            return path
        abs_url = urljoin(self.base, url) if not url.startswith("http") else url
        if abs_url in self.assets:
            path = self.assets[abs_url]
            if not path.startswith("/"):
                path = "/" + path
            return path
        return url

    def _rewrite_srcset(self, srcset):
        if not srcset:
            return ""
        entries = []
        for entry in srcset.split(","):
            parts = entry.strip().split()
            if parts:
                url = self._rewrite(parts[0])
                desc = parts[1] if len(parts) > 1 else ""
                entries.append(f"{url} {desc}".strip())
        return ", ".join(entries)

    def _fix_css_url(self, text, source_url=None):
        base_for_relative = self.base if not source_url or source_url == "inline" else source_url

        def replace(m):
            raw = m.group(1).strip("'\"")
            if raw.startswith("data:") or raw.startswith("#"):
                return m.group(0)
            abs_url = raw if raw.startswith("http") else urljoin(base_for_relative, raw)
            if raw in self.assets:
                path = self.assets[raw]
                if not path.startswith('/'):
                    path = '/' + path
                return f"url({path})"
            if abs_url in self.assets:
                path = self.assets[abs_url]
                if not path.startswith('/'):
                    path = '/' + path
                return f"url({path})"
            return m.group(0)

        return re.sub(r'url\(["\']?([^"\')]+)["\']?\)', replace, text)


    def _save_css_files(self):
        seen = set()
        for page_data in self.pages.values():
            for i, sheet in enumerate(page_data.get("css", [])):
                text = sheet["text"]
                h = hashlib.md5(text.encode()).hexdigest()
                if h in seen:
                    continue
                seen.add(h)
                fixed = self._fix_css_url(text, sheet.get("source"))
                filename = f"sheet_{i}_{h[:8]}.css"
                filepath = self.output / "css" / filename
                filepath.parent.mkdir(exist_ok=True)
                filepath.write_text(fixed, encoding="utf-8")


    def _react_mode(self):
        log("\n[REACT] Transcribing to React/Vite with Router...")
        try:
            self._write_react_css()
        except Exception as e:
            log(f"CSS write failed: {e}", "WARN")
        try:
            if self.fonts:
                self._write_react_fonts()
        except Exception as e:
            log(f"Font write failed: {e}", "WARN")
        try:
            if self.vars:
                self._write_react_vars()
        except Exception as e:
            log(f"Vars write failed: {e}", "WARN")
        route_imports = []
        route_definitions = []
        total_pages = len(self.pages)
        for page_idx, (page_url, page_data) in enumerate(self.pages.items(), start=1):
            page_name = self._page_to_component_name(page_url)
            page_path = page_data["path"]
            log(f"  [{page_idx}/{total_pages}] Generating React component: {page_name}.jsx")
            try:
                jsx = self._transcribe_jsx_safe(page_data["dom"])
                component_file = f"src/pages/{page_name}.jsx"
                (self.output / component_file).write_text(jsx, encoding="utf-8")
                route_imports.append(f"import {page_name} from './pages/{page_name}.jsx'")
                route_definitions.append(f'<Route path="{page_path}" element={{<{page_name} />}} />')
                log(f"    -> {component_file}")
            except Exception as e:
                log(f"  Failed to generate {page_name}: {e}", "WARN")
        if route_imports:
            self._generate_router_app(route_imports, route_definitions)
        else:
            fallback = self._create_fallback_app()
            (self.output / "src" / "App.jsx").write_text(fallback, encoding="utf-8")
        self._clean_generated_jsx_files()
        log("React project generated.")

    # V22 FIX: Component names cannot start with numbers
    def _page_to_component_name(self, url: str) -> str:
        if url in self._url_to_component_map:
            return self._url_to_component_map[url]
        parsed = urlparse(url)
        path = parsed.path.strip('/')
        if not path:
            name = "HomePage"
            self._url_to_component_map[url] = name
            return name
        name = path.replace('/', '_').replace('-', '_').replace('.', '_')
        name = re.sub(r'[^a-zA-Z0-9_]', '', name)
        parts = name.split('_')
        # V22: Ensure no part starts with a number
        cleaned_parts = []
        for p in parts:
            if p and p[0].isdigit():
                p = 'Page' + p
            cleaned_parts.append(p)
        name = ''.join(p.capitalize() for p in cleaned_parts if p)
        if not name:
            name = "Page"
        name = name + "Page"
        self._url_to_component_map[url] = name
        return name

    def _generate_router_app(self, imports, routes):
        lazy_defs = []
        for line in imports:
            m = re.match(r"import\s+([A-Za-z0-9_]+)\s+from\s+'([^']+)'", line.strip())
            if m:
                lazy_defs.append(f"const {m.group(1)} = lazy(() => import('{m.group(2)}'))")

        routes_str = "\n        ".join(routes)
        app_jsx = "import React, { Suspense, lazy } from 'react';\n"
        app_jsx += "import { Routes, Route } from 'react-router-dom';\n"
        app_jsx += "import './variables.css';\n"
        app_jsx += "import './fonts.css';\n"
        app_jsx += "import './global.css';\n"
        app_jsx += "import './runtime-fixes.css';\n"
        app_jsx += "import SiteRuntime from './SiteRuntime.jsx'\n"
        app_jsx += "\n" + "\n".join(lazy_defs) + "\n\n"
        app_jsx += "function App() {\n"
        app_jsx += "  return (\n"
        app_jsx += "    <>\n"
        app_jsx += "      <SiteRuntime />\n"
        app_jsx += "      <Suspense fallback={null}>\n"
        app_jsx += "        <Routes>\n"
        app_jsx += "          " + routes_str + "\n"
        app_jsx += "        </Routes>\n"
        app_jsx += "      </Suspense>\n"
        app_jsx += "    </>\n"
        app_jsx += "  );\n"
        app_jsx += "}\n\n"
        app_jsx += "export default App;\n"
        (self.output / "src" / "App.jsx").write_text(app_jsx, encoding="utf-8")


    def _create_fallback_app(self):
        return """import React from 'react';
import './variables.css';
import './fonts.css';
import './global.css';
import './runtime-fixes.css';

function App() {
  return (
    <div style={{width: '100vw', height: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', background: '#111'}}>
      <div style={{textAlign: 'center', color: '#fff'}}>
        <h1>Clone in Progress</h1>
        <p>Static files were extracted successfully.</p>
        <p>Check the output folder for index.html (static mode)</p>
      </div>
    </div>
  );
}

export default App;"""

    def _clean_generated_jsx_files(self):
        pages_dir = self.output / "src" / "pages"
        if not pages_dir.exists():
            return
        cleaned = 0
        for path in pages_dir.glob('*.jsx'):
            lines = path.read_text(encoding='utf-8').splitlines()
            new_lines = []
            changed = False
            for line in lines:
                stripped = line.strip()
                remove = False
                if stripped and '<' not in stripped and '>' not in stripped:
                    if stripped.startswith(('.', '#')):
                        remove = True
                    elif 'wp:' in stripped:
                        remove = True
                    elif stripped.startswith('*/'):
                        remove = True
                if remove:
                    cleaned += 1
                    changed = True
                    continue
                new_lines.append(line)
            if changed:
                path.write_text("\n".join(new_lines) + "\n", encoding='utf-8')
        if cleaned:
            log(f"Cleaned {cleaned} stray JSX artifact lines")


    def _write_react_css(self):
        """V36: Preserve full CSS sheets, localize asset URLs, and drop fragile @import lines."""
        sheet_hashes = set()
        charset = None
        body_parts = []

        charset_re = re.compile(r'@charset\s+[^;]+;', re.IGNORECASE)
        import_re = re.compile(r'@import\s+[^;]+;', re.IGNORECASE)

        for page_data in self.pages.values():
            for sheet in page_data.get("css", []):
                raw_text = sheet.get("text", "")
                if not raw_text:
                    continue
                h = hashlib.md5(raw_text.encode('utf-8', errors='ignore')).hexdigest()
                if h in sheet_hashes:
                    continue
                sheet_hashes.add(h)

                fixed = self._fix_css_url(raw_text, sheet.get("source"))
                fixed = fixed.replace("\r\n", "\n").replace("\r", "\n").replace("\ufeff", "")

                if charset is None:
                    m = charset_re.search(fixed)
                    if m:
                        charset = m.group(0).strip()
                fixed = charset_re.sub("", fixed)
                fixed = import_re.sub("", fixed)
                fixed = self._fix_css_blocks(fixed).strip()
                if fixed:
                    source = sheet.get("source", "inline")
                    body_parts.append(f"/* SOURCE: {source} */\n{fixed}")

        parts = []
        if charset:
            parts.append(charset)
        if body_parts:
            parts.append("\n\n".join(body_parts))

        css_text = "\n\n".join(part for part in parts if part).strip()
        css_text = re.sub(r"\n{3,}", "\n\n", css_text)
        if not css_text:
            css_text = "/* Global styles */"
        if len(css_text) > 500000:
            log("WARNING: CSS is " + str(int(len(css_text)/1024)) + "KB", "WARN")
        (self.output / "src" / "global.css").write_text(css_text, encoding="utf-8")


    def _fix_css_blocks(self, css_text: str) -> str:
        """V33: Remove unmatched closing braces and close any remaining open blocks."""
        if not css_text:
            return ""

        css_text = css_text.replace("\ufeff", "")
        result = []
        brace_depth = 0
        in_comment = False
        in_string = False
        string_char = None
        i = 0

        while i < len(css_text):
            char = css_text[i]
            next_char = css_text[i + 1] if i + 1 < len(css_text) else ""

            if in_comment:
                result.append(char)
                if char == "*" and next_char == "/":
                    result.append(next_char)
                    in_comment = False
                    i += 2
                    continue
                i += 1
                continue

            if in_string:
                result.append(char)
                if char == "\\" and i + 1 < len(css_text):
                    result.append(css_text[i + 1])
                    i += 2
                    continue
                if char == string_char:
                    in_string = False
                    string_char = None
                i += 1
                continue

            if char == "/" and next_char == "*":
                result.append(char)
                result.append(next_char)
                in_comment = True
                i += 2
                continue

            if char in ('"', "'"):
                result.append(char)
                in_string = True
                string_char = char
                i += 1
                continue

            if char == "{":
                brace_depth += 1
                result.append(char)
                i += 1
                continue

            if char == "}":
                if brace_depth > 0:
                    brace_depth -= 1
                    result.append(char)
                i += 1
                continue

            result.append(char)
            i += 1

        if brace_depth > 0:
            result.append("}" * brace_depth)

        cleaned = ''.join(result)
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
        return cleaned


    def _write_react_fonts(self):
        """V33: Emit parsed @font-face rules without failing when no fonts are found."""
        out_file = self.output / "src" / "fonts.css"
        if not self.fonts:
            out_file.write_text("/* Fonts */", encoding="utf-8")
            return

        rules = []
        seen = set()
        for font in self.fonts:
            family = font.get("font-family", "")
            src = font.get("src", "")
            key = (family, src, font.get("font-weight", ""), font.get("font-style", ""))
            if not family or not src or key in seen:
                continue
            seen.add(key)
            block = ["@font-face {"]
            for k, v in font.items():
                if k == "_source":
                    continue
                block.append(f"  {k}: {self._fix_css_url(v, font.get("_source"))};")
            block.append("}")
            rules.append("\n".join(block))

        out_file.write_text("\n\n".join(rules) if rules else "/* Fonts */", encoding="utf-8")


    def _write_react_vars(self):
        parts = [":root {"]
        for name, val in sorted(self.vars.items()):
            parts.append(f"  {name}: {val};")
        parts.append("}")
        (self.output / "src" / "variables.css").write_text("\n".join(parts), encoding="utf-8")


    def _transcribe_jsx_safe(self, dom) -> str:
        try:
            return self._transcribe_jsx(dom)
        except RecursionError:
            log("DOM too deep, using simplified transcription", "WARN")
            return self._transcribe_jsx_simplified(dom)
        except Exception as e:
            log(f"Full transcription failed: {e}", "WARN")
            return self._transcribe_jsx_simplified(dom)

    def _transcribe_jsx_simplified(self, dom) -> str:
        def simple_transcribe(node, depth=0):
            if not node:
                return ""
            tag = node.tag
            if tag in ("document", "html", "head", "script", "noscript", "style"):
                children = ""
                for c in node.children:
                    ch = simple_transcribe(c, depth)
                    if ch.strip(): children += ch
                return children
            indent = "  " * depth
            attrs = []
            if "class" in node.attributes:
                attrs.append('className="' + self._sanitize_attr_value(node.attributes["class"]) + '"')
            if "id" in node.attributes:
                attrs.append('id="' + self._sanitize_attr_value(node.attributes["id"]) + '"')
            if "src" in node.attributes:
                attrs.append('src="' + self._sanitize_attr_value(self._rewrite(node.attributes["src"])) + '"')
            if "href" in node.attributes:
                attrs.append('href="' + self._sanitize_attr_value(self._rewrite_internal_link(node.attributes["href"])) + '"')
            if "alt" in node.attributes:
                attrs.append('alt="' + self._sanitize_attr_value(node.attributes["alt"]) + '"')
            attr_str = " " + " ".join(attrs) if attrs else ""
            self_closing = {"area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"}
            if tag in self_closing:
                return f"{indent}<{tag}{attr_str} />\n"
            children = ""
            for c in node.children[:50]:
                ch = simple_transcribe(c, depth + 1)
                if ch.strip(): children += ch
            if node.text_content.strip():
                text = self._sanitize_text_content(node.text_content, parent_tag=tag)[:200]
                text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                children += f"{indent}  {text}\n"
            if not children.strip():
                return f"{indent}<{tag}{attr_str}></{tag}>\n"
            return f"{indent}<{tag}{attr_str}>\n{children}{indent}</{tag}>\n"
        body = simple_transcribe(dom, 0)
        imports = """import React from 'react';
import './../variables.css';
import './../fonts.css';
import './../global.css';
"""
        if (self.output / "src" / "corrections.css").exists():
            imports += "import './../corrections.css';\n"
        imports += "\n"
        component = """function Page() {
  return (
    <>
"""
        for line in body.split("\n"):
            if line.strip():
                component += "      " + line + "\n"
        component += """    </>
  );
}

export default Page;
"""
        return imports + component

    def _sanitize_attr_value(self, value: str) -> str:
        """V33: Comprehensive HTML attribute value sanitizer for JSX."""
        if value is None:
            return ""
        if not isinstance(value, str):
            value = self._normalize_attr_value(value)
        if not value:
            return value

        zw_chars = ["\u200b", "\u200c", "\u200d", "\ufeff", "\u00ad",
                    "\u2060", "\ufe0f", "\u200e", "\u200f"]
        for zw in zw_chars:
            value = value.replace(zw, "")

        value = "".join(c for c in value if ord(c) >= 32 or c in "\t\n\r")
        value = value.replace("{", "&#123;").replace("}", "&#125;")
        value = value.replace("[", "&#91;").replace("]", "&#93;")
        value = value.replace('"', "&quot;")
        value = value.replace("\\", "&#92;")
        value = value.replace("<", "&lt;").replace(">", "&gt;")
        value = re.sub(r"&(?!#?\w+;)", "&amp;", value)

        max_attr_len = 2000
        if len(value) > max_attr_len:
            value = value[:max_attr_len] + "..."

        return value

    def _sanitize_text_content(self, text: str, parent_tag: str = "") -> str:
        if text is None:
            return ""
        if not isinstance(text, str):
            text = str(text)
        zw_chars = ["\u200b", "\u200c", "\u200d", "\ufeff", "\u00ad",
                    "\u2060", "\ufe0f", "\u200e", "\u200f"]
        for zw in zw_chars:
            text = text.replace(zw, "")
        text = text.replace("\xa0", " ")
        preserve_tags = {"pre", "textarea", "code", "samp", "kbd", "var"}
        if parent_tag.lower() in preserve_tags:
            allowed_ctrl = chr(9) + chr(10) + chr(13)
            text = "".join(c for c in text if ord(c) >= 32 or c in allowed_ctrl)
            return text
        text = text.replace("\r", " ").replace("\n", " ").replace("\t", " ")
        text = "".join(c for c in text if ord(c) >= 32 or c == " ")
        text = re.sub(r"\s+", " ", text).strip()
        if not text:
            return ""
        if re.match(r'^[.#][A-Za-z0-9_\-#.: >+,\[\]()]+$', text):
            return ""
        if 'wp:' in text and text.count('{') <= 2 and text.count('}') <= 2:
            return ""
        return text


    def _to_react_attr_name(self, attr_name: str) -> str:
        if not attr_name:
            return ""
        if attr_name.startswith("data-") or attr_name.startswith("aria-"):
            return attr_name
        mapping = {
            "class": "className",
            "for": "htmlFor",
            "srcset": "srcSet",
            "tabindex": "tabIndex",
            "maxlength": "maxLength",
            "minlength": "minLength",
            "readonly": "readOnly",
            "colspan": "colSpan",
            "rowspan": "rowSpan",
            "viewbox": "viewBox",
            "xlink:href": "xlinkHref",
            "xml:space": "xmlSpace",
            "xmlns:xlink": "xmlnsXlink",
            "http-equiv": "httpEquiv",
            "accept-charset": "acceptCharset",
            "autocapitalize": "autoCapitalize",
            "autocomplete": "autoComplete",
            "autocorrect": "autoCorrect",
            "autofocus": "autoFocus",
            "autoplay": "autoPlay",
            "playsinline": "playsInline",
            "srcdoc": "srcDoc",
            "referrerpolicy": "referrerPolicy",
            "fetchpriority": "fetchPriority",
        }
        lower = attr_name.lower()
        if lower in mapping:
            return mapping[lower]
        if ':' in attr_name or '-' in attr_name:
            parts = re.split(r'[:-]+', attr_name)
            if not parts:
                return attr_name
            return parts[0] + ''.join(p[:1].upper() + p[1:] for p in parts[1:] if p)
        return attr_name

    def _transcribe_jsx(self, dom):
        boolean_attrs = {
            "allowFullScreen", "async", "autoFocus", "autoPlay", "checked", "controls",
            "default", "defer", "disabled", "formNoValidate", "hidden", "loop",
            "multiple", "muted", "noModule", "noValidate", "open", "playsInline",
            "readOnly", "required", "reversed", "scoped", "seamless", "selected", "itemScope"
        }

        def transcribe(node, depth=0):
            if not node:
                return ""
            tag = node.tag
            indent = "  " * depth

            if tag in ("document", "html", "body", "head", "script", "noscript", "style"):
                children = ""
                for c in node.children:
                    ch = transcribe(c, depth)
                    if ch.strip():
                        children += ch
                return children

            attrs = []
            for raw_key, raw_value in node.attributes.items():
                if raw_key == "style":
                    continue
                if raw_key.startswith("on"):
                    continue

                key = self._to_react_attr_name(raw_key)
                if not key:
                    continue

                value = raw_value
                if raw_key == "src":
                    value = self._rewrite(raw_value)
                elif raw_key == "href":
                    value = self._rewrite_internal_link(raw_value)
                elif raw_key == "srcset":
                    value = self._rewrite_srcset(raw_value)

            # V36 PATCH: Add carousel data attributes
            if tag in ("div", "section", "ul", "ol"):
                cls = node.attributes.get("class", "")
                carousel_patterns = ["carousel", "swiper", "slider", "slick", "owl", "flickity", "splide"]
                if any(p in cls.lower() for p in carousel_patterns):
                    attrs.append('data-carousel="true"')
                    attrs.append(f'data-carousel-type="{self._detect_carousel_type(cls)}"')

                norm_value = self._normalize_attr_value(value)
                if key in boolean_attrs:
                    if norm_value.strip().lower() in ("", "true", "1", raw_key.lower(), key.lower()):
                        attrs.append(key)
                    continue

                attrs.append(f'{key}="{self._sanitize_attr_value(norm_value)}"')

            if node.inline_styles:
                style_obj = self._to_react_style(node.inline_styles)
                if style_obj:
                    attrs.append(f'style={style_obj}')

            attr_str = " " + " ".join(attrs) if attrs else ""
            self_closing = {"area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"}
            if tag in self_closing:
                return f"{indent}<{tag}{attr_str} />\n"

            children = ""
            for c in node.children:
                ch = transcribe(c, depth + 1)
                if ch.strip():
                    children += ch

            text = self._sanitize_text_content(node.text_content, parent_tag=tag)
            if text:
                text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                children += f"{indent}  {text}\n"

            if not children.strip():
                return f"{indent}<{tag}{attr_str}></{tag}>\n"
            return f"{indent}<{tag}{attr_str}>\n{children}{indent}</{tag}>\n"

        body = transcribe(dom, 0)
        imports = """import React from 'react';
import './../variables.css';
import './../fonts.css';
import './../global.css';
"""
        if (self.output / "src" / "corrections.css").exists():
            imports += "import './../corrections.css';\n"
        imports += "\n"
        component = """function Page() {
  return (
    <>
"""
        for line in body.split("\n"):
            if line.strip():
                component += "      " + line + "\n"
        component += """    </>
  );
}

export default Page;
"""
        return imports + component


    # V22: Rewrite internal links to local routes
    def _rewrite_internal_link(self, href: str) -> str:
        if not href or href.startswith("#") or href.startswith("javascript:") or href.startswith("mailto:") or href.startswith("tel:"):
            return href
        if href.startswith("http"):
            parsed = urlparse(href)
            if parsed.netloc == self.domain:
                return self._url_to_route(href)
            return href
        if href.startswith('/'):
            abs_url = urljoin(self.base, href)
            if abs_url in self._route_map:
                return self._route_map[abs_url]
            return href
        return href

    def _to_react_style(self, css_text):
        if not css_text:
            return ""
        pairs = []
        for decl in css_text.split(";"):
            decl = decl.strip()
            if not decl or ":" not in decl:
                continue
            idx = decl.index(":")
            prop = decl[:idx].strip()
            val = decl[idx+1:].strip()
            if not prop or not val:
                continue
            react_prop = self._to_react_prop(prop)
            if 'url(' in val:
                val = self._fix_css_url(val)
            if val.replace(".", "").replace("-", "").isdigit():
                pairs.append(f'{react_prop}: {val}')
            elif val in ("true", "false"):
                pairs.append(f'{react_prop}: {val}')
            else:
                safe_val = json.dumps(self._sanitize_text_content(val), ensure_ascii=False)
                pairs.append(f'{react_prop}: {safe_val}')
        return "{{ " + ", ".join(pairs) + " }}" if pairs else ""


    def _to_react_prop(self, css_prop):
        mapping = {
            "background-color": "backgroundColor", "background-image": "backgroundImage",
            "background-size": "backgroundSize", "background-position": "backgroundPosition",
            "border-radius": "borderRadius", "border-top": "borderTop",
            "border-right": "borderRight", "border-bottom": "borderBottom", "border-left": "borderLeft",
            "box-shadow": "boxShadow", "font-family": "fontFamily", "font-size": "fontSize",
            "font-weight": "fontWeight", "font-style": "fontStyle", "line-height": "lineHeight",
            "text-align": "textAlign", "text-decoration": "textDecoration",
            "z-index": "zIndex", "flex-direction": "flexDirection",
            "justify-content": "justifyContent", "align-items": "alignItems",
            "gap": "gap", "transform": "transform", "transition": "transition",
            "margin-top": "marginTop", "margin-right": "marginRight",
            "margin-bottom": "marginBottom", "margin-left": "marginLeft",
            "padding-top": "paddingTop", "padding-right": "paddingRight",
            "padding-bottom": "paddingBottom", "padding-left": "paddingLeft",
        }
        if css_prop in mapping:
            return mapping[css_prop]
        if "-" in css_prop:
            parts = css_prop.split("-")
            return parts[0] + "".join(p.capitalize() for p in parts[1:])
        return css_prop


    def _audit_and_correct(self):
        log("\n[AUDIT] Pixel-perfect iteration...")
        log("Installing npm dependencies...")
        try:
            result = subprocess.run(["npm", "install"], cwd=self.output, capture_output=True, text=True, timeout=120)
            if result.returncode != 0:
                log(f"npm install warning: {result.stderr[:200]}", "WARN")
            else:
                log("npm install successful")
        except Exception as e:
            log(f"npm install failed: {e}", "WARN")
            log("You may need to run 'npm install' manually", "WARN")
        for iteration in range(1, self.max_iterations + 1):
            self.iteration = iteration
            log(f"\n--- Iteration {iteration}/{self.max_iterations} ---")
            dev = None
            try:
                dev = subprocess.Popen(
                    ["npm", "run", "dev", "--", "--port", str(DEV_SERVER_PORT)],
                    cwd=self.output, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
                )
                clone_url = self._wait_server(dev)
                if not clone_url:
                    log("Dev server failed to start", "ERROR")
                    if dev:
                        dev.terminate()
                    break
                orig_path = self.output / f"_orig_{iteration}.png"
                clone_path = self.output / f"_clone_{iteration}.png"
                self._screenshot_orig(orig_path)
                self._screenshot_clone(clone_path, clone_url)
                result = self._compare(orig_path, clone_path, iteration)
                log(f"Mismatch: {result['mismatch']:.3f}% | SSIM: {result['ssim']:.6f}")
                if result['mismatch'] < self.best_mismatch:
                    self.best_mismatch = result['mismatch']
                    self.best_ssim = result['ssim']
                    log(f"NEW BEST: {self.best_mismatch:.3f}%")
                if result['mismatch'] <= PIXEL_THRESHOLD:
                    log("PIXEL PERFECT!")
                    break
                if iteration < self.max_iterations:
                    log("Applying corrections...")
                    self._apply_corrections()
                    for page_url, page_data in self.pages.items():
                        try:
                            page_name = self._page_to_component_name(page_url)
                            jsx = self._transcribe_jsx_safe(page_data["dom"])
                            (self.output / f"src/pages/{page_name}.jsx").write_text(jsx, encoding="utf-8")
                        except Exception as e:
                            log(f"Correction for {page_url} failed: {e}", "WARN")
            except Exception as e:
                log(f"Iteration {iteration} failed: {e}", "ERROR")
            finally:
                if dev:
                    dev.terminate()
                    try:
                        dev.wait(timeout=5)
                    except:
                        dev.kill()
        self._report()

    def _wait_server(self, process):
        for i in range(SERVER_TIMEOUT // 2):
            time.sleep(2)
            try:
                urllib.request.urlopen(f"http://localhost:{DEV_SERVER_PORT}", timeout=2)
                return f"http://localhost:{DEV_SERVER_PORT}"
            except:
                pass
            if process.poll() is not None:
                return None
        return None

    def _screenshot_orig(self, path):
        self.browser.goto(self.url)
        time.sleep(3)
        self.browser.screenshot(str(path))

    def _screenshot_clone(self, path, url):
        b = StealthBrowserManager()
        b.launch(headless=True, viewport=self.viewport)
        b.goto(url)
        time.sleep(3)
        b.screenshot(str(path))
        b.close()

    def _compare(self, orig_path, clone_path, iteration):
        img1 = Image.open(orig_path).convert("RGB")
        img2 = Image.open(clone_path).convert("RGB")
        w1, h1 = img1.size
        w2, h2 = img2.size
        w, h = max(w1, w2), max(h1, h2)
        if w1 != w or h1 != h:
            new1 = Image.new("RGB", (w, h), (255, 255, 255))
            new1.paste(img1, (0, 0))
            img1 = new1
        if w2 != w or h2 != h:
            new2 = Image.new("RGB", (w, h), (255, 255, 255))
            new2.paste(img2, (0, 0))
            img2 = new2
        arr1 = np.array(img1).astype(np.float32)
        arr2 = np.array(img2).astype(np.float32)
        diff = np.abs(arr1 - arr2)
        perceptual = np.any(diff > 3, axis=2)
        diff_pixels = int(np.sum(perceptual))
        total = w * h
        mismatch = (diff_pixels / total) * 100
        mean1, mean2 = np.mean(arr1), np.mean(arr2)
        std1, std2 = np.std(arr1), np.std(arr2)
        cov = np.mean((arr1 - mean1) * (arr2 - mean2))
        ssim = (2 * mean1 * mean2 + 0.01) * (2 * cov + 0.03) / \
               ((mean1**2 + mean2**2 + 0.01) * (std1**2 + std2**2 + 0.03))
        diff_img = Image.new("RGB", (w, h), (0, 0, 0))
        diff_arr = np.array(diff_img)
        diff_arr[perceptual] = [255, 0, 0]
        diff_img = Image.fromarray(diff_arr.astype(np.uint8))
        diff_img.save(self.output / f"_diff_{iteration}.png")
        return {"mismatch": mismatch, "ssim": ssim, "diff_pixels": diff_pixels, "total": total}

    def _apply_corrections(self):
        corrections = []
        def walk(node):
            if not node or node.tag in ("html","body","head","script","noscript"):
                for c in (node.children if node else []):
                    walk(c)
                return
            selector = node.tag
            if "id" in node.attributes:
                selector += f"#{node.attributes['id']}"
            elif "class" in node.attributes:
                classes = node.attributes["class"].replace(" ", ".")
                selector += f".{classes}"
            if node.computed_styles:
                for prop, val in node.computed_styles.items():
                    if node.inline_styles and prop in node.inline_styles.lower():
                        continue
                    corrections.append(f"{selector} {{ {prop}: {val} !important; }}")
            for c in node.children:
                walk(c)
        for page_data in self.pages.values():
            walk(page_data.get("dom"))
        css = "/* Auto-corrections */\n\n" + "\n".join(corrections[:300])
        (self.output / "src" / "corrections.css").write_text(css, encoding="utf-8")
        log(f"Applied {len(corrections[:300])} corrections")

    def _report(self):
        report = {
            "cloner": "Universal Website Extractor V36",
            "mode": self.mode,
            "url": self.url,
            "best_mismatch": self.best_mismatch,
            "best_ssim": self.best_ssim,
            "iterations": self.iteration,
            "output": str(self.output.absolute()),
            "accuracy": f"{max(0, 100-self.best_mismatch):.1f}%",
            "pages_cloned": len(self.pages),
            "pages_discovered": len(self.discovered_urls),
            "stealth_engine": self.browser.engine if self.browser else "none",
            "timestamp": datetime.now().isoformat()
        }
        (self.output / "CLONE_REPORT.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Universal Website Extractor V36")
    parser.add_argument("url", help="URL to clone")
    parser.add_argument("-o", "--output", default="website_clone", help="Output directory")
    parser.add_argument("--mode", choices=["static", "react"], default="react")
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--iterations", type=int, default=25)
    parser.add_argument("--max-pages", type=int, default=50, help="Max pages to crawl (0 = unlimited)")
    parser.add_argument("--parallel", type=int, default=10, help="Parallel extraction workers")
    parser.add_argument("--engine", choices=["patchright", "seleniumbase", "playwright", "nodriver", "selenium", "requests"], 
                       help="Stealth engine priority (default: auto-select best)")
    parser.add_argument("--headless", action="store_true", help="Run browser headless (less stealthy)")
    args = parser.parse_args()
    engine = [args.engine] if args.engine else None
    extractor = UniversalWebsiteExtractor(
        url=args.url,
        output=args.output,
        mode=args.mode,
        viewport={"width": args.width, "height": args.height},
        iterations=args.iterations,
        max_pages=args.max_pages,
        engine=engine,
        parallel=args.parallel
    )
    extractor.clone()

if __name__ == "__main__":
    main()
