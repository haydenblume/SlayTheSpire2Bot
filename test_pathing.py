import cv2
import numpy as np
import pyautogui
import time
import os
import pathing
from readScreen import get_screen


def run_visual_test(screenshots):
    print("\nProcessing images...")

    # 1. Run the pathing logic
    final_map, graph, nodes = pathing.process_screenshots(screenshots)

    if final_map is None:
        print("Error: Could not process images. Stitching failed.")
        return

    # 2. Save the raw stitched image (no annotations)
    stitched_path = "debug_stitched_map.png"
    cv2.imwrite(stitched_path, final_map)
    print(f"Saved raw stitched map to: {os.path.abspath(stitched_path)}")

    # 3. Generate the annotated graph image
    graph_vis = pathing.draw_graph(final_map, graph)

    # Save the annotated image
    graph_path = "debug_graph_annotated.png"
    cv2.imwrite(graph_path, graph_vis)
    print(f"Saved annotated graph to: {os.path.abspath(graph_path)}")

    # 4. Print the graph structure to the console
    print("\n--- Graph Structure ---")
    print(f"Total Nodes: {len(nodes)}")
    print(f"Total Edges: {graph.number_of_edges()}")

    for node_id, data in graph.nodes(data=True):
        x, y = data['pos']
        # Find which nodes this node connects TO (since it's a directed graph going up)
        outgoing = list(graph.successors(node_id))
        print(f"Node {node_id:02d} at ({x:4d}, {y:4d}) connects up to -> {outgoing}")


def capture_map_screenshots(num_shots=3, scroll_amount=5):
    """
    Automates taking screenshots while scrolling up the map.
    """
    screenshots = []

    print(f"Starting in 3 seconds... Please click on the Slay the Spire window!")
    time.sleep(3)

    # Move mouse to the center of the screen to ensure scroll wheel affects the game
    screen_width, screen_height = pyautogui.size()
    pyautogui.moveTo(screen_width // 2, screen_height // 2)
    time.sleep(0.5)

    for i in range(num_shots):
        print(f"Taking Screenshot {i + 1}/{num_shots}...")
        screenshots.append(get_screen())

        # If it's not the last screenshot, scroll up
        if i < num_shots - 1:
            print(f"Scrolling up ({scroll_amount} clicks)...")
            pyautogui.scroll(scroll_amount)
            time.sleep(0.8)  # Wait for the map scroll animation to finish

    return screenshots


if __name__ == "__main__":
    # --- SETTINGS ---
    # How many screenshots to take. 3 or 4 is usually enough to cover the map.
    NUM_SCREENSHOTS = 3

    # How much to scroll up between shots.
    # If nodes are cut in half in the stitched image, lower this number (e.g., 3).
    # If there are huge gaps between rows in the stitched image, raise this number (e.g., 7).
    SCROLL_AMOUNT = 5

    # 1. Capture the images
    # (If you just want to test with saved images instead of live capture,
    # comment out this line and uncomment the cv2.imread lines below)

    screenshots = capture_map_screenshots(NUM_SCREENSHOTS, SCROLL_AMOUNT)

    # screenshots = [
    #     cv2.imread("shot1.png"),
    #     cv2.imread("shot2.png"),
    #     cv2.imread("shot3.png")
    # ]

    # 2. Run the test
    if screenshots and all(img is not None for img in screenshots):
        run_visual_test(screenshots)
    else:
        print("Error: Failed to load screenshots. Make sure the game is open and the images exist.")