"""
Comprehensive test suite for DIP Guessing Game
"""
import cv2
import numpy as np
from game_logic import FILTER_METADATA, GameEngine, ImageProcessor

print("=" * 60)
print("DIP GUESSING GAME - COMPREHENSIVE TEST SUITE")
print("=" * 60)

# Test 1: Create test image
print("\n[TEST 1] Creating test image...")
try:
    test_img = np.random.randint(0, 255, (200, 200, 3), dtype=np.uint8)
    cv2.imwrite('test_random.png', test_img)
    print("✓ Test image created successfully")
except Exception as e:
    print(f"✗ Failed to create test image: {e}")

# Test 2: Test all filters
print("\n[TEST 2] Testing all filters...")
success_count = 0
fail_count = 0

for filter_name, meta in FILTER_METADATA.items():
    try:
        func = meta["func"]
        params = {}
        for p_name, p_info in meta["params"].items():
            params[p_name] = p_info["default"]
        
        result = func(test_img.copy(), params)
        
        # Validate result
        assert result is not None, "Result is None"
        assert isinstance(result, np.ndarray), "Result is not numpy array"
        assert result.shape[0] > 0 and result.shape[1] > 0, "Invalid shape"
        
        print(f"  ✓ {filter_name:20s} - OK (shape: {result.shape}, dtype: {result.dtype})")
        success_count += 1
    except Exception as e:
        print(f"  ✗ {filter_name:20s} - FAILED: {e}")
        fail_count += 1

print(f"\nFilter Tests: {success_count} passed, {fail_count} failed")

# Test 3: Test GameEngine
print("\n[TEST 3] Testing GameEngine...")
try:
    engine = GameEngine()
    engine.start_game('test_random.png', 3)
    
    assert engine.original_image is not None, "Original image not loaded"
    assert len(engine.pipeline) == 3, "Pipeline length incorrect"
    assert len(engine.intermediates) == 3, "Intermediates length incorrect"
    
    # Test get methods
    input_img = engine.get_current_input()
    target_img = engine.get_target_for_step()
    
    assert input_img is not None, "get_current_input failed"
    assert target_img is not None, "get_target_for_step failed"
    
    print("  ✓ GameEngine initialization - OK")
    print(f"  ✓ Pipeline: {engine.pipeline}")
    print("  ✓ get_current_input - OK")
    print("  ✓ get_target_for_step - OK")
    
    # Test check_guess
    is_name, is_img = engine.check_guess(engine.pipeline[0], target_img)
    print(f"  ✓ check_guess - OK (name: {is_name}, img: {is_img})")
    
except Exception as e:
    print(f"  ✗ GameEngine test failed: {e}")
    import traceback
    traceback.print_exc()

# Test 4: Test image conversions
print("\n[TEST 4] Testing image conversions...")
try:
    # Test grayscale conversion
    gray = ImageProcessor.to_gray(test_img)
    assert len(gray.shape) == 2, "to_gray failed"
    print("  ✓ to_gray - OK")
    
    # Test RGB conversion
    rgb = ImageProcessor.to_rgb(gray)
    assert len(rgb.shape) == 3, "to_rgb failed"
    print("  ✓ to_rgb - OK")
    
    # Test normalize
    normalized = ImageProcessor.normalize(test_img.astype(float))
    assert normalized.dtype == np.uint8, "normalize dtype incorrect"
    print("  ✓ normalize - OK")
    
except Exception as e:
    print(f"  ✗ Image conversion test failed: {e}")

# Test 5: Test parameter ranges
print("\n[TEST 5] Testing parameter edge cases...")
edge_case_count = 0
for filter_name, meta in FILTER_METADATA.items():
    if not meta["params"]:
        continue
    
    try:
        func = meta["func"]
        
        # Test with min values
        params_min = {p: info["min"] for p, info in meta["params"].items()}
        result_min = func(test_img.copy(), params_min)
        
        # Test with max values
        params_max = {p: info["max"] for p, info in meta["params"].items()}
        result_max = func(test_img.copy(), params_max)
        
        print(f"  ✓ {filter_name:20s} - Edge cases OK")
        edge_case_count += 1
    except Exception as e:
        print(f"  ✗ {filter_name:20s} - Edge case failed: {e}")

print(f"\nEdge Case Tests: {edge_case_count} passed")

print("\n" + "=" * 60)
print("ALL TESTS COMPLETED!")
print("=" * 60)
print("\nYou can now run: python main.py")
print("And load 'test_random.png' or 'test_image.png' to play!")
