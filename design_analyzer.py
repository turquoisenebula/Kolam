"""
Design Analysis Module

Analyzes images to detect fundamental design principles including balance,
contrast, alignment, repetition, proximity, and color harmony.
"""

import numpy as np
import cv2
from typing import Dict, List, Tuple, Any
import math
from collections import Counter
from scipy.spatial.distance import euclidean
from scipy import stats


class DesignAnalyzer:
    """Analyzes design principles in processed image data."""
    
    def __init__(self, verbose: bool = False):
        self.verbose = verbose
    
    def analyze(self, processed_image: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze design principles in the processed image.
        
        Args:
            processed_image: Processed image data from ImageProcessor
            
        Returns:
            Dictionary containing analysis of various design principles
        """
        if self.verbose:
            print("Analyzing design principles...")
        
        analysis = {
            'balance': self._analyze_balance(processed_image),
            'contrast': self._analyze_contrast(processed_image),
            'alignment': self._analyze_alignment(processed_image),
            'repetition': self._analyze_repetition(processed_image),
            'proximity': self._analyze_proximity(processed_image),
            'color_harmony': self._analyze_color_harmony(processed_image),
            'composition': self._analyze_composition(processed_image),
            'typography': self._analyze_typography(processed_image),
            'white_space': self._analyze_white_space(processed_image),
            'hierarchy': self._analyze_hierarchy(processed_image)
        }
        
        return analysis
    
    def _analyze_balance(self, processed_image: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze visual balance in the image."""
        shapes = processed_image['geometric_shapes']
        width = processed_image['dimensions']['width']
        height = processed_image['dimensions']['height']
        
        # Calculate center of mass for all shapes
        total_mass = 0
        weighted_x = 0
        weighted_y = 0
        
        for shape in shapes:
            area = shape['area']
            center_x, center_y = shape['center']
            
            total_mass += area
            weighted_x += center_x * area
            weighted_y += center_y * area
        
        if total_mass > 0:
            center_of_mass_x = weighted_x / total_mass
            center_of_mass_y = weighted_y / total_mass
        else:
            center_of_mass_x = width / 2
            center_of_mass_y = height / 2
        
        # Calculate deviation from center
        center_x = width / 2
        center_y = height / 2
        
        horizontal_balance = 1 - abs(center_of_mass_x - center_x) / center_x
        vertical_balance = 1 - abs(center_of_mass_y - center_y) / center_y
        
        # Analyze symmetry
        symmetry_score = self._calculate_symmetry(processed_image)
        
        balance_type = "asymmetric"
        if horizontal_balance > 0.8 and vertical_balance > 0.8:
            balance_type = "symmetric"
        elif symmetry_score > 0.6:
            balance_type = "radial"
        
        return {
            'horizontal_balance': float(horizontal_balance),
            'vertical_balance': float(vertical_balance),
            'center_of_mass': (float(center_of_mass_x), float(center_of_mass_y)),
            'symmetry_score': float(symmetry_score),
            'balance_type': balance_type,
            'overall_balance': float((horizontal_balance + vertical_balance) / 2)
        }
    
    def _calculate_symmetry(self, processed_image: Dict[str, Any]) -> float:
        """Calculate symmetry score of the image."""
        image = processed_image['resized']
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Check horizontal symmetry
        height, width = gray.shape
        left_half = gray[:, :width//2]
        right_half = gray[:, width//2:]
        right_half_flipped = np.fliplr(right_half)
        
        # Resize to match if needed
        min_width = min(left_half.shape[1], right_half_flipped.shape[1])
        left_half = left_half[:, :min_width]
        right_half_flipped = right_half_flipped[:, :min_width]
        
        # Calculate correlation
        correlation = np.corrcoef(left_half.flatten(), right_half_flipped.flatten())[0, 1]
        
        return max(0, correlation) if not np.isnan(correlation) else 0
    
    def _analyze_contrast(self, processed_image: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze contrast in the image."""
        image = processed_image['resized']
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Calculate overall contrast using standard deviation
        overall_contrast = np.std(gray) / 255.0
        
        # Calculate local contrast using Laplacian
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        local_contrast = np.var(laplacian) / (255.0 ** 2)
        
        # Analyze color contrast
        dominant_colors = processed_image['dominant_colors']
        color_contrast = self._calculate_color_contrast(dominant_colors)
        
        # Edge density as contrast indicator
        edges = processed_image['edges']
        edge_density = np.sum(edges > 0) / (edges.shape[0] * edges.shape[1])
        
        return {
            'overall_contrast': float(overall_contrast),
            'local_contrast': float(local_contrast),
            'color_contrast': color_contrast,
            'edge_density': float(edge_density),
            'contrast_level': 'high' if overall_contrast > 0.3 else 'medium' if overall_contrast > 0.15 else 'low'
        }
    
    def _calculate_color_contrast(self, colors: List[Tuple[int, int, int]]) -> Dict[str, float]:
        """Calculate contrast between dominant colors."""
        if len(colors) < 2:
            return {'max_contrast': 0.0, 'avg_contrast': 0.0}
        
        contrasts = []
        for i in range(len(colors)):
            for j in range(i + 1, len(colors)):
                # Calculate luminance contrast
                lum1 = self._calculate_luminance(colors[i])
                lum2 = self._calculate_luminance(colors[j])
                
                contrast_ratio = (max(lum1, lum2) + 0.05) / (min(lum1, lum2) + 0.05)
                contrasts.append(contrast_ratio)
        
        return {
            'max_contrast': float(max(contrasts)),
            'avg_contrast': float(np.mean(contrasts))
        }
    
    def _calculate_luminance(self, color: Tuple[int, int, int]) -> float:
        """Calculate relative luminance of a color."""
        r, g, b = [c / 255.0 for c in color]
        
        # Apply gamma correction
        def gamma_correct(c):
            return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
        
        r = gamma_correct(r)
        g = gamma_correct(g)
        b = gamma_correct(b)
        
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    
    def _analyze_alignment(self, processed_image: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze alignment of elements in the image."""
        shapes = processed_image['geometric_shapes']
        
        if not shapes:
            return {'alignment_score': 0.0, 'grid_detected': False}
        
        # Extract centers and bounding rectangles
        centers = [shape['center'] for shape in shapes]
        rects = [shape['bounding_rect'] for shape in shapes]
        
        # Analyze horizontal alignment
        y_coords = [center[1] for center in centers]
        horizontal_alignment = self._calculate_alignment_score(y_coords)
        
        # Analyze vertical alignment
        x_coords = [center[0] for center in centers]
        vertical_alignment = self._calculate_alignment_score(x_coords)
        
        # Detect grid pattern
        grid_detected = self._detect_grid_pattern(centers)
        
        # Analyze edge alignment
        edge_alignment = self._analyze_edge_alignment(rects)
        
        return {
            'horizontal_alignment': float(horizontal_alignment),
            'vertical_alignment': float(vertical_alignment),
            'grid_detected': grid_detected,
            'edge_alignment': edge_alignment,
            'overall_alignment': float((horizontal_alignment + vertical_alignment) / 2)
        }
    
    def _calculate_alignment_score(self, coordinates: List[float]) -> float:
        """Calculate alignment score for a set of coordinates."""
        if len(coordinates) < 2:
            return 0.0
        
        # Group coordinates that are close together
        tolerance = 10  # pixels
        groups = []
        
        for coord in coordinates:
            added_to_group = False
            for group in groups:
                if any(abs(coord - g) <= tolerance for g in group):
                    group.append(coord)
                    added_to_group = True
                    break
            
            if not added_to_group:
                groups.append([coord])
        
        # Calculate alignment score based on group sizes
        total_elements = len(coordinates)
        aligned_elements = sum(len(group) for group in groups if len(group) > 1)
        
        return aligned_elements / total_elements if total_elements > 0 else 0.0
    
    def _detect_grid_pattern(self, centers: List[Tuple[int, int]]) -> bool:
        """Detect if elements form a grid pattern."""
        if len(centers) < 4:
            return False
        
        # Extract unique x and y coordinates (with tolerance)
        tolerance = 15
        x_coords = []
        y_coords = []
        
        for x, y in centers:
            x_added = False
            y_added = False
            
            for existing_x in x_coords:
                if abs(x - existing_x) <= tolerance:
                    x_added = True
                    break
            if not x_added:
                x_coords.append(x)
            
            for existing_y in y_coords:
                if abs(y - existing_y) <= tolerance:
                    y_added = True
                    break
            if not y_added:
                y_coords.append(y)
        
        # Check if we have enough rows and columns
        return len(x_coords) >= 2 and len(y_coords) >= 2
    
    def _analyze_edge_alignment(self, rects: List[Tuple[int, int, int, int]]) -> Dict[str, float]:
        """Analyze alignment of rectangle edges."""
        if not rects:
            return {'left_alignment': 0.0, 'right_alignment': 0.0, 'top_alignment': 0.0, 'bottom_alignment': 0.0}
        
        left_edges = [x for x, y, w, h in rects]
        right_edges = [x + w for x, y, w, h in rects]
        top_edges = [y for x, y, w, h in rects]
        bottom_edges = [y + h for x, y, w, h in rects]
        
        return {
            'left_alignment': self._calculate_alignment_score(left_edges),
            'right_alignment': self._calculate_alignment_score(right_edges),
            'top_alignment': self._calculate_alignment_score(top_edges),
            'bottom_alignment': self._calculate_alignment_score(bottom_edges)
        }
    
    def _analyze_repetition(self, processed_image: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze repetition and patterns in the image."""
        shapes = processed_image['geometric_shapes']
        colors = processed_image['dominant_colors']
        
        # Analyze shape repetition
        shape_types = [shape['type'] for shape in shapes]
        shape_counts = Counter(shape_types)
        
        repeated_shapes = {shape: count for shape, count in shape_counts.items() if count > 1}
        shape_repetition_score = sum(count - 1 for count in repeated_shapes.values()) / len(shapes) if shapes else 0
        
        # Analyze size repetition
        areas = [shape['area'] for shape in shapes]
        size_repetition_score = self._calculate_repetition_score(areas, tolerance=0.2)
        
        # Analyze color repetition
        color_repetition_score = len(colors) / 10  # Normalize by typical color count
        
        # Detect patterns
        pattern_detected = self._detect_patterns(shapes)
        
        return {
            'shape_repetition': repeated_shapes,
            'shape_repetition_score': float(shape_repetition_score),
            'size_repetition_score': float(size_repetition_score),
            'color_repetition_score': float(color_repetition_score),
            'pattern_detected': pattern_detected,
            'overall_repetition': float((shape_repetition_score + size_repetition_score + color_repetition_score) / 3)
        }
    
    def _calculate_repetition_score(self, values: List[float], tolerance: float = 0.1) -> float:
        """Calculate repetition score for numerical values."""
        if not values:
            return 0.0
        
        repeated_count = 0
        for i, val in enumerate(values):
            for j, other_val in enumerate(values[i+1:], i+1):
                if abs(val - other_val) / max(val, other_val, 1) <= tolerance:
                    repeated_count += 1
        
        return repeated_count / len(values) if values else 0.0
    
    def _detect_patterns(self, shapes: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Detect various patterns in shape arrangement."""
        if len(shapes) < 3:
            return {'pattern_type': 'none', 'confidence': 0.0}
        
        centers = [shape['center'] for shape in shapes]
        
        # Check for linear pattern
        linear_score = self._check_linear_pattern(centers)
        
        # Check for circular pattern
        circular_score = self._check_circular_pattern(centers)
        
        # Check for grid pattern
        grid_score = 1.0 if self._detect_grid_pattern(centers) else 0.0
        
        patterns = {
            'linear': linear_score,
            'circular': circular_score,
            'grid': grid_score
        }
        
        best_pattern = max(patterns, key=patterns.get)
        confidence = patterns[best_pattern]
        
        return {
            'pattern_type': best_pattern if confidence > 0.3 else 'none',
            'confidence': float(confidence),
            'scores': {k: float(v) for k, v in patterns.items()}
        }
    
    def _check_linear_pattern(self, centers: List[Tuple[int, int]]) -> float:
        """Check how well points fit a linear pattern."""
        if len(centers) < 3:
            return 0.0
        
        x_coords = [c[0] for c in centers]
        y_coords = [c[1] for c in centers]
        
        # Calculate R-squared for linear regression
        try:
            slope, intercept, r_value, p_value, std_err = stats.linregress(x_coords, y_coords)
            return abs(r_value)  # R-squared equivalent
        except:
            return 0.0
    
    def _check_circular_pattern(self, centers: List[Tuple[int, int]]) -> float:
        """Check how well points fit a circular pattern."""
        if len(centers) < 4:
            return 0.0
        
        # Find center of circle that best fits the points
        center_x = np.mean([c[0] for c in centers])
        center_y = np.mean([c[1] for c in centers])
        
        # Calculate distances from center
        distances = [euclidean((x, y), (center_x, center_y)) for x, y in centers]
        
        # Check if distances are roughly equal (circular pattern)
        avg_distance = np.mean(distances)
        variance = np.var(distances)
        
        # Lower variance indicates better circular fit
        circular_score = 1.0 / (1.0 + variance / (avg_distance ** 2)) if avg_distance > 0 else 0.0
        
        return circular_score
    
    def _analyze_proximity(self, processed_image: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze proximity and grouping of elements."""
        shapes = processed_image['geometric_shapes']
        
        if len(shapes) < 2:
            return {'groups': [], 'proximity_score': 0.0}
        
        centers = [shape['center'] for shape in shapes]
        
        # Calculate pairwise distances
        distances = []
        for i in range(len(centers)):
            for j in range(i + 1, len(centers)):
                distance = euclidean(centers[i], centers[j])
                distances.append(distance)
        
        # Detect groups based on proximity
        groups = self._detect_proximity_groups(centers)
        
        # Calculate proximity score
        avg_distance = np.mean(distances)
        proximity_score = 1.0 / (1.0 + avg_distance / 100)  # Normalize by typical screen distance
        
        return {
            'groups': groups,
            'average_distance': float(avg_distance),
            'proximity_score': float(proximity_score),
            'group_count': len(groups)
        }
    
    def _detect_proximity_groups(self, centers: List[Tuple[int, int]]) -> List[List[int]]:
        """Detect groups of elements based on proximity."""
        if not centers:
            return []
        
        # Use a simple clustering based on distance threshold
        threshold = 100  # pixels
        groups = []
        assigned = [False] * len(centers)
        
        for i, center in enumerate(centers):
            if assigned[i]:
                continue
            
            # Start a new group
            group = [i]
            assigned[i] = True
            
            # Find nearby points
            for j, other_center in enumerate(centers):
                if not assigned[j] and euclidean(center, other_center) <= threshold:
                    group.append(j)
                    assigned[j] = True
            
            if len(group) > 1:  # Only add groups with multiple elements
                groups.append(group)
        
        return groups
    
    def _analyze_color_harmony(self, processed_image: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze color harmony and relationships."""
        colors = processed_image['dominant_colors']
        
        if len(colors) < 2:
            return {'harmony_type': 'monochromatic', 'harmony_score': 1.0}
        
        # Convert RGB to HSV for better color analysis
        hsv_colors = []
        for r, g, b in colors:
            # Ensure RGB values are in valid range
            r = max(0, min(255, int(r)))
            g = max(0, min(255, int(g)))
            b = max(0, min(255, int(b)))
            hsv = cv2.cvtColor(np.uint8([[[r, g, b]]]), cv2.COLOR_RGB2HSV)[0][0]
            hsv_colors.append(hsv)
        
        # Analyze hue relationships
        hues = [hsv[0] for hsv in hsv_colors]
        harmony_analysis = self._analyze_hue_harmony(hues)
        
        # Analyze saturation and value consistency
        saturations = [hsv[1] for hsv in hsv_colors]
        values = [hsv[2] for hsv in hsv_colors]
        
        saturation_variance = np.var(saturations) / (255.0 ** 2)
        value_variance = np.var(values) / (255.0 ** 2)
        
        return {
            'harmony_type': harmony_analysis['type'],
            'harmony_score': harmony_analysis['score'],
            'saturation_consistency': float(1.0 - saturation_variance),
            'brightness_consistency': float(1.0 - value_variance),
            'color_temperature': self._analyze_color_temperature(colors)
        }
    
    def _analyze_hue_harmony(self, hues: List[int]) -> Dict[str, Any]:
        """Analyze hue relationships to determine color harmony type."""
        if len(hues) < 2:
            return {'type': 'monochromatic', 'score': 1.0}
        
        # Calculate hue differences
        hue_diffs = []
        for i in range(len(hues)):
            for j in range(i + 1, len(hues)):
                h1 = float(hues[i])
                h2 = float(hues[j])
                diff = abs(h1 - h2)
                # Handle circular nature of hue (0-179 range in OpenCV)
                diff = min(diff, 180 - diff)
                hue_diffs.append(diff)
        
        avg_diff = np.mean(hue_diffs)
        
        # Determine harmony type based on hue relationships
        if avg_diff < 30:
            return {'type': 'analogous', 'score': 0.9}
        elif any(abs(diff - 180) < 30 for diff in hue_diffs):
            return {'type': 'complementary', 'score': 0.8}
        elif any(abs(diff - 120) < 30 for diff in hue_diffs):
            return {'type': 'triadic', 'score': 0.7}
        elif avg_diff > 90:
            return {'type': 'tetradic', 'score': 0.6}
        else:
            return {'type': 'mixed', 'score': 0.5}
    
    def _analyze_color_temperature(self, colors: List[Tuple[int, int, int]]) -> str:
        """Analyze overall color temperature."""
        warm_score = 0
        cool_score = 0
        
        for r, g, b in colors:
            # Simple color temperature analysis
            if r > b:  # More red than blue indicates warm
                warm_score += r - b
            else:  # More blue than red indicates cool
                cool_score += b - r
        
        if warm_score > cool_score * 1.2:
            return 'warm'
        elif cool_score > warm_score * 1.2:
            return 'cool'
        else:
            return 'neutral'
    
    def _analyze_composition(self, processed_image: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze overall composition."""
        shapes = processed_image['geometric_shapes']
        width = processed_image['dimensions']['width']
        height = processed_image['dimensions']['height']
        
        # Rule of thirds analysis
        thirds_score = self._analyze_rule_of_thirds(shapes, width, height)
        
        # Golden ratio analysis
        golden_ratio_score = self._analyze_golden_ratio(shapes, width, height)
        
        # Focal point analysis
        focal_points = self._detect_focal_points(shapes)
        
        return {
            'rule_of_thirds': thirds_score,
            'golden_ratio': golden_ratio_score,
            'focal_points': focal_points,
            'composition_strength': float((thirds_score + golden_ratio_score) / 2)
        }
    
    def _analyze_rule_of_thirds(self, shapes: List[Dict[str, Any]], width: int, height: int) -> float:
        """Analyze alignment with rule of thirds."""
        if not shapes:
            return 0.0
        
        # Define thirds lines
        thirds_x = [width / 3, 2 * width / 3]
        thirds_y = [height / 3, 2 * height / 3]
        
        aligned_count = 0
        tolerance = 20  # pixels
        
        for shape in shapes:
            x, y = shape['center']
            
            # Check alignment with thirds lines
            for thirds_line in thirds_x + thirds_y:
                if abs(x - thirds_line) <= tolerance or abs(y - thirds_line) <= tolerance:
                    aligned_count += 1
                    break
        
        return aligned_count / len(shapes) if shapes else 0.0
    
    def _analyze_golden_ratio(self, shapes: List[Dict[str, Any]], width: int, height: int) -> float:
        """Analyze alignment with golden ratio."""
        if not shapes:
            return 0.0
        
        golden_ratio = 1.618
        
        # Golden ratio points
        golden_x = [width / golden_ratio, width - width / golden_ratio]
        golden_y = [height / golden_ratio, height - height / golden_ratio]
        
        aligned_count = 0
        tolerance = 30  # pixels
        
        for shape in shapes:
            x, y = shape['center']
            
            # Check alignment with golden ratio points
            for gx in golden_x:
                for gy in golden_y:
                    if euclidean((x, y), (gx, gy)) <= tolerance:
                        aligned_count += 1
                        break
        
        return aligned_count / len(shapes) if shapes else 0.0
    
    def _detect_focal_points(self, shapes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect visual focal points in the composition."""
        if not shapes:
            return []
        
        focal_points = []
        
        # Sort shapes by area (larger shapes are more likely focal points)
        sorted_shapes = sorted(shapes, key=lambda s: s['area'], reverse=True)
        
        # Consider top 3 largest shapes as potential focal points
        for i, shape in enumerate(sorted_shapes[:3]):
            focal_point = {
                'position': shape['center'],
                'strength': float(shape['area'] / sorted_shapes[0]['area']),
                'type': shape['type']
            }
            focal_points.append(focal_point)
        
        return focal_points
    
    def _analyze_typography(self, processed_image: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze typography and text-related design elements."""
        # This is a simplified analysis - real typography analysis would need OCR
        edges = processed_image['edges']
        
        # Look for text-like patterns (horizontal lines, consistent spacing)
        horizontal_lines = self._detect_horizontal_lines(edges)
        
        return {
            'text_regions_detected': len(horizontal_lines),
            'has_text': len(horizontal_lines) > 0,
            'text_alignment': 'left'  # Default assumption
        }
    
    def _detect_horizontal_lines(self, edges: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """Detect horizontal lines that might indicate text."""
        lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=50, minLineLength=30, maxLineGap=10)
        
        horizontal_lines = []
        if lines is not None:
            for line in lines:
                x1, y1, x2, y2 = line[0]
                # Check if line is roughly horizontal
                if abs(y2 - y1) < 10:  # Allow some tolerance
                    horizontal_lines.append((x1, y1, x2, y2))
        
        return horizontal_lines
    
    def _analyze_white_space(self, processed_image: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze white space and negative space usage."""
        image = processed_image['resized']
        
        # Convert to grayscale and threshold to find "empty" areas
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        
        # Consider bright pixels as "white space"
        threshold = 200
        white_mask = gray > threshold
        white_space_ratio = np.sum(white_mask) / (gray.shape[0] * gray.shape[1])
        
        return {
            'white_space_ratio': float(white_space_ratio),
            'balance': 'good' if 0.2 <= white_space_ratio <= 0.6 else 'poor',
            'usage': 'minimal' if white_space_ratio < 0.2 else 'generous' if white_space_ratio > 0.6 else 'balanced'
        }
    
    def _analyze_hierarchy(self, processed_image: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze visual hierarchy."""
        shapes = processed_image['geometric_shapes']
        
        if not shapes:
            return {'levels': 0, 'clarity': 0.0}
        
        # Sort shapes by area to determine hierarchy
        sorted_shapes = sorted(shapes, key=lambda s: s['area'], reverse=True)
        
        # Calculate area ratios to determine hierarchy levels
        areas = [s['area'] for s in sorted_shapes]
        area_ratios = []
        
        for i in range(1, len(areas)):
            ratio = areas[i-1] / areas[i]
            area_ratios.append(ratio)
        
        # Count distinct hierarchy levels based on significant size differences
        levels = 1  # At least one level
        for ratio in area_ratios:
            if ratio > 1.5:  # Significant size difference
                levels += 1
        
        # Calculate hierarchy clarity
        clarity = np.mean(area_ratios) if area_ratios else 1.0
        clarity = min(clarity / 3.0, 1.0)  # Normalize
        
        return {
            'levels': levels,
            'clarity': float(clarity),
            'primary_elements': len([s for s in shapes if s['area'] > np.mean([s['area'] for s in shapes]) * 1.5])
        }
