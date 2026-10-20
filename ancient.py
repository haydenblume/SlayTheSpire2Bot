import cv2
import numpy as np
import pytesseract
from readScreen import get_screen
from PIL import Image
import pandas as pd
import pyautogui
import time

neowRelics = [
    {"name": "silver_crucible", "extra_step": False},
    {"name": "silken_tress", "extra_step": False},
    {"name": "leafy_poultice", "extra_step": False},
    {"name": "lost_coffer", "extra_step": True},
    {"name": "new_leaf", "extra_step": True},
    {"name": "arcane_scroll", "extra_step": False},
    {"name": "phial_holster", "extra_step": False},
    {"name": "fishing_rod", "extra_step": False},
    {"name": "small_capsule", "extra_step": False},
    {"name": "cursed_pearl", "extra_step": False},
    {"name": "golden_pearl", "extra_step": False},
    {"name": "hefty_tablet", "extra_step": True},
    {"name": "precise_scissors", "extra_step": True},
    {"name": "kaleidoscope", "extra_step": True},
    {"name": "precarious_shears", "extra_step": True},
    {"name": "neow's_torment", "extra_step": False},
    {"name": "booming_conch", "extra_step": False},
    {"name": "lead_paperweight", "extra_step": True},
    {"name": "pomander", "extra_step": True},
    {"name": "neow's_talisman", "extra_step": False},
    {"name": "nutritious_oyster", "extra_step": False},
    {"name": "stone_humidifier", "extra_step": False},
    {"name": "lava_rock", "extra_step": False},
    {"name": "large_capsule", "extra_step": False},
    {"name": "winged_boots", "extra_step": False},
    {"name": "scroll_boxes", "extra_step": True},
    {"name": "neow's_bones", "extra_step": True}]

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

RELIC_SLOTS = [
    {"region": (450, 750, 1440, 840), "click_x": 960, "click_y": 780},
    {"region": (450, 850, 1440, 940), "click_x": 960, "click_y": 890},
    {"region": (450, 950, 1440, 1040), "click_x": 960, "click_y": 990},
]

def clean_text(s):
    s = s.lower()
    for ch in "'’`":
        s = s.replace(ch, "")
    return " ".join(s.split())

def read_slot(image, slot):
    x1, y1, x2, y2 = slot["region"]
    region = image[y1:y2, x1:x2]

    gray = cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)
    scaled = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    _, thresh = cv2.threshold(scaled, 150, 255, cv2.THRESH_BINARY)

    pil_img = Image.fromarray(thresh)
    text = clean_text(pytesseract.image_to_string(pil_img))
    print(f"Slot {slot['region']} -> {text!r}")

    for relic in neowRelics:
        readable = clean_text(relic["name"].replace("_", " "))
        if readable in text:
            return {
                "name": relic["name"],
                "extra_step": relic["extra_step"],
                "click_x": slot["click_x"],
                "click_y": slot["click_y"],
            }
    return None

def identify_ancientNeow(image):
    found = []
    for slot in RELIC_SLOTS:
        result = read_slot(image, slot)
        if result:
            found.append(result)
    print("Found:", found)
    return found

#def identify_ancientAct2(image):

#def identify_ancientAct3(image):

def do_extra_step(name):
    if name == "new_leaf":
        pyautogui.click(370, 300)
        time.sleep(.1)
        pyautogui.click(1830, 760)
        time.sleep(1)
    elif name == "precise_scissors":
        pyautogui.click(370, 300)
        time.sleep(.1)
        pyautogui.click(1830, 760)
        time.sleep(1)
    elif name == "precarious_shears":
        pyautogui.click(370, 700)
        time.sleep(.1)
        pyautogui.click(370, 300)
        time.sleep(.1)
        pyautogui.click(1830, 760)
        time.sleep(1)
    elif name == "pomander":
        pyautogui.click(370, 1000)
        time.sleep(.1)
        pyautogui.click(1830, 760)
        time.sleep(1)
    elif name == "lost_coffer":
        pyautogui.click(960, 400)
        time.sleep(.1)
        pyautogui.click(960, 400)
    elif name in ("hefty_tablet", "kaleidoscope", "lead_paperweight", "scroll_boxes", "neow's_bones"):
        return False  # TODO
    return True

def pickNeow(image):
    foundRelics = identify_ancientNeow(image)

    for relic in neowRelics:
        for found in foundRelics:
            if found["name"] == relic["name"]:
                pyautogui.click(found["click_x"], found["click_y"])
                time.sleep(.1)

                if found["extra_step"]:
                    print(f"{found['name']} has an extra step")
                    result = do_extra_step(found["name"])
                    if not result:
                        return found  # TODO - skip continue click

                time.sleep(1)
                pyautogui.click(920, 980)
                pyautogui.click(920, 980)
                pyautogui.scroll(15)
                return found

    return None

#Stike is at 370 300
#Confirm is at 1830 760