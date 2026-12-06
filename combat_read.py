import cv2
import numpy as np
import time
import os
from readScreen import get_screen

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HAND_REGION = (0, 850, 1920, 230)


def load_card_templates():
    folder = os.path.join(BASE_DIR, "silent_cards")
    templates = {}
    if not os.path.exists(folder): return templates
    for filename in os.listdir(folder):
        if filename.endswith((".png", ".jpg", ".JPG")):
            name = os.path.splitext(filename)[0]
            img = cv2.imread(os.path.join(folder, filename), cv2.IMREAD_GRAYSCALE)
            if img is not None: templates[name] = img
    print(f"Loaded {len(templates)} card templates.")
    return templates


def read_hand_cards(image):
    x, y, w, h = HAND_REGION
    hand_roi = image[y:y + h, x:x + w]
    gray_hand = cv2.cvtColor(hand_roi, cv2.COLOR_BGR2GRAY)

    templates = load_card_templates()
    cards = []
    if not templates: return cards

    orb = cv2.ORB_create(nfeatures=3000)
    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)

    kp_hand, des_hand = orb.detectAndCompute(gray_hand, None)
    if des_hand is None: return cards

    debug_img = image.copy()

    for card_name, template in templates.items():
        kp_tmpl, des_tmpl = orb.detectAndCompute(template, None)
        if des_tmpl is None: continue

        matches = bf.match(des_tmpl, des_hand)
        matches = sorted(matches, key=lambda x: x.distance)

        good_matches = [m for m in matches if m.distance < 60]
        points = np.float32([kp_hand[m.trainIdx].pt for m in good_matches])

        clusters = []
        for pt in points:
            found_cluster = False
            for cluster in clusters:
                if abs(cluster[0][0] - pt[0]) < 100:
                    cluster.append(pt)
                    found_cluster = True
                    break
            if not found_cluster:
                clusters.append([pt])

        for cluster in clusters:
            # Lowered threshold to 40 to catch the squished edge cards
            if len(cluster) >= 40:
                cluster_pts = np.array(cluster)
                cx = x + int(np.mean(cluster_pts[:, 0]))
                cy = y + int(np.mean(cluster_pts[:, 1]))

                if cx > 1600:
                    continue

                # --- GHOST FILTER ---
                # If we already found a card within 110 pixels (X or Y), this is a ghost duplicate.
                # 110 is big enough to catch the glow trails, but small enough to keep distinct cards.
                is_ghost = False
                for c in cards:
                    if abs(cx - c['x']) < 110 and abs(cy - c['y']) < 110:
                        is_ghost = True
                        # If this new ghost is somehow a STRONGER match than the real card, update it
                        if len(cluster) > c['score']:
                            c['name'] = card_name
                            c['score'] = len(cluster)
                            c['x'] = cx
                            c['y'] = cy
                        break

                if not is_ghost:
                    cards.append({
                        "name": card_name,
                        "x": cx,
                        "y": cy,
                        "score": len(cluster)
                    })

    cards.sort(key=lambda c: c["x"])

    for i, card in enumerate(cards):
        cv2.circle(debug_img, (card['x'], card['y']), 15, (0, 255, 0), 3)
        cv2.putText(debug_img, f"{i + 1}: {card['name']}", (card['x'] - 50, card['y'] - 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

    cv2.rectangle(debug_img, (x, y), (x + w, y + h), (255, 0, 0), 2)
    cv2.imwrite("debug_hand_scan.png", debug_img)

    return cards


if __name__ == "__main__":
    print("Starting in 3 seconds. Click on Slay the Spire!")
    time.sleep(3)

    screen = get_screen()
    cards = read_hand_cards(screen)

    if not cards:
        print("No cards found. Check debug_hand_scan.png")
    else:
        print(f"\n--- Found {len(cards)} Cards (Left to Right) ---")
        for i, card in enumerate(cards):
            print(f"[{i + 1}] {card['name']} (Keypoint Matches: {card['score']})")
            print(f"    Click at: ({card['x']}, {card['y']})")