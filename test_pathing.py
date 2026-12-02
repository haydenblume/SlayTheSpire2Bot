import cv2
import numpy as np
import pyautogui
import time
import os
import pathing
from readScreen import get_screen


def run_visual_test(screenshots):
    print("\nProcessing images...")

    final_map, graph, nodes = pathing.process_screenshots(screenshots)

    if final_map is None:
        print("Error: Could not process images. Stitching failed.")
        return

    stitched_path = "debug_stitched_map.png"
    cv2.imwrite(stitched_path, final_map)
    print(f"Saved raw stitched map to: {os.path.abspath(stitched_path)}")

    graph_vis = pathing.draw_graph(final_map, graph)

    graph_path = "debug_graph_annotated.png"
    cv2.imwrite(graph_path, graph_vis)
    print(f"Saved annotated graph to: {os.path.abspath(graph_path)}")

    print("\n--- Graph Structure ---")
    print(f"Total Nodes: {len(nodes)}")
    print(f"Total Edges: {graph.number_of_edges()}")

    for node_id, data in graph.nodes(data=True):
        x, y = data['pos']
        outgoing = list(graph.successors(node_id))
        print(f"Node {node_id:02d} at ({x:4d}, {y:4d}) connects up to -> {outgoing}")


def capture_map_screenshots(num_shots=3, drag_distance=360):
    """
    Automates taking screenshots while dragging to scroll up the map.
    drag_distance: how many pixels to drag down each time (higher = scrolls map more)
    """
    screenshots = []

    print(f"Starting in 3 seconds... Please click on the Slay the Spire window!")
    time.sleep(3)

    pyautogui.moveTo(960, 540)
    time.sleep(0.5)

    for i in range(num_shots):
        print(f"Taking Screenshot {i + 1}/{num_shots}...")
        screenshots.append(get_screen())

        if i < num_shots - 1:
            print(f"Dragging to scroll up (drag_distance={drag_distance})...")
            start_y = 180
            end_y = min(start_y + drag_distance, 1050)  # clamp so we don't go off screen
            pyautogui.mouseDown(960, start_y)
            time.sleep(0.1)
            pyautogui.moveTo(960, end_y, duration=0.3)
            pyautogui.mouseUp()
            time.sleep(0.8)

    return screenshots


if __name__ == "__main__":
    # --- SETTINGS ---
    NUM_SCREENSHOTS = 6

    # How far to drag down between shots (pixels).
    # More = scrolls the map further up between screenshots.
    # Try 360 to start, increase if there are gaps, decrease if nodes get cut off.
    DRAG_DISTANCE = 360

    screenshots = capture_map_screenshots(NUM_SCREENSHOTS, DRAG_DISTANCE)

    # screenshots = [
    #     cv2.imread("shot1.png"),
    #     cv2.imread("shot2.png"),
    #     cv2.imread("shot3.png")
    # ]

    if screenshots and all(img is not None for img in screenshots):
        run_visual_test(screenshots)
    else:
        print("Error: Failed to load screenshots.")