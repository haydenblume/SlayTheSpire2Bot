import cv2
import numpy as np


def load_node_templates():
    folder = os.path.join(BASE_DIR, "MapNodes")
    templates = {}
    node_names = ["ancient", "combat", "elite_combat", "question", "merchant", "treasure", "rest", "boss"]

    for name in node_names:
        for ext in [".png", ".jpg", ".JPG"]:
            path = os.path.join(folder, name + ext)
            if os.path.exists(path):
                img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
                if img is not None:
                    # FIX: Custom threshold for Elite to capture the thin skull lines
                    if name == "elite_combat":
                        _, binary_img = cv2.threshold(img, 120, 255, cv2.THRESH_BINARY_INV)
                    else:
                        _, binary_img = cv2.threshold(img, 150, 255, cv2.THRESH_BINARY_INV)
                    templates[name] = binary_img
                    break
    print(f"Loaded {len(templates)} templates.")
    return templates


def find_nodes(map_img):
    print("--- Starting Node Detection ---")
    templates = load_node_templates()
    nodes = []

    gray_map = cv2.cvtColor(map_img, cv2.COLOR_BGR2GRAY)

    node_thresholds = {
        "combat": 150, "merchant": 150, "question": 150,
        "rest": 150, "treasure": 110, "ancient": 150, "boss": 150,
        "elite_combat": 140  # 140 keeps the dark skull, hides the purple circle
    }

    for node_type, tmpl in templates.items():
        base_h, base_w = tmpl.shape
        thresh_val = node_thresholds.get(node_type, 150)

        # Generate the specific binary map for this node type
        _, binary_map = cv2.threshold(gray_map, thresh_val, 255, cv2.THRESH_BINARY_INV)

        # Using a single scale (1.0) is much more stable than multiple scales
        # If it misses nodes, we will just lower the threshold slightly.
        for scale in [0.95, 1.0, 1.05]:
            new_w = int(base_w * scale)
            new_h = int(base_h * scale)
            if new_h > binary_map.shape[0] or new_w > binary_map.shape[1]: continue

            resized_tmpl = cv2.resize(tmpl, (new_w, new_h), interpolation=cv2.INTER_AREA)
            result = cv2.matchTemplate(binary_map, resized_tmpl, cv2.TM_CCOEFF_NORMED)

            # Lowered to 0.58 to catch the oscillating nodes
            locations = np.where(result >= 0.58)

            for pt in zip(*locations[::-1]):
                cx = pt[0] + new_w // 2
                cy = pt[1] + new_h // 2
                if not any(abs(cx - n[0]) < 30 and abs(cy - n[1]) < 30 for n in nodes):
                    nodes.append((cx, cy, node_type))

    print(f"Found {len(nodes)} nodes total.")
    return nodes