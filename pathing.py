import cv2
import numpy as np
import networkx as nx
import os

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
                    # Fast binary threshold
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
    # Same threshold as the templates
    _, binary_map = cv2.threshold(gray_map, 150, 255, cv2.THRESH_BINARY_INV)

    for node_type, tmpl in templates.items():
        base_h, base_w = tmpl.shape

        for scale in [0.8, 0.9, 1.0, 1.1, 1.2]:
            new_w = int(base_w * scale)
            new_h = int(base_h * scale)

            if new_h > binary_map.shape[0] or new_w > binary_map.shape[1]:
                continue

            resized_tmpl = cv2.resize(tmpl, (new_w, new_h), interpolation=cv2.INTER_AREA)

            # TM_CCOEFF_NORMED is incredibly fast on binary images
            result = cv2.matchTemplate(binary_map, resized_tmpl, cv2.TM_CCOEFF_NORMED)
            locations = np.where(result >= 0.65)

            for pt in zip(*locations[::-1]):
                cx = pt[0] + new_w // 2
                cy = pt[1] + new_h // 2

                # Fixed unpacking error here
                if not any(abs(cx - n[0]) < 30 and abs(cy - n[1]) < 30 for n in nodes):
                    nodes.append((cx, cy, node_type))

    print(f"Found {len(nodes)} nodes total.")
    return nodes


def has_edge(map_img, pt1, pt2):
    mask = np.zeros(map_img.shape[:2], dtype=np.uint8)
    cv2.line(mask, pt1, pt2, 255, 1)

    line_pixels = map_img[mask == 255]
    if len(line_pixels) == 0: return False

    gray_pixels = cv2.cvtColor(line_pixels.reshape(-1, 1, 3), cv2.COLOR_BGR2GRAY).flatten()

    # Dashed lines are dark (parchment is light)
    dark_pixel_count = np.sum(gray_pixels < 120)  # Tightened from 130 to 120
    dark_ratio = dark_pixel_count / len(gray_pixels)

    # Increased from 0.20 to 0.25.
    # A false line might hit 1 or 2 dark pixels. A real dashed line hits many.
    return dark_ratio > 0.25


def build_graph(map_img, nodes):
    import math
    G = nx.DiGraph()

    for i, (x, y, node_type) in enumerate(nodes):
        G.add_node(i, pos=(x, y), type=node_type)

    # Find the average distance between rows based on map height
    # A Slay the Spire map has 15 rows.
    if len(nodes) > 0:
        map_height = max(n[1] for n in nodes) - min(n[1] for n in nodes)
        row_height = map_height / 15.0
    else:
        row_height = 100

    for i, (x1, y1, type1) in enumerate(nodes):
        for j, (x2, y2, type2) in enumerate(nodes):
            if y2 < y1 - 20:  # Bottom to top

                # 1. CALCULATE DISTANCE AND ANGLE
                dx = abs(x2 - x1)
                dy = y1 - y2
                distance = math.hypot(dx, dy)

                # 2. STRICT DISTANCE LIMIT
                # A node can ONLY connect to an adjacent row.
                # Allow a 50% margin of error for imperfect stitching.
                if dy > (row_height * 1.5):
                    continue

                # 3. STRICT ANGLE LIMIT
                # Paths in StS generally don't angle more than 60 degrees.
                angle = math.degrees(math.atan2(dx, dy))
                if angle > 60:
                    continue

                # 4. EDGE CHECK
                if has_edge(map_img, (x1, y1), (x2, y2)):
                    G.add_edge(i, j)

    return G


def process_screenshots(screenshot_list, drag_distance=360):
    cropped_maps = [get_map(img) for img in screenshot_list]
    final_map = stitch_maps_bottom_to_top(cropped_maps, drag_distance)
    nodes = find_nodes(final_map)
    graph = build_graph(final_map, nodes)
    print(f"Detected {len(nodes)} nodes and {graph.number_of_edges()} edges.")
    return final_map, graph, nodes


def draw_graph(image, graph):
    vis = image.copy()

    # Draw edges
    for u, v in graph.edges():
        pt1 = graph.nodes[u]['pos']
        pt2 = graph.nodes[v]['pos']
        cv2.line(vis, pt1, pt2, (0, 255, 0), 2)

    # Draw nodes
    for i, data in graph.nodes(data=True):
        pt = data['pos']
        node_type = data.get('type', 'unknown')

        color = (0, 0, 255)  # Default Red
        if node_type == "elite_combat":
            color = (255, 0, 255)  # Purple
        elif node_type == "treasure":
            color = (255, 255, 0)  # Cyan
        elif node_type == "merchant":
            color = (0, 255, 0)  # Green
        elif node_type == "rest":
            color = (0, 0, 255)  # Red

        cv2.circle(vis, pt, 8, color, -1)
        cv2.putText(vis, node_type[:3], (pt[0] + 10, pt[1]), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
    return vis