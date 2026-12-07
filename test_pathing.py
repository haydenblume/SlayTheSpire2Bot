import cv2
import numpy as np
import pyautogui
import time
import os
import pathing
from readScreen import get_screen


def run_visual_test(screenshots, drag_distance):
    print("\nProcessing images...")

    final_map, graph, nodes = pathing.process_screenshots(screenshots, drag_distance)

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


def capture_map_screenshots(num_shots=6, drag_distance=360):
    screenshots = []

    print(f"Starting in 3 seconds... Please click on the Slay the Spire window!")
    time.sleep(3)

    for i in range(num_shots):
        print(f"Taking Screenshot {i + 1}/{num_shots}...")

        # Only take the screenshot if we are actively looping
        screenshots.append(get_screen())

        if i < num_shots - 1:
            print(f"Dragging to scroll up (drag_distance={drag_distance})...")
            start_y = 180
            end_y = min(start_y + drag_distance, 1050)

            # 1. Move to start position and drag down
            pyautogui.moveTo(960, start_y, duration=0)
            time.sleep(0.1)
            pyautogui.mouseDown()
            time.sleep(0.1)
            pyautogui.moveTo(960, end_y, duration=0.4)  # Slightly slower drag for the game to register
            time.sleep(0.1)
            pyautogui.mouseUp()

            # 2. THIS IS THE CRITICAL FIX
            # Leave the mouse exactly where it is (at the bottom). Do NOT move it.
            # Give the game a full second to process the mouseUp event and lock the map.
            time.sleep(1.0)

            # 3. Now, teleport the mouse back up for the next loop.
            # Because the map is already locked, this teleport won't trigger a backwards drag.
            pyautogui.moveTo(960, start_y, duration=0)
            time.sleep(0.5)

    return screenshots


if __name__ == "__main__":
    NUM_SCREENSHOTS = 6
    DRAG_DISTANCE = 360

    screenshots = capture_map_screenshots(NUM_SCREENSHOTS, DRAG_DISTANCE)

    if screenshots and all(img is not None for img in screenshots):
        run_visual_test(screenshots, DRAG_DISTANCE)
    else:
        print("Error: Failed to load screenshots.")