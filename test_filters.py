"""
Quick test to verify all filters work without crashing
"""
import cv2
import numpy as np
from game_logic import FILTER_METADATA

# Create a simple test image
test_img = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)

print("Testing all filters...")
for filter_name, meta in FILTER_METADATA.items():
    try:
        func = meta["func"]
        params = {}
        for p_name, p_info in meta["params"].items():
            params[p_name] = p_info["default"]
        
        result = func(test_img, params)
        print(f"✓ {filter_name}: OK (shape: {result.shape})")
    except Exception as e:
        print(f"✗ {filter_name}: FAILED - {e}")

print("\nAll tests completed!")
