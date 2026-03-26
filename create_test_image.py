import cv2
import numpy as np

# Create a simple test image with various features
img = np.zeros((400, 400, 3), dtype=np.uint8)

# Add some shapes
cv2.rectangle(img, (50, 50), (150, 150), (255, 0, 0), -1)  # Blue square
cv2.circle(img, (300, 100), 50, (0, 255, 0), -1)  # Green circle
cv2.rectangle(img, (100, 250), (300, 350), (0, 0, 255), -1)  # Red rectangle

# Add some text
cv2.putText(img, 'TEST', (150, 200), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

# Save the image
cv2.imwrite('test_image.png', img)
print("Test image created: test_image.png")
