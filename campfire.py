import cv2
import numpy as np
# rgb(104, 106, 124)
# Format is [[[B, G, R]]]
elite_bgr = np.uint8([[[ 104, 106, 124 ]]])
hsv_elite = cv2.cvtColor(elite_bgr, cv2.COLOR_BGR2HSV)
print("Elite HSV:", hsv_elite)