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


    # LS2X3900K4 lost coff precarious shears winged boots, reads at wrong positions
    # 9DWTGLMDPS has new precarious booming reads at incorrect positions
    # 7S15ZJRT1L, has neow bones, not read properly
    # ME2YR7B4SP, has neow's bones not read properly
    # 6EJTP6PU2N has large capsule, not read positions correctly and only reads 2
    #2M1HR6CJY8 BUGGED SEED
    # prec, new, large
    # chooses new but everything is found at wrong location
    #Found: [{'name': 'new_leaf', 'x': 656, 'y': 1000, 'extra_step': True}, {'name': 'precise_scissors', 'x': 656, 'y': 806, 'extra_step': True}, {'name': 'large_capsule', 'x': 656, 'y': 1193, 'extra_step': False}]
    #new_leaf has an extra step - handle separately
    #{'name': 'new_leaf', 'x': 656, 'y': 1000, 'extra_step': True}