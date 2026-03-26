# DIP Guessing Game - Technical Documentation

## Table of Contents
1. [System Overview](#system-overview)
2. [Architecture](#architecture)
3. [Module Documentation](#module-documentation)
4. [Filter Implementations](#filter-implementations)
5. [Game Logic](#game-logic)
6. [User Interface](#user-interface)
7. [Data Flow](#data-flow)
8. [Error Handling](#error-handling)
9. [Testing](#testing)
10. [Deployment](#deployment)

---

## 1. System Overview

### Purpose
An interactive educational game designed to teach Digital Image Processing (DIP) concepts through hands-on practice with real image filters.

### Key Features
- 8 image processing filters across 3 categories
- Real-time preview of filter effects
- Progressive difficulty (2-5 steps)
- Parameter adjustment with visual feedback
- Step-by-step validation system

### Technology Stack
- **Language**: Python 3.x
- **GUI Framework**: PyQt6
- **Image Processing**: OpenCV (cv2)
- **Numerical Computing**: NumPy
- **Platform**: Cross-platform (Windows, macOS, Linux)

---

## 2. Architecture

### High-Level Architecture
```
┌─────────────────────────────────────────┐
│         User Interface Layer            │
│            (main.py)                    │
│  - PyQt6 Widgets                        │
│  - Event Handlers                       │
│  - UI Updates                           │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│         Game Logic Layer                │
│         (game_logic.py)                 │
│  - GameEngine                           │
│  - ImageProcessor                       │
│  - Filter Metadata                      │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│         Styling Layer                   │
│         (styling.py)                    │
│  - QSS Stylesheets                      │
│  - Theme Definitions                    │
└─────────────────────────────────────────┘
```

### Design Patterns Used
1. **Singleton Pattern**: GameEngine instance
2. **Strategy Pattern**: Filter implementations
3. **Observer Pattern**: Signal-slot mechanism (PyQt6)
4. **Factory Pattern**: Dynamic UI generation
5. **Metadata-Driven Design**: Filter configuration

---

## 3. Module Documentation

### 3.1 main.py

#### Class: MainWindow
**Purpose**: Main application window and UI controller

**Attributes**:
```python
self.game: GameEngine              # Game state manager
self.current_preview: np.ndarray   # Current preview image
self.last_image_path: str          # Path to loaded image
self.slider_controls: dict         # Parameter sliders
self.current_params: dict          # Current parameter values
```

**Key Methods**:

##### `__init__(self)`
Initializes the main window and sets up UI components.

##### `setup_ui(self)`
Creates and arranges all UI widgets:
- Header with controls
- Image display area
- Filter selection panel
- Parameter adjustment area

##### `populate_categories(self)`
Populates category dropdown from filter metadata.

##### `populate_filters(self, category: str)`
Populates filter dropdown based on selected category.

##### `build_parameters_ui(self, filter_name: str)`
Dynamically generates parameter sliders based on filter metadata.
- Clears previous widgets
- Creates sliders with appropriate ranges
- Connects signals for real-time updates

##### `on_param_change(self, value, label_widget, param_name, factor)`
Handles parameter slider changes:
- Updates parameter value
- Updates label display
- Triggers preview update

##### `update_preview(self)`
Applies selected filter with current parameters to generate preview.

##### `load_image(self)`
Opens file dialog and loads selected image:
- Validates image file
- Initializes game with selected difficulty
- Updates UI state

##### `reset_game(self)`
Generates new puzzle with same image:
- Reuses stored image path
- Creates new random pipeline
- Resets game state

##### `check_guess(self)`
Validates user's filter selection and parameters:
- Compares filter name
- Compares image output (MSE)
- Provides feedback
- Advances game state if correct

##### `set_pixmap(self, label, cv_img)`
Converts OpenCV image to QPixmap and displays:
- Handles grayscale conversion
- Ensures data contiguity
- Scales to fit label
- Maintains aspect ratio

---

### 3.2 game_logic.py

#### Class: ImageProcessor
**Purpose**: Static methods for image processing operations

**Methods**:

##### `to_gray(img) -> np.ndarray`
Converts RGB image to grayscale.
```python
if len(img.shape) == 3:
    return cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
return img
```

##### `to_rgb(img) -> np.ndarray`
Converts grayscale image to RGB.
```python
if len(img.shape) == 2:
    return cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
return img
```

##### `normalize(img) -> np.ndarray`
Normalizes image to 0-255 range.
```python
img = img.astype(float)
img -= img.min()
if img.max() != 0:
    img /= img.max()
return (img * 255).astype(np.uint8)
```

##### Filter Methods
See [Filter Implementations](#filter-implementations) section.

---

#### Class: GameEngine
**Purpose**: Manages game state and progression

**Attributes**:
```python
self.original_image: np.ndarray    # Original loaded image
self.pipeline: List[str]           # Sequence of filter names
self.pipeline_params: List[dict]   # Parameters for each filter
self.intermediates: List[np.ndarray] # Output after each step
self.current_step: int             # Current step index
self.difficulty: int               # Number of steps (2-5)
```

**Methods**:

##### `start_game(self, image_path: str, difficulty: int)`
Initializes new game:
1. Loads image from path
2. Randomly selects N filters
3. Applies filters sequentially
4. Stores intermediate results

##### `get_current_input(self) -> np.ndarray`
Returns input image for current step:
- Step 0: Original image
- Step N: Output from step N-1

##### `get_target_for_step(self) -> np.ndarray`
Returns target output for current step.

##### `check_guess(self, filter_name: str, result_image: np.ndarray) -> Tuple[bool, bool]`
Validates user's guess:
- Checks filter name match
- Calculates MSE between images
- Returns (name_correct, image_correct)

---

### 3.3 styling.py

#### STYLESHEET
QSS (Qt Style Sheets) defining application appearance:

**Color Scheme**:
- Background: `#1a1a2e` to `#16213e` (gradient)
- Accent: `#00d4ff` (cyan)
- Text: `#e0e0e0` (light gray)
- Cards: `#0f3460` (dark blue)

**Styled Components**:
- QMainWindow: Gradient background
- QPushButton: Gradient with hover effects
- QComboBox: Custom dropdown styling
- QSlider: Custom handle and groove
- QLabel: Various text styles
- QFrame: Card-style containers

---

## 4. Filter Implementations

### 4.1 Point Operations

#### Negative
**Formula**: `output = 255 - input`

**Purpose**: Inverts image intensities

**Parameters**: None

**Implementation**:
```python
@staticmethod
def negative(img, params=None):
    return 255 - img
```

---

#### Log Transform
**Formula**: `output = c * log(1 + input)`

**Purpose**: Enhances dark regions, compresses bright regions

**Parameters**:
- `c`: Scaling constant (0.1 - 3.0, default: 1.0)

**Implementation**:
```python
@staticmethod
def log_transform(img, params=None):
    c = params.get('c', 1.0) if params else 1.0
    img_f = img.astype(float)
    return ImageProcessor.normalize(c * np.log1p(img_f))
```

---

#### Gamma Correction
**Formula**: `output = c * (input / 255)^gamma * 255`

**Purpose**: Adjusts brightness non-linearly

**Parameters**:
- `gamma`: Power value (0.1 - 3.0, default: 0.6)
- `c`: Scaling constant (0.1 - 3.0, default: 1.0)

**Implementation**:
```python
@staticmethod
def gamma_correction(img, params=None):
    gamma = params.get('gamma', 0.6) if params else 0.6
    c = params.get('c', 1.0) if params else 1.0
    img_f = img.astype(float) / 255.0
    return ImageProcessor.normalize(c * (img_f ** gamma))
```

---

#### Contrast Stretch
**Formula**: `output = (input - low) * 255 / (high - low)`

**Purpose**: Expands intensity range for better contrast

**Parameters**:
- `low_percentile`: Lower cutoff (0 - 10, default: 2)
- `high_percentile`: Upper cutoff (90 - 100, default: 98)

**Implementation**:
```python
@staticmethod
def contrast_stretch(img, params=None):
    low_p = params.get('low_percentile', 2) if params else 2
    high_p = params.get('high_percentile', 98) if params else 98
    
    # Process each channel
    for c in range(3):
        lo = np.percentile(img[:,:,c], low_p)
        hi = np.percentile(img[:,:,c], high_p)
        out[:,:,c] = np.clip((img[:,:,c]-lo)*255/(hi-lo+1e-5), 0, 255)
    
    return out.astype(np.uint8)
```

---

#### Threshold
**Formula**: `output = 255 if input > threshold else 0`

**Purpose**: Converts to binary image

**Parameters**:
- `threshold`: Cutoff value (0 - 255, default: 127)

**Implementation**:
```python
@staticmethod
def threshold(img, params=None):
    thresh_value = params.get('threshold', 127) if params else 127
    g = ImageProcessor.to_gray(img)
    _, th = cv2.threshold(g, thresh_value, 255, cv2.THRESH_BINARY)
    return ImageProcessor.to_rgb(th)
```

---

### 4.2 Spatial Filtering

#### Gaussian Blur
**Formula**: Convolution with Gaussian kernel

**Purpose**: Smoothing and noise reduction

**Parameters**:
- `kernel_size`: Kernel dimension (3 - 15, odd, default: 5)
- `sigma`: Standard deviation (0.1 - 5.0, default: 1.0)

**Implementation**:
```python
@staticmethod
def gaussian_blur(img, params=None):
    k = int(params.get('kernel_size', 5)) if params else 5
    sigma = params.get('sigma', 1.0) if params else 1.0
    if k % 2 == 0: k += 1  # Ensure odd
    if k < 1: k = 1
    return cv2.GaussianBlur(img, (k, k), sigma)
```

---

### 4.3 Edge Detection

#### Sobel Edge
**Formula**: `magnitude = sqrt(Gx^2 + Gy^2)`

**Purpose**: Detects edges using gradient

**Parameters**: None

**Implementation**:
```python
@staticmethod
def sobel(img, params=None):
    g = ImageProcessor.to_gray(img)
    dx = cv2.Sobel(g, cv2.CV_64F, 1, 0, ksize=3)
    dy = cv2.Sobel(g, cv2.CV_64F, 0, 1, ksize=3)
    return ImageProcessor.to_rgb(
        ImageProcessor.normalize(np.sqrt(dx*dx + dy*dy))
    )
```

---

#### Laplacian
**Formula**: Second-order derivative

**Purpose**: Detects edges and fine details

**Parameters**: None

**Implementation**:
```python
@staticmethod
def laplacian(img, params=None):
    g = ImageProcessor.to_gray(img)
    lap = cv2.Laplacian(g, cv2.CV_64F)
    return ImageProcessor.to_rgb(
        ImageProcessor.normalize(np.abs(lap))
    )
```

---

## 5. Game Logic

### Game Flow

```
START
  │
  ├─> Load Image
  │     │
  │     ├─> Generate Random Pipeline
  │     │     │
  │     │     └─> Apply Filters Sequentially
  │     │           │
  │     │           └─> Store Intermediates
  │     │
  │     └─> Display First Challenge
  │
  ├─> User Selects Filter & Parameters
  │     │
  │     └─> Real-time Preview Updates
  │
  ├─> User Submits Guess
  │     │
  │     ├─> Validate Filter Name
  │     │
  │     ├─> Validate Image Output (MSE)
  │     │
  │     └─> Provide Feedback
  │           │
  │           ├─> Correct: Advance to Next Step
  │           ├─> Wrong Filter: Try Again
  │           └─> Wrong Parameters: Adjust Sliders
  │
  ├─> Repeat Until All Steps Complete
  │
  └─> Victory / New Game
```

### Validation Algorithm

```python
def check_guess(filter_name, result_image):
    # Step 1: Check filter name
    is_name_correct = (filter_name == expected_filter)
    
    # Step 2: Calculate MSE
    err = sum((result - expected)^2) / (width * height)
    
    # Step 3: Check if within tolerance
    is_image_correct = (err < 50)
    
    return (is_name_correct, is_image_correct)
```

**MSE Threshold**: 50
- Allows minor parameter variations
- Strict enough to ensure correct effect
- Determined empirically through testing

---

## 6. User Interface

### Layout Structure

```
┌─────────────────────────────────────────────────────────┐
│  Header: [Load] [Difficulty ▼] [New Game]              │
├─────────────────────────────────────────────────────────┤
│  Status: Progress: Step 1 / 3                           │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │  Original   │  │   Preview   │  │   Target    │    │
│  │   Image     │  │    Image    │  │   Image     │    │
│  │             │  │             │  │             │    │
│  └─────────────┘  └─────────────┘  └─────────────┘    │
├─────────────────────────────────────────────────────────┤
│  ┌──────────────┬──────────────────┬──────────────┐   │
│  │  Category ▼  │  Parameter: [▬▬▬▬○▬] Value      │   │
│  │  Filter   ▼  │  Parameter: [▬▬○▬▬▬] Value      │   │
│  │              │                                  │   │
│  │              │  [✅ Apply] [💡 Hint]           │   │
│  └──────────────┴──────────────────┴──────────────┘   │
└─────────────────────────────────────────────────────────┘
```

### Widget Hierarchy

```
QMainWindow
└── QWidget (central)
    └── QVBoxLayout (main)
        ├── QHBoxLayout (header)
        │   ├── QLabel (title)
        │   ├── QPushButton (load)
        │   ├── QComboBox (difficulty)
        │   └── QPushButton (reset)
        ├── QLabel (status)
        ├── QHBoxLayout (images)
        │   ├── QFrame (card) → QLabel (image)
        │   ├── QFrame (card) → QLabel (image)
        │   └── QFrame (card) → QLabel (image)
        └── QFrame (controls)
            └── QHBoxLayout
                ├── QVBoxLayout (selection)
                │   ├── QComboBox (category)
                │   └── QComboBox (filter)
                ├── QVBoxLayout (parameters)
                │   └── [Dynamic sliders]
                └── QVBoxLayout (actions)
                    ├── QPushButton (apply)
                    └── QPushButton (hint)
```

---

## 7. Data Flow

### Image Processing Pipeline

```
User Loads Image
      │
      ▼
cv2.imread() → BGR Image
      │
      ▼
cv2.cvtColor() → RGB Image
      │
      ▼
Store as original_image
      │
      ▼
For each filter in pipeline:
      │
      ├─> Apply filter with default params
      │
      ├─> Convert to RGB if needed
      │
      └─> Store in intermediates[]
      │
      ▼
Display first challenge
```

### Preview Update Flow

```
User Adjusts Slider
      │
      ▼
on_param_change()
      │
      ├─> Update current_params{}
      │
      └─> Call update_preview()
            │
            ▼
      Get current input image
            │
            ▼
      Apply selected filter
            │
            ▼
      Convert to QImage
            │
            ▼
      Scale and display
```

### Validation Flow

```
User Clicks "Apply Filter"
      │
      ▼
check_guess()
      │
      ├─> Compare filter names
      │     │
      │     ├─> Match? Continue
      │     └─> No match? Return "Wrong Filter"
      │
      ├─> Calculate MSE
      │     │
      │     └─> MSE = Σ(preview - target)² / pixels
      │
      ├─> Check threshold
      │     │
      │     ├─> MSE < 50? Image matches
      │     └─> MSE >= 50? Parameters wrong
      │
      └─> Return (name_match, image_match)
            │
            ▼
      Update game state
```

---

## 8. Error Handling

### Error Handling Strategy

#### 1. Try-Catch Blocks
All critical operations wrapped in try-catch:
```python
try:
    # Critical operation
    result = process_image(img)
except Exception as e:
    print(f"Error: {e}")
    traceback.print_exc()
    # Graceful degradation
```

#### 2. Null Checks
Before accessing data:
```python
if self.game.original_image is None:
    return
if cv_img is None:
    return
```

#### 3. Validation
Input validation before processing:
```python
if not filter_name or filter_name not in FILTER_METADATA:
    return
if k % 2 == 0: k += 1  # Ensure odd kernel
if k < 1: k = 1  # Ensure positive
```

#### 4. User Feedback
Informative error messages:
```python
QMessageBox.critical(
    self, 
    "Error Loading Image", 
    f"Could not load image:\n{str(e)}"
)
```

### Common Error Scenarios

| Error | Cause | Handling |
|-------|-------|----------|
| Image load failure | Invalid file path | Show error dialog, allow retry |
| Filter crash | Invalid parameters | Catch exception, skip update |
| Memory error | Large image | Copy data, use contiguous arrays |
| UI crash | Widget deletion | Use deleteLater(), block signals |
| Preview failure | Invalid image data | Print error, don't update display |

---

## 9. Testing

### Test Coverage

#### Unit Tests (test_filters.py)
- All 8 filters tested individually
- Default parameters verified
- Output shape and dtype validated
- 100% filter success rate

#### Integration Tests (run_tests.py)
- GameEngine initialization
- Pipeline generation
- Image loading
- Step progression
- Guess validation
- Image conversions

#### Manual Testing
- UI interactions
- Filter switching
- Parameter adjustments
- Window resizing
- Error scenarios

### Test Results

```
Filter Tests: 8/8 passed (100%)
GameEngine Tests: 5/5 passed (100%)
Image Conversion Tests: 3/3 passed (100%)
Edge Case Tests: 5/5 passed (100%)
```

---

## 10. Deployment

### Requirements

**Python Version**: 3.8+

**Dependencies**:
```
PyQt6>=6.4.0
opencv-python>=4.8.0
numpy>=1.24.0
```

### Installation

```bash
# Install dependencies
pip install PyQt6 opencv-python numpy

# Run application
python main.py
```

### File Structure

```
dip_guessing_game/
├── main.py                    # Main application
├── game_logic.py              # Game engine and filters
├── styling.py                 # UI styling
├── create_test_image.py       # Test image generator
├── test_filters.py            # Filter unit tests
├── run_tests.py               # Comprehensive tests
├── PRESENTATION_SCRIPT.md     # Presentation guide
├── TECHNICAL_DOCUMENTATION.md # This file
├── FIXES_APPLIED.md           # Bug fixes log
└── test_image.png             # Sample image
```

### Platform-Specific Notes

**Windows**:
- No special requirements
- Tested on Windows 10/11

**macOS**:
- May require Python from python.org (not system Python)
- Tested on macOS 12+

**Linux**:
- May need additional Qt dependencies
- Install: `sudo apt-get install python3-pyqt6`

---

## Appendix A: Filter Metadata Structure

```python
FILTER_METADATA = {
    "FilterName": {
        "func": callable,           # Filter function
        "category": str,            # Category name
        "params": {                 # Parameter definitions
            "param_name": {
                "min": float,       # Minimum value
                "max": float,       # Maximum value
                "default": float,   # Default value
                "step": float       # Step size
            }
        }
    }
}
```

## Appendix B: Performance Metrics

| Operation | Time (ms) | Notes |
|-----------|-----------|-------|
| Image Load | 50-200 | Depends on size |
| Filter Application | 10-100 | Depends on filter |
| Preview Update | 20-50 | Includes display |
| UI Interaction | <10 | Immediate response |
| Validation | 10-30 | MSE calculation |

## Appendix C: Future Enhancements

See PRESENTATION_SCRIPT.md Slide 14 for detailed future enhancements.

---

**Document Version**: 1.0  
**Last Updated**: December 2024  
**Author**: [Your Name]  
**Contact**: [Your Email]
