import cv2
import numpy as np
import networkx as nx

# Crop region to isolate the map from the rest of the UI (x1, y1, x2, y2)
# Adjust these based on your exact resolution (these are for 1920x1080)
MAP_CROP = (350, 80, 1520, 1080)
EDGE_DARK_PIXEL_THRESHOLD = 5  # Number of dark pixels to consider a line present

def get_map(image):       ## Crops the map region from the full screenshot
    x1, y1, x2, y2 = MAP_CROP
    return image[y1:y2, x1:x2]


def stitch_maps_bottom_to_top(images):  ## Takes a list of cropped map images and stitches them vertically
    if not images:
        return None

    final_map = images[0]

    for next_img in images[1:]:
        # Look at the TOP 400 pixels of our current map
        search_height = min(400, len(final_map))
        search_area = final_map[:search_height, :]

        gray_search = cv2.cvtColor(search_area, cv2.COLOR_BGR2GRAY)
        gray_next = cv2.cvtColor(next_img, cv2.COLOR_BGR2GRAY)

        # Take a strip from the BOTTOM of the next image (since it's higher up)
        strip_y_start = len(gray_next) - 150  # Bottom 150 pixels
        strip_height = 100
        strip = gray_next[strip_y_start:strip_y_start + strip_height, :]

        # Find where this bottom strip matches in the top of our current map
        result = cv2.matchTemplate(gray_search, strip, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

        if max_val > 0.6:  # Confidence threshold for match
            # y_offset_in_search is where the bottom of next_img aligns with the top of final_map
            y_offset_in_search = max_loc[1]

            # Calculate how much of next_img is NOT overlapping final_map
            # (This is how much taller our new canvas needs to be)
            non_overlapping_height = strip_y_start - y_offset_in_search

            if non_overlapping_height > 0:
                # Create new canvas
                new_height = len(final_map) + non_overlapping_height
                stitched = np.zeros((new_height, final_map.shape[1], 3), dtype=np.uint8)

                # Paste the new top part
                stitched[0:non_overlapping_height, :] = next_img[:non_overlapping_height, :]

                # Paste the old map below it
                stitched[non_overlapping_height:, :] = final_map
                final_map = stitched
            else:
                # Fallback if overlap calculation goes weird (e.g., no scroll happened)
                final_map = np.vstack((next_img, final_map))
        else:
            print("Warning: Could not find overlap. Stacking directly.")
            final_map = np.vstack((next_img, final_map))

    return final_map

def find_nodes(map_img):   ## Finds node centers using contour detection.
    gray = cv2.cvtColor(map_img, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 120, 255, cv2.THRESH_BINARY_INV)

    kernel = np.ones((3, 3), np.uint8)
    thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)

    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    nodes = []
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if 150 < area < 1000:
            x, y, w, h = cv2.boundingRect(cnt)
            if 0.8 < w / h < 1.2:  # Check aspect ratio
                center_x = x + w // 2
                center_y = y + h // 2

                if not any(abs(center_x - n[0]) < 30 and abs(center_y - n[1]) < 30 for n in nodes):
                    nodes.append((center_x, center_y))

    return nodes

def has_edge(map_img, pt1, pt2):    ## Checks if a dashed line exists between two nodes.

    mask = np.zeros(map_img.shape[:2], dtype=np.uint8)
    cv2.line(mask, pt1, pt2, 255, 1)

    line_pixels = map_img[mask == 255]
    if len(line_pixels) == 0:
        return False

    gray_pixels = cv2.cvtColor(line_pixels.reshape(-1, 1, 3), cv2.COLOR_BGR2GRAY).flatten()
    dark_pixel_count = np.sum(gray_pixels < 100)

    return dark_pixel_count > EDGE_DARK_PIXEL_THRESHOLD

def build_graph(map_img, nodes):  ## Creates a NetworkX directed graph connecting nodes bottom to top.
    G = nx.DiGraph()

    for i, (x, y) in enumerate(nodes):
        G.add_node(i, pos=(x, y))

    for i, (x1, y1) in enumerate(nodes):
        for j, (x2, y2) in enumerate(nodes):
            # Since we are going bottom to top, node B must have a SMALLER Y coordinate
            if y2 < y1 - 20:  # -20 buffer to avoid same-row
                if abs(x2 - x1) < 300:
                    if has_edge(map_img, (x1, y1), (x2, y2)):
                        # Add edge from bottom node (i) to top node (j)
                        G.add_edge(i, j)

    return G

def process_screenshots(screenshot_list):    ## Pass in a list of raw screenshots ordered BOTTOM to TOP.
    cropped_maps = [get_map(img) for img in screenshot_list]

    # Use the bottom-to-top stitcher
    final_map = stitch_maps_bottom_to_top(cropped_maps)

    nodes = find_nodes(final_map)
    graph = build_graph(final_map, nodes)

    print(f"Detected {len(nodes)} nodes and {graph.number_of_edges()} edges.")

    return final_map, graph, nodes

def draw_graph(image, graph):   ## Draws the detected nodes and edges on the image so you can visually verify.
    vis = image.copy()

    # Draw edges (Green)
    for u, v in graph.edges():
        pt1 = graph.nodes[u]['pos']
        pt2 = graph.nodes[v]['pos']
        cv2.line(vis, pt1, pt2, (0, 255, 0), 2)

        # Draw nodes (Red)
    for i, data in graph.nodes(data=True):
        pt = data['pos']
        cv2.circle(vis, pt, 10, (0, 0, 255), -1)

    return vis