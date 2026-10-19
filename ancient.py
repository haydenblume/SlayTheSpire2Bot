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

def identify_ancientNeow(image):
    x1, y1 = 450, 740
    x2, y2 = 1480, 1080
    region = image[y1:y2, x1:x2]

    # Preprocess to improve OCR accuracy
    gray = cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)
    scaled = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    _, thresh = cv2.threshold(scaled, 150, 255, cv2.THRESH_BINARY)

    pil_img = Image.fromarray(thresh)
    data = pytesseract.image_to_data(pil_img, output_type=pytesseract.Output.DICT)

    words = data['text']
    lefts = data['left']
    tops = data['top']

    found = []
    for relic in neowRelics:
        name = relic["name"]
        readable = name.replace("_", " ").replace("'", "").lower()
        readable_words = readable.split()

        for i in range(len(words) - len(readable_words) + 1):
            chunk = [words[i+j].lower().strip() for j in range(len(readable_words))]
            if chunk == readable_words:
                rx = lefts[i] + x1
                ry = tops[i] + y1
                found.append({
                    "name": name,
                    "x": rx,
                    "y": ry,
                    "extra_step": relic["extra_step"]
                })
                break

    print("Found:", found)
    return found

def pickNeow(image):
    foundRelics = identify_ancientNeow(image)
    for relic in neowRelics:
        for found in foundRelics:
            if found["name"] == relic["name"]:
                pyautogui.click(found["x"], found["y"])
                time.sleep(.1)
                if found["extra_step"]:
                    print(f"{found['name']} has an extra step - handle separately")
                    if found['name'] == "new_leaf":
                        pyautogui.click(370,300)
                        time.sleep(.1)
                        pyautogui.click(1830,760)
                        time.sleep(1)
                    if found['name'] == "hefty_tablet":
                        return found #TODO
                    if found['name'] == "kaleidoscope":
                        return found  # TODO
                    if found['name'] == "precise_scissors":
                        pyautogui.click(370,300)
                        time.sleep(.1)
                        pyautogui.click(1830,760)
                        time.sleep(1)
                    if found['name'] == "precarious_shears":
                        pyautogui.click(370,700)
                        time.sleep(.1)
                        pyautogui.click(370, 300)
                        time.sleep(.1)
                        pyautogui.click(1830, 760)
                        time.sleep(1)
                    if found['name'] == "lead_paperweight":
                        return found  # TODO
                    if found['name'] == "pomander":
                        pyautogui.click(370, 1000)
                        time.sleep(.1)
                        pyautogui.click(1830, 760)
                        time.sleep(1)
                    if found['name'] == "scroll_boxes":
                        return found  # TODO
                    if found['name'] == "neow's_talisman":
                        return found  # TODO
                    if found['name'] == "lost_coffer":
                        pyautogui.click(960, 400)
                        time.sleep(.1)
                        pyautogui.click(960, 400)
                time.sleep(1)
                pyautogui.click(920, 980)
                pyautogui.click(920, 980)
                pyautogui.scroll(15)
                return found
    return None

#def identify_ancientAct2(image):


#def identify_ancientAct3(image):





#Stike is at 370 300
#Confirm is at 1830 760