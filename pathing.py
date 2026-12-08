import cv2
import numpy as np
import networkx as nx
import os
import math

MAP_CROP = (350, 80, 1520, 1080)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def get_map(image):
    x1, y1, x2, y2 = MAP_CROP
    return image[y1:y2, x1:x2]


def stitch_maps_bottom_to_top(images, drag_distance=360):
    if not images: return None
    if len(images) == 1: return images[0]

    img_height = images[0].shape[0]
    total_height = img_height + (len(images) - 1) * drag_distance
    width = images[0].shape[1]
    canvas = np.zeros((total_height, width, 3), dtype=np.uint8)

    for i, img in enumerate(images):
        y_start = (len(images) - 1 - i) * drag_distance

        if i > 0:
            blend_height = 5
            canvas[y_start:y_start + blend_height, :] = cv2.addWeighted(
                canvas[y_start:y_start + blend_height, :], 0.5,
                img[:blend_height, :], 0.5, 0
            )
            canvas[y_start + blend_height:y_start + img_height, :] = img[blend_height:, :]
        else:
            canvas[y_start:y_start + img_height, :] = img

    return canvas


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
                    thresh = 110 if name in ["elite_combat", "treasure"] else 150
                    _, binary_img = cv2.threshold(img, thresh, 255, cv2.THRESH_BINARY_INV)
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
        "elite_combat": 110
    }

    for node_type, tmpl in templates.items():
        base_h, base_w = tmpl.shape
        thresh_val = node_thresholds.get(node_type, 150)

        _, binary_map = cv2.threshold(gray_map, thresh_val, 255, cv2.THRESH_BINARY_INV)

        for scale in [0.85, 0.9, 0.95, 1.0, 1.05, 1.1, 1.15, 1.2, 1.25, 1.3, 1.35]:
            new_w = int(base_w * scale)
            new_h = int(base_h * scale)
            if new_h > binary_map.shape[0] or new_w > binary_map.shape[1]:
                continue

            resized_tmpl = cv2.resize(tmpl, (new_w, new_h), interpolation=cv2.INTER_AREA)
            result = cv2.matchTemplate(binary_map, resized_tmpl, cv2.TM_CCOEFF_NORMED)
            locations = np.where(result >= 0.58)

            for pt in zip(*locations[::-1]):
                cx = pt[0] + new_w // 2
                cy = pt[1] + new_h // 2

                if not any(abs(cx - n[0]) < 35 and abs(cy - n[1]) < 35 for n in nodes):
                    nodes.append((cx, cy, node_type))

    print(f"Found {len(nodes)} nodes total.")
    return nodes


def has_edge(map_img, pt1, pt2):
    mask = np.zeros(map_img.shape[:2], dtype=np.uint8)
    cv2.line(mask, pt1, pt2, 255, 3)

    line_pixels = map_img[mask == 255]
    if len(line_pixels) < 40: return False

    gray = cv2.cvtColor(line_pixels.reshape(-1, 1, 3), cv2.COLOR_BGR2GRAY).flatten()

    if len(gray) > 40:
        gray = gray[20:-20]
    else:
        return False

    segs = np.array_split(gray, 5)

    if np.sum(segs[0] < 125) < 2: return False
    if np.sum(segs[4] < 125) < 2: return False

    mid_hits = 0
    for seg in segs[1:4]:
        if np.sum(seg < 125) >= 2:
            mid_hits += 1

    if mid_hits < 2: return False

    return True


def build_graph(map_img, nodes):
    G = nx.DiGraph()

    for i, (x, y, node_type) in enumerate(nodes):
        G.add_node(i, pos=(x, y), type=node_type)

    boss_nodes = [n for n in nodes if n[2] == "boss"]
    neow_nodes = [n for n in nodes if n[2] == "ancient"]
    grid_nodes = [n for n in nodes if n[2] not in ["boss", "ancient"]]

    if not grid_nodes:
        return G

    grid_nodes.sort(key=lambda n: n[1], reverse=True) # Sort bot to top

    rows = []
    current_row = [nodes.index(grid_nodes[0])]  # Group into rows

    for i in range(1, len(grid_nodes)):
        curr = grid_nodes[i]
        prev = grid_nodes[i - 1]
        gap = prev[1] - curr[1]

        if gap > 45:
            rows.append(current_row)
            current_row = [nodes.index(curr)]
        else:
            current_row.append(nodes.index(curr))
    rows.append(current_row)

    # Connect Row N to Row N+1
    for row_idx in range(len(rows) - 1):
        bottom_row = rows[row_idx]
        top_row = rows[row_idx + 1]

        for i in bottom_row:
            x1, y1, type1 = nodes[i]
            for j in top_row:
                x2, y2, type2 = nodes[j]

                if y2 < y1 - 10:
                    dx = abs(x2 - x1)
                    dy = y1 - y2

                    angle = math.degrees(math.atan2(dx, dy)) # Angle Check
                    if angle > 60:
                        continue

                    if dx > 350: # Distance Check
                        continue

                    if has_edge(map_img, (x1, y1), (x2, y2)): # Pixel Check
                        G.add_edge(i, j)

    # Connect Neow to Row 0
    if neow_nodes and rows:
        neow_id = nodes.index(neow_nodes[0])
        for j in rows[0]:
            G.add_edge(neow_id, j)

    # Connect Boss to Row 14
    if boss_nodes and rows:
        boss_id = nodes.index(boss_nodes[0])
        for j in rows[-1]:
            G.add_edge(j, boss_id)

    return G

def process_screenshots(screenshot_list, drag_distance=360):
    cropped_maps = [get_map(img) for img in screenshot_list]
    final_map = stitch_maps_bottom_to_top(cropped_maps, drag_distance)
    nodes = find_nodes(final_map)

    # Hardcode Boss at the top center
    map_h, map_w = final_map.shape[:2]
    center_x = map_w // 2
    nodes.append((center_x, 30, "boss"))

    graph = build_graph(final_map, nodes)

    print(f"Detected {len(nodes)} nodes and {graph.number_of_edges()} edges.")
    return final_map, graph, nodes


def draw_graph(image, graph):
    vis = image.copy()

    for u, v in graph.edges():
        pt1 = graph.nodes[u]['pos']
        pt2 = graph.nodes[v]['pos']
        cv2.line(vis, pt1, pt2, (0, 255, 0), 2)

    for i, data in graph.nodes(data=True):
        pt = data['pos']
        node_type = data.get('type', 'unknown')

        color = (0, 0, 255)
        if node_type == "elite_combat":
            color = (255, 0, 255)
        elif node_type == "treasure":
            color = (255, 255, 0)
        elif node_type == "merchant":
            color = (0, 255, 0)
        elif node_type == "rest":
            color = (0, 0, 255)

        cv2.circle(vis, pt, 8, color, -1)
        cv2.putText(vis, node_type[:3], (pt[0] + 10, pt[1]), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
    return vis