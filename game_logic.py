import numpy as np
import cv2
import random

class ImageProcessor:
    @staticmethod
    def to_gray(img):
        if len(img.shape) == 3:
            return cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        return img

    @staticmethod
    def to_rgb(img):
        if len(img.shape) == 2:
            return cv2.cvtColor(img, cv2.COLOR_GRAY2RGB)
        return img

    @staticmethod
    def normalize(img):
        img = img.astype(float)
        img -= img.min()
        if img.max() != 0:
            img /= img.max()
        return (img * 255).astype(np.uint8)

    # --- Filters ---
    @staticmethod
    def negative(img, params=None):
        return 255 - img

    @staticmethod
    def log_transform(img, params=None):
        c = params.get('c', 1.0) if params else 1.0
        img_f = img.astype(float)
        return ImageProcessor.normalize(c * np.log1p(img_f))

    @staticmethod
    def gamma_correction(img, params=None):
        gamma = params.get('gamma', 0.6) if params else 0.6
        c = params.get('c', 1.0) if params else 1.0
        img_f = img.astype(float) / 255.0
        return ImageProcessor.normalize(c * (img_f ** gamma))

    @staticmethod
    def contrast_stretch(img, params=None):
        low_p = params.get('low_percentile', 2) if params else 2
        high_p = params.get('high_percentile', 98) if params else 98
        out = np.zeros_like(img)
        channels = 1 if len(img.shape) == 2 else 3
        
        if channels == 1:
            lo = np.percentile(img, low_p)
            hi = np.percentile(img, high_p)
            out = np.clip((img - lo) * 255 / (hi - lo + 1e-5), 0, 255)
        else:
            for c in range(3):
                lo = np.percentile(img[:,:,c], low_p)
                hi = np.percentile(img[:,:,c], high_p)
                out[:,:,c] = np.clip((img[:,:,c]-lo)*255/(hi-lo+1e-5), 0, 255)
        return out.astype(np.uint8)

    @staticmethod
    def threshold(img, params=None):
        thresh_value = params.get('threshold', 127) if params else 127
        g = ImageProcessor.to_gray(img)
        _, th = cv2.threshold(g, thresh_value, 255, cv2.THRESH_BINARY)
        return ImageProcessor.to_rgb(th)

    @staticmethod
    def gaussian_blur(img, params=None):
        k = int(params.get('kernel_size', 5)) if params else 5
        sigma = params.get('sigma', 1.0) if params else 1.0
        # Ensure kernel size is odd and at least 1
        if k % 2 == 0: k += 1
        if k < 1: k = 1
        return cv2.GaussianBlur(img, (k, k), sigma)


    @staticmethod
    def sobel(img, params=None):
        g = ImageProcessor.to_gray(img)
        dx = cv2.Sobel(g, cv2.CV_64F, 1, 0, ksize=3)
        dy = cv2.Sobel(g, cv2.CV_64F, 0, 1, ksize=3)
        return ImageProcessor.to_rgb(ImageProcessor.normalize(np.sqrt(dx*dx + dy*dy)))

    @staticmethod
    def laplacian(img, params=None):
        g = ImageProcessor.to_gray(img)
        lap = cv2.Laplacian(g, cv2.CV_64F)
        return ImageProcessor.to_rgb(ImageProcessor.normalize(np.abs(lap)))

# Metadata Definition
FILTER_METADATA = {
    "Negative": {"func": ImageProcessor.negative, "category": "Point Ops", "params": {}},
    "Log Transform": {"func": ImageProcessor.log_transform, "category": "Point Ops", 
                      "params": {"c": {"min": 0.1, "max": 3.0, "default": 1.0, "step": 0.1}}},
    "Gamma Correction": {"func": ImageProcessor.gamma_correction, "category": "Point Ops",
                         "params": {"gamma": {"min": 0.1, "max": 3.0, "default": 0.6, "step": 0.1},
                                    "c": {"min": 0.1, "max": 3.0, "default": 1.0, "step": 0.1}}},
    "Contrast Stretch": {"func": ImageProcessor.contrast_stretch, "category": "Point Ops",
                         "params": {"low_percentile": {"min": 0, "max": 10, "default": 2, "step": 1},
                                    "high_percentile": {"min": 90, "max": 100, "default": 98, "step": 1}}},
    "Threshold": {"func": ImageProcessor.threshold, "category": "Point Ops",
                  "params": {"threshold": {"min": 0, "max": 255, "default": 127, "step": 1}}},
    "Gaussian Blur": {"func": ImageProcessor.gaussian_blur, "category": "Smoothing",
                      "params": {"kernel_size": {"min": 3, "max": 15, "default": 5, "step": 2},
                                 "sigma": {"min": 0.1, "max": 5.0, "default": 1.0, "step": 0.1}}},
    "Sobel Edge": {"func": ImageProcessor.sobel, "category": "Edge Detection", "params": {}},
    "Laplacian": {"func": ImageProcessor.laplacian, "category": "Edge Detection", "params": {}}
}

class GameEngine:
    def __init__(self):
        self.original_image = None
        self.pipeline = []
        self.pipeline_params = []
        self.intermediates = []
        self.current_step = 0
        self.difficulty = 3
    
    def start_game(self, image_path, difficulty):
        try:
            self.difficulty = difficulty
            img = cv2.imread(image_path)
            if img is None:
                raise ValueError(f"Could not load image from {image_path}")
            self.original_image = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            
            # Generate Pipeline
            all_filters = list(FILTER_METADATA.keys())
            self.pipeline = random.sample(all_filters, min(difficulty, len(all_filters)))
            self.pipeline_params = []
            self.intermediates = []
            
            temp = self.original_image.copy()
            
            for filter_name in self.pipeline:
                meta = FILTER_METADATA[filter_name]
                params = {}
                for pname, pinfo in meta["params"].items():
                    params[pname] = pinfo["default"]
                
                self.pipeline_params.append(params)
                temp = meta["func"](temp, params)
                # Ensure temp is RGB
                if len(temp.shape) == 2:
                    temp = cv2.cvtColor(temp, cv2.COLOR_GRAY2RGB)
                self.intermediates.append(temp)
                
            self.current_step = 0
        except Exception as e:
            print(f"Error in start_game: {e}")
            raise

    def get_current_input(self):
        try:
            if self.current_step == 0:
                return self.original_image.copy() if self.original_image is not None else None
            if self.current_step - 1 < len(self.intermediates):
                return self.intermediates[self.current_step - 1].copy()
            return None
        except Exception as e:
            print(f"Error in get_current_input: {e}")
            return None

    def get_target_for_step(self):
        try:
            if self.current_step < len(self.intermediates):
                return self.intermediates[self.current_step].copy()
            return None
        except Exception as e:
            print(f"Error in get_target_for_step: {e}")
            return None

    def check_guess(self, filter_name, result_image):
        try:
            expected_filter = self.pipeline[self.current_step]
            expected_image = self.intermediates[self.current_step]
            
            is_name_correct = (filter_name == expected_filter)
            
            # Ensure both images are in the same format
            if len(result_image.shape) == 2:
                result_image = cv2.cvtColor(result_image, cv2.COLOR_GRAY2RGB)
            if len(expected_image.shape) == 2:
                expected_image = cv2.cvtColor(expected_image, cv2.COLOR_GRAY2RGB)
            
            # Simple MSE check for image similarity
            err = np.sum((result_image.astype("float") - expected_image.astype("float")) ** 2)
            err /= float(result_image.shape[0] * result_image.shape[1])
            
            is_image_correct = err < 50  # Tolerance threshold
            
            return is_name_correct, is_image_correct
        except Exception as e:
            print(f"Error in check_guess: {e}")
            return False, False