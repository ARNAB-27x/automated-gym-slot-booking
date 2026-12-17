import requests
import os
import time
from urllib.parse import urljoin
import ddddocr
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright
start = time.perf_counter()
with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    page.goto("https://login.gitam.edu/")
    page.get_by_placeholder("User ID").fill("2026014515")
    page.get_by_placeholder("Password").fill("tanusreedey@123")
    login_btn=page.get_by_role("button",name="LOGIN")
    while  login_btn.is_visible():
            page.get_by_placeholder("User ID").fill("2026014515")
            page.get_by_placeholder("Password").fill("tanusreedey@123")
            img = page.locator("#imgCaptcha")

            img.wait_for(state="visible")

            img.screenshot(path="captcha.png")

            print("Displayed CAPTCHA saved!")




            with open("captcha.png", "rb") as f:
                raw_text = ddddocr.DdddOcr(show_ad=False).classification(f.read())

            img = Image.open("captcha.png").convert("RGB")
            w, h = img.size
            px = img.load()

            clean = Image.new("L", (w, h), 255)
            cpx = clean.load()
            for y in range(h):
                for x in range(w):
                    r, g, b = px[x, y]
                    if max(r, g, b) - min(r, g, b) > 45:
                        cpx[x, y] = 0

            clean = clean.filter(ImageFilter.MedianFilter(size=3))
            cpx = clean.load()

            boxes = []
            in_box = False
            for x in range(w):
                ys = [y for y in range(h) if cpx[x, y] == 0]
                if ys and not in_box:
                    sx, top, bot, in_box = x, min(ys), max(ys), True
                elif ys and in_box:
                    top, bot = min(top, min(ys)), max(bot, max(ys))
                elif not ys and in_box:
                    if x - sx >= 3 and bot - top >= 5:
                        boxes.append((top, bot, x - sx))
                    in_box = False

            if len(boxes) == len(raw_text) and boxes:
                cap_h = max(b[1] - b[0] for b in boxes)
                base_y = sorted(b[1] for b in boxes)[len(boxes) // 2]
                fixed = []
                for ch, (top, bot, bw) in zip(raw_text, boxes):
                    if ch.isalpha() and (bot - top) >= cap_h - 2 and abs(bot - base_y) <= 2:
                        fixed.append(ch.upper())
                    else:
                        fixed.append(ch.lower())
                captcha_text = "".join(fixed)
            else:
                captcha_text = raw_text
            
            print("Raw:", raw_text)
            print("Extracted CAPTCHA:", captcha_text)
            
            page.get_by_placeholder("Enter code above (case-sensitive)").fill(captcha_text)
            
            page.get_by_role("button",name="LOGIN").click()
            
            os.remove("captcha.png")
    
    page.wait_for_load_state("load")

    page.locator(".custom-close").click()
    page.locator(".menu").click()
    page.get_by_role("link",name="G-Sports").click()
    page.get_by_text("Fitness & Performance Centre", exact=True).click()
    page.locator("select#res-dates").click();
    dropdown = page.locator("#res-dates")

    options = dropdown.locator("option")
    last_option = options.last

    value = last_option.get_attribute("value")

    dropdown.select_option(value)

    print("Selected last date:", last_option.inner_text())
    page.locator("select#facilities").click()
    page.locator("#facilities").select_option(value="33")
    page.locator('button[data-id="77"]').click()
    slot = page.locator('button[data-slot="03:00 PM to 04:00 PM"]')
    if slot.is_enabled():
         slot.click()
         page.get_by_role("button",name="Schedule").click()
         print("Done Sir i booked it!!")
    else:
         print("sorry Sir all Booked")
    
    
    browser.close()
print(f"Total time: {time.perf_counter() - start:.2f} seconds")    
