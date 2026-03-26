import sys
import cv2
import numpy as np
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QFileDialog, 
                             QComboBox, QSlider, QFrame, QMessageBox, QScrollArea, QSizePolicy)
from PyQt6.QtCore import Qt,  pyqtSignal
from PyQt6.QtGui import QPixmap, QImage, QIcon

from game_logic import GameEngine, FILTER_METADATA
import styling

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DIP Guessing Game")
        self.resize(1200, 800)
        self.game = GameEngine()
        self.current_preview = None
        self.last_image_path = None  # Store the last loaded image path
        
        # State for dynamic sliders
        self.slider_controls = {} 
        self.current_params = {}

        self.setup_ui()
        self.apply_styles()

    def apply_styles(self):
        self.setStyleSheet(styling.STYLESHEET)

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # --- Header ---
        header = QHBoxLayout()
        title = QLabel("🎮 DIP Guessing Game")
        title.setObjectName("HeaderTitle")
        header.addWidget(title)
        
        header.addStretch()
        
        self.btn_load = QPushButton("📂 Load Image")
        self.btn_load.clicked.connect(self.load_image)
        header.addWidget(self.btn_load)
        
        self.combo_difficulty = QComboBox()
        self.combo_difficulty.addItems(["2 Steps", "3 Steps", "4 Steps", "5 Steps"])
        self.combo_difficulty.setCurrentIndex(1) # Default 3
        header.addWidget(self.combo_difficulty)

        self.btn_reset = QPushButton("🔄 New Game")
        self.btn_reset.clicked.connect(self.reset_game)
        self.btn_reset.setEnabled(False)
        header.addWidget(self.btn_reset)
        
        main_layout.addLayout(header)

        # --- Game Status Bar ---
        self.lbl_status = QLabel("Please load an image to start.")
        self.lbl_status.setStyleSheet("font-size: 18px; color: #00d4ff; font-weight: bold; padding: 10px; background-color: #0f3460; border-radius: 8px; border: 2px solid #00d4ff;")
        main_layout.addWidget(self.lbl_status)

        # --- Image Area ---
        image_layout = QHBoxLayout()
        
        self.frame_orig = self.create_image_card("Original Image", "Start")
        self.lbl_orig = self.frame_orig.findChild(QLabel, "ImgLabel")
        
        self.frame_prev = self.create_image_card("Your Preview", "Current Attempt")
        self.lbl_prev = self.frame_prev.findChild(QLabel, "ImgLabel")
        
        self.frame_target = self.create_image_card("Target Image", "Goal")
        self.lbl_target = self.frame_target.findChild(QLabel, "ImgLabel")

        image_layout.addWidget(self.frame_orig)
        image_layout.addWidget(self.frame_prev)
        image_layout.addWidget(self.frame_target)
        
        main_layout.addLayout(image_layout, stretch=1)

        # --- Controls Area ---
        controls_frame = QFrame()
        controls_frame.setObjectName("ControlPanel")
        controls_layout = QHBoxLayout(controls_frame)

        # Left: Filter Selection
        selection_layout = QVBoxLayout()
        cat_label = QLabel("Select Category:")
        cat_label.setStyleSheet("color: #00d4ff; font-weight: bold; font-size: 14px;")
        selection_layout.addWidget(cat_label)
        self.combo_cat = QComboBox()
        self.combo_cat.currentTextChanged.connect(self.populate_filters)
        selection_layout.addWidget(self.combo_cat)
        
        filter_label = QLabel("Select Filter:")
        filter_label.setStyleSheet("color: #00d4ff; font-weight: bold; font-size: 14px;")
        selection_layout.addWidget(filter_label)
        self.combo_filter = QComboBox()
        self.combo_filter.currentTextChanged.connect(self.build_parameters_ui)
        selection_layout.addWidget(self.combo_filter)
        selection_layout.addStretch()
        
        controls_layout.addLayout(selection_layout, stretch=1)

        # Middle: Parameters (Dynamic)
        self.params_container = QWidget()
        self.params_layout = QVBoxLayout(self.params_container)
        controls_layout.addWidget(self.params_container, stretch=2)

        # Right: Actions
        action_layout = QVBoxLayout()
        self.btn_apply = QPushButton("✅ Apply Filter")
        self.btn_apply.setFixedHeight(40)
        self.btn_apply.clicked.connect(self.check_guess)
        self.btn_apply.setEnabled(False)
        
        self.btn_hint = QPushButton("💡 Hint / Skip")
        self.btn_hint.setObjectName("SecondaryButton")
        self.btn_hint.clicked.connect(self.show_hint)
        self.btn_hint.setEnabled(False)

        action_layout.addWidget(self.btn_apply)
        action_layout.addWidget(self.btn_hint)
        action_layout.addStretch()
        
        controls_layout.addLayout(action_layout, stretch=1)
        main_layout.addWidget(controls_frame)

        # Initialize Data
        self.populate_categories()

    def create_image_card(self, title_text, subtitle_text):
        frame = QFrame()
        frame.setObjectName("Card")
        layout = QVBoxLayout(frame)
        
        title = QLabel(title_text)
        title.setObjectName("CardTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        lbl_img = QLabel()
        lbl_img.setObjectName("ImgLabel")
        lbl_img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_img.setText(subtitle_text)
        lbl_img.setScaledContents(True)
        lbl_img.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Ignored)
        
        layout.addWidget(title)
        layout.addWidget(lbl_img, stretch=1)
        return frame

    # --- Logic ---

    def populate_categories(self):
        categories = sorted(list(set(m["category"] for m in FILTER_METADATA.values())))
        self.combo_cat.addItems(categories)
        self.populate_filters(categories[0])

    def populate_filters(self, category):
        self.combo_filter.blockSignals(True)
        self.combo_filter.clear()
        filters = [k for k, v in FILTER_METADATA.items() if v["category"] == category]
        if filters:
            self.combo_filter.addItems(filters)
            self.combo_filter.blockSignals(False)
            self.build_parameters_ui(filters[0])
        else:
            self.combo_filter.blockSignals(False)

    def build_parameters_ui(self, filter_name):
        # Clear previous params - properly delete widgets and layouts
        while self.params_layout.count():
            item = self.params_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                self.clear_layout(item.layout())
        
        self.slider_controls = {}
        self.current_params = {}
        
        if not filter_name or filter_name not in FILTER_METADATA: 
            return

        meta = FILTER_METADATA[filter_name]
        
        if not meta["params"]:
            lbl = QLabel("No parameters for this filter.")
            lbl.setStyleSheet("color: #00d4ff; font-size: 14px; font-style: italic;")
            self.params_layout.addWidget(lbl)
            self.current_params = {}
        else:
            for p_name, p_info in meta["params"].items():
                row = QHBoxLayout()
                lbl = QLabel(f"{p_name}:")
                lbl.setStyleSheet("color: #00d4ff; font-weight: bold; font-size: 13px;")
                val_lbl = QLabel(str(p_info["default"]))
                val_lbl.setStyleSheet("color: #00ffff; font-weight: bold; font-size: 13px; background-color: #1a1a2e; padding: 5px; border-radius: 4px; border: 1px solid #00d4ff;")
                val_lbl.setFixedWidth(50)
                
                slider = QSlider(Qt.Orientation.Horizontal)
                
                # Handling Float vs Int sliders logic
                is_float = isinstance(p_info["step"], float)
                factor = 100 if is_float else 1
                
                slider.setMinimum(int(p_info["min"] * factor))
                slider.setMaximum(int(p_info["max"] * factor))
                slider.setValue(int(p_info["default"] * factor))
                slider.setSingleStep(int(p_info["step"] * factor))
                
                # Block signals temporarily to avoid triggering updates during setup
                slider.blockSignals(True)
                
                # Connect signal
                # Use default arguments to capture loop variable
                slider.valueChanged.connect(lambda v, l=val_lbl, n=p_name, f=factor: 
                                            self.on_param_change(v, l, n, f))

                self.slider_controls[p_name] = slider
                self.current_params[p_name] = p_info["default"]
                
                row.addWidget(lbl)
                row.addWidget(slider)
                row.addWidget(val_lbl)
                self.params_layout.addLayout(row)
                
                # Unblock signals after setup
                slider.blockSignals(False)
        
        # Only update preview if we have an image loaded
        if self.game.original_image is not None:
            self.update_preview()
    
    def clear_layout(self, layout):
        """Helper method to properly clear a layout"""
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                self.clear_layout(item.layout())

    def on_param_change(self, value, label_widget, param_name, factor):
        try:
            real_value = value / factor
            if factor > 1:
                # Float parameter
                label_widget.setText(f"{real_value:.1f}")
                self.current_params[param_name] = real_value
            else:
                # Integer parameter
                int_value = int(real_value)
                label_widget.setText(str(int_value))
                self.current_params[param_name] = int_value
            
            # Only update preview if we have an image loaded
            if self.game.original_image is not None:
                self.update_preview()
        except Exception as e:
            print(f"Error in on_param_change: {e}")

    def load_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open Image", "", "Images (*.png *.jpg *.jpeg *.bmp)")
        if path:
            try:
                diff = int(self.combo_difficulty.currentText().split()[0])
                self.game.start_game(path, diff)
                self.last_image_path = path  # Store the path for reset
                self.update_game_state_ui()
                self.btn_reset.setEnabled(True)
                self.btn_apply.setEnabled(True)
                self.btn_hint.setEnabled(True)
            except Exception as e:
                QMessageBox.critical(self, "Error Loading Image", f"Could not load image:\n{str(e)}")

    def reset_game(self):
        """Reset the game with a new random pipeline using the same image"""
        if self.last_image_path and self.game.original_image is not None:
            try:
                diff = int(self.combo_difficulty.currentText().split()[0])
                
                # Check if the original file still exists
                import os
                if os.path.exists(self.last_image_path):
                    # Start new game with same image from original path
                    self.game.start_game(self.last_image_path, diff)
                else:
                    # If original file doesn't exist, save current image temporarily
                    temp_path = "temp_game_image.png"
                    current_image = self.game.original_image.copy()
                    cv2.imwrite(temp_path, cv2.cvtColor(current_image, cv2.COLOR_RGB2BGR))
                    self.game.start_game(temp_path, diff)
                    self.last_image_path = temp_path
                
                self.update_game_state_ui()
                QMessageBox.information(self, "New Game", "New puzzle generated with the same image!")
            except Exception as e:
                print(f"Error in reset_game: {e}")
                import traceback
                traceback.print_exc()
                QMessageBox.warning(self, "Reset Failed", "Please load a new image to start a new game.")
        else:
            QMessageBox.information(self, "No Image", "Please load an image first!")

    def update_game_state_ui(self):
        self.lbl_status.setText(f"Progress: Step {self.game.current_step + 1} / {self.game.difficulty}")
        
        # Update Input and Target displays
        input_img = self.game.get_current_input()
        target_img = self.game.get_target_for_step()
        
        self.set_pixmap(self.lbl_orig, input_img)
        self.set_pixmap(self.lbl_target, target_img)
        self.update_preview()

    def update_preview(self):
        if self.game.original_image is None: 
            return
        
        filter_name = self.combo_filter.currentText()
        if not filter_name or filter_name not in FILTER_METADATA: 
            return

        try:
            # Apply filter on current working image
            input_img = self.game.get_current_input()
            if input_img is None:
                return
                
            func = FILTER_METADATA[filter_name]["func"]
            
            # Make a copy to avoid modifying the original
            input_copy = input_img.copy()
            
            # Apply the filter with current parameters
            self.current_preview = func(input_copy, self.current_params if self.current_params else {})
            
            # Ensure preview is valid before displaying
            if self.current_preview is not None:
                self.set_pixmap(self.lbl_prev, self.current_preview)
        except Exception as e:
            print(f"Error in update_preview: {e}")
            import traceback
            traceback.print_exc()
            # Don't crash, just skip the update

    def set_pixmap(self, label, cv_img):
        try:
            # Ensure image is in correct format
            if cv_img is None:
                return
            
            # Make a copy to ensure data persists
            cv_img = cv_img.copy()
            
            # Handle grayscale images
            if len(cv_img.shape) == 2:
                cv_img = cv2.cvtColor(cv_img, cv2.COLOR_GRAY2RGB)
            
            h, w, ch = cv_img.shape
            
            # Ensure image is uint8
            if cv_img.dtype != np.uint8:
                cv_img = cv_img.astype(np.uint8)
            
            bytes_per_line = ch * w
            
            # Make sure data is contiguous
            cv_img = np.ascontiguousarray(cv_img)
            
            # Convert to QImage - copy the data to avoid memory issues
            q_img = QImage(cv_img.data, w, h, bytes_per_line, QImage.Format.Format_RGB888).copy()
            pixmap = QPixmap.fromImage(q_img)
            
            # Scale to fit label while keeping aspect ratio
            if label.width() > 0 and label.height() > 0:
                scaled_pixmap = pixmap.scaled(label.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                label.setPixmap(scaled_pixmap)
        except Exception as e:
            print(f"Error in set_pixmap: {e}")
            import traceback
            traceback.print_exc()

    def resizeEvent(self, event):
        # Don't update on every resize to avoid crashes
        # The images will scale automatically with the labels
        super().resizeEvent(event)

    def check_guess(self):
        if self.current_preview is None:
            QMessageBox.warning(self, "No Preview", "Please wait for the preview to load.")
            return
            
        filter_name = self.combo_filter.currentText()
        try:
            is_name, is_img = self.game.check_guess(filter_name, self.current_preview)
            
            if is_name and is_img:
                QMessageBox.information(self, "Correct!", f"Step {self.game.current_step + 1} Complete!")
                self.game.current_step += 1
                
                if self.game.current_step >= self.game.difficulty:
                    QMessageBox.information(self, "Winner!", "🏆 You have solved the pipeline!")
                    self.btn_apply.setEnabled(False)
                else:
                    self.update_game_state_ui()
            elif is_name:
                QMessageBox.warning(self, "Close!", "Correct Filter, but parameters are off. Adjust sliders!")
            else:
                QMessageBox.critical(self, "Wrong!", "Incorrect Filter.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An error occurred: {str(e)}")

    def show_hint(self):
        expected = self.game.pipeline[self.game.current_step]
        QMessageBox.information(self, "Hint", f"The answer is: {expected}\n(Skipping step)")
        self.game.current_step += 1
        if self.game.current_step >= self.game.difficulty:
             QMessageBox.information(self, "Winner!", "🏆 Pipeline finished (with hints).")
             self.btn_apply.setEnabled(False)
        else:
             self.update_game_state_ui()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())