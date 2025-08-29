"""
Image Processing Module

Handles loading, preprocessing, and basic analysis of images for design
principle recognition.
"""

import cv2
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from typing import Dict, List, Tuple, Any


class ImageProcessor:
    """Handles image loading and preprocessing operations."""
    
    def __init__(self, verbose: bool = False):
        self.verbose = verbose
        self.original_image = None
        self.processed_image = None
        
    def load_and_preprocess(self, image_path: str) -> Dict[str, Any]:
        """
        Load and preprocess an image for analysis.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Dictionary containing processed image data and metadata
        """
        if self.verbose:
            print(f"Loading image: {image_path}")
            
        # Load image using OpenCV and PIL
        cv_image = cv2.imread(image_path)
        if cv_image is None:
            raise ValueError(f"Could not load image: {image_path}")
        
        pil_image = Image.open(image_path)
        
        # Convert BGR to RGB for OpenCV image
        cv_image_rgb = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
        
        # Store original
        self.original_image = cv_image_rgb
        
        # Get basic image properties
        height, width = cv_image_rgb.shape[:2]
        
        if self.verbose:
            print(f"Image dimensions: {width}x{height}")
        
        # Resize if too large (max 1920x1080)
        max_width, max_height = 1920, 1080
        if width > max_width or height > max_height:
            scale = min(max_width / width, max_height / height)
            new_width = int(width * scale)
            new_height = int(height * scale)
            cv_image_rgb = cv2.resize(cv_image_rgb, (new_width, new_height))
            if self.verbose:
                print(f"Resized image to: {new_width}x{new_height}")
        
        # Create processed data structure
        processed_data = {
            'original': self.original_image,
            'resized': cv_image_rgb,
            'dimensions': {'width': cv_image_rgb.shape[1], 'height': cv_image_rgb.shape[0]},
            'edges': self._detect_edges(cv_image_rgb),
            'contours': self._find_contours(cv_image_rgb),
            'dominant_colors': self._extract_dominant_colors(cv_image_rgb),
            'color_histogram': self._analyze_color_histogram(cv_image_rgb),
            'geometric_shapes': self._detect_geometric_shapes(cv_image_rgb),
        }
        
        self.processed_image = processed_data
        return processed_data
    
    def _detect_edges(self, image: np.ndarray) -> np.ndarray:
        """Detect edges in the image using Canny edge detection."""
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Apply Canny edge detection
        edges = cv2.Canny(blurred, 50, 150)
        
        if self.verbose:
            edge_density = np.sum(edges > 0) / (edges.shape[0] * edges.shape[1])
            print(f"Edge density: {edge_density:.3f}")
        
        return edges
    
    def _find_contours(self, image: np.ndarray) -> List[np.ndarray]:
        """Find contours in the image."""
        edges = self._detect_edges(image)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Filter contours by area (remove very small ones)
        min_area = 100
        filtered_contours = [c for c in contours if cv2.contourArea(c) > min_area]
        
        if self.verbose:
            print(f"Found {len(filtered_contours)} significant contours")
        
        return filtered_contours
    
    def _extract_dominant_colors(self, image: np.ndarray, n_colors: int = 5) -> List[Tuple[int, int, int]]:
        """Extract dominant colors using K-means clustering."""
        # Reshape image to be a list of pixels
        pixels = image.reshape(-1, 3)
        
        # Apply K-means clustering
        kmeans = KMeans(n_clusters=n_colors, random_state=42, n_init=10)
        kmeans.fit(pixels)
        
        # Get the dominant colors
        dominant_colors = kmeans.cluster_centers_.astype(int)
        
        # Get the labels for each pixel
        labels = kmeans.labels_
        
        # Count frequency of each color
        label_counts = np.bincount(labels)
        
        # Sort colors by frequency
        color_freq = list(zip(dominant_colors, label_counts))
        color_freq.sort(key=lambda x: x[1], reverse=True)
        
        colors = [tuple(color) for color, freq in color_freq]
        
        if self.verbose:
            print(f"Extracted {len(colors)} dominant colors")
        
        return colors
    
    def _analyze_color_histogram(self, image: np.ndarray) -> Dict[str, np.ndarray]:
        """Analyze color distribution using histograms."""
        # Calculate histograms for each color channel
        hist_r = cv2.calcHist([image], [0], None, [256], [0, 256])
        hist_g = cv2.calcHist([image], [1], None, [256], [0, 256])
        hist_b = cv2.calcHist([image], [2], None, [256], [0, 256])
        
        return {
            'red': hist_r.flatten(),
            'green': hist_g.flatten(),
            'blue': hist_b.flatten()
        }
    
    def _detect_geometric_shapes(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """Detect basic geometric shapes in the image."""
        contours = self._find_contours(image)
        shapes = []
        
        for contour in contours:
            # Approximate contour to reduce number of points
            epsilon = 0.02 * cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, epsilon, True)
            
            area = cv2.contourArea(contour)
            perimeter = cv2.arcLength(contour, True)
            
            if area < 500:  # Skip very small shapes
                continue
            
            # Determine shape based on number of vertices
            vertices = len(approx)
            
            shape_info = {
                'contour': contour,
                'area': area,
                'perimeter': perimeter,
                'vertices': vertices,
                'center': self._get_contour_center(contour),
                'bounding_rect': cv2.boundingRect(contour)
            }
            
            # Classify shape
            if vertices == 3:
                shape_info['type'] = 'triangle'
            elif vertices == 4:
                # Check if it's a rectangle or square
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = float(w) / h
                if 0.95 <= aspect_ratio <= 1.05:
                    shape_info['type'] = 'square'
                else:
                    shape_info['type'] = 'rectangle'
            elif vertices > 8:
                # Check if it's circular
                (x, y), radius = cv2.minEnclosingCircle(contour)
                circle_area = np.pi * radius * radius
                if abs(area - circle_area) / circle_area < 0.3:
                    shape_info['type'] = 'circle'
                else:
                    shape_info['type'] = 'polygon'
            else:
                shape_info['type'] = 'polygon'
            
            shapes.append(shape_info)
        
        if self.verbose:
            shape_types = [s['type'] for s in shapes]
            print(f"Detected shapes: {dict(zip(*np.unique(shape_types, return_counts=True)))}")
        
        return shapes
    
    def _get_contour_center(self, contour: np.ndarray) -> Tuple[int, int]:
        """Get the center point of a contour."""
        M = cv2.moments(contour)
        if M["m00"] != 0:
            cx = int(M["m10"] / M["m00"])
            cy = int(M["m01"] / M["m00"])
        else:
            cx, cy = 0, 0
        return (cx, cy)
    
    def visualize_analysis(self, save_path: str = None):
        """Create visualizations of the image analysis."""
        if self.processed_image is None:
            raise ValueError("No processed image available. Call load_and_preprocess first.")
        
        fig, axes = plt.subplots(2, 3, figsize=(15, 10))
        fig.suptitle('Image Analysis Visualization')
        
        # Original image
        axes[0, 0].imshow(self.processed_image['resized'])
        axes[0, 0].set_title('Original Image')
        axes[0, 0].axis('off')
        
        # Edges
        axes[0, 1].imshow(self.processed_image['edges'], cmap='gray')
        axes[0, 1].set_title('Edge Detection')
        axes[0, 1].axis('off')
        
        # Dominant colors
        colors = self.processed_image['dominant_colors']
        color_img = np.zeros((100, len(colors) * 100, 3), dtype=np.uint8)
        for i, color in enumerate(colors):
            color_img[:, i*100:(i+1)*100] = color
        axes[0, 2].imshow(color_img)
        axes[0, 2].set_title('Dominant Colors')
        axes[0, 2].axis('off')
        
        # Color histograms
        hist_data = self.processed_image['color_histogram']
        axes[1, 0].plot(hist_data['red'], color='red', alpha=0.7, label='Red')
        axes[1, 0].plot(hist_data['green'], color='green', alpha=0.7, label='Green')
        axes[1, 0].plot(hist_data['blue'], color='blue', alpha=0.7, label='Blue')
        axes[1, 0].set_title('Color Histograms')
        axes[1, 0].legend()
        
        # Shapes overlay
        shape_img = self.processed_image['resized'].copy()
        for shape in self.processed_image['geometric_shapes']:
            cv2.drawContours(shape_img, [shape['contour']], -1, (255, 0, 0), 2)
            center = shape['center']
            cv2.circle(shape_img, center, 5, (0, 255, 0), -1)
        
        axes[1, 1].imshow(shape_img)
        axes[1, 1].set_title('Detected Shapes')
        axes[1, 1].axis('off')
        
        # Remove empty subplot
        axes[1, 2].axis('off')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            if self.verbose:
                print(f"Visualization saved to: {save_path}")
        
        return fig
