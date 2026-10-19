import mss
import numpy as np
import cv2

# Monitor 1: {'left': 1920, 'top': 0, 'width': 1920, 'height': 1080, 'is_primary': False, 'name': 'Generic PnP Monitor', 'unique_id':

def get_screen():
    with mss.mss() as sct:
        screen = sct.grab(sct.monitors[2])
        img = np.array(screen)
        img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
        return img




#import pyautogui
#import time

#while True:
#    x, y = pyautogui.position()
#    print(f"X: {x}, Y: {y}")
#    time.sleep(0.5)

    #HP is 160 10 to 280 60
    #Gold is 370 10 to 425 60
    #Potions Floor Boss Icon is 490 5 to 1350 5
    #Map is at 1700 30
    #Map Path is at 330 80 to 1530 1080
    #Deck is at 1785 30
    #Ancient Rewards are 450 750 to 1460 1050
    # Proceed is at 900 975
    #Energy Draw pile Hand Turn num Discard pile at 0 800 to 1920 800
    #Draw button at 50 1000
    #End Turn Button at 1715 875
    #Discard button at 1870 1015
    #Player with powers buffs debuffs at 350 480 to 760 810
    #Enemy with powers buffs debuffs at 820 200 to 1920 850
    #Card rewards at 450 410 to 1450 1000
    #Card 1 at 600 600
    #Card 2 at 960 600
    #Card 3 at 1320 600
    #Skip at 960 900
    #Loot! at 730 340 to 1190 820
    #Top reward in loot at 960 420
    #Event details is 850 100 to 1920 1080
    #Shopkeeper at 1330 650
    #Proceed at 1720 820
    #Shop contents at 310 210 to 1640 960