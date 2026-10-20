import cv2
import numpy as np
from readScreen import get_screen
from ancient import pickNeow
import time

once = True

while(once):
    time.sleep(1.5)
    img = get_screen()
    results = pickNeow(img)
    print(results)
    once = False


## LS2X3900K4