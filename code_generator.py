"""
Code Generation Module

Generates HTML/CSS code to recreate designs based on analyzed design principles.
"""

import json
from typing import Dict, List, Tuple, Any
import math


class CodeGenerator:
    """Generates code to recreate designs based on analysis results."""
    
    def __init__(self, verbose: bool = False):
        self.verbose = verbose
    
    def generate(self, analysis_results: Dict[str, Any], output_format: str = "html") -> str:
        """
        Generate code to recreate the design.
        
        Args:
            analysis_results: Results from DesignAnalyzer
            output_format: Output format ('html' or 'css')
            
        Returns:
            Generated code as string
        """
        if self.verbose:
            print(f"Generating {output_format.upper()} code...")
        
        if output_format == "html":
            return self._generate_html(analysis_results)
        elif output_format == "css":
            return self._generate_css_only(analysis_results)
        else:
            raise ValueError(f"Unsupported output format: {output_format}")
    
    def _generate_html(self, analysis: Dict[str, Any]) -> str:
        """Generate complete HTML with embedded CSS."""
        css = self._generate_css_rules(analysis)
        html_body = self._generate_html_structure(analysis)
        
        html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Design Recreation</title>
    <style>
{css}
    </style>
</head>
<body>
{html_body}
</body>
</html>"""
        
        return html_template
    
    def _generate_css_only(self, analysis: Dict[str, Any]) -> str:
        """Generate CSS only."""
        return self._generate_css_rules(analysis)
    
    def _generate_css_rules(self, analysis: Dict[str, Any]) -> str:
        """Generate CSS rules based on design analysis."""
        css_rules = []
        
        # Base styles
        css_rules.append(self._generate_base_styles())
        
        # Container styles based on layout analysis
        css_rules.append(self._generate_container_styles(analysis))
        
        # Color scheme
        css_rules.append(self._generate_color_scheme(analysis))
        
        # Layout and positioning
        css_rules.append(self._generate_layout_styles(analysis))
        
        # Typography styles
        css_rules.append(self._generate_typography_styles(analysis))
        
        # Element-specific styles
        css_rules.append(self._generate_element_styles(analysis))
        
        return "\n\n".join(css_rules)
    
    def _generate_base_styles(self) -> str:
        """Generate base CSS reset and fundamental styles."""
        return """/* Base Styles */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Arial', sans-serif;
    line-height: 1.6;
    overflow-x: hidden;
}

.container {
    width: 100%;
    max-width: 1200px;
    margin: 0 auto;
    position: relative;
}"""
    
    def _generate_container_styles(self, analysis: Dict[str, Any]) -> str:
        """Generate container styles based on layout analysis."""
        balance = analysis.get('balance', {})
        white_space = analysis.get('white_space', {})
        
        # Determine layout type
        layout_type = self._determine_layout_type(analysis)
        
        padding = self._calculate_padding(white_space)
        
        css = f"""/* Container Layout */
.main-container {{
    padding: {padding};
    min-height: 100vh;
    display: {layout_type};"""
        
        # Add alignment based on balance analysis
        if balance.get('balance_type') == 'symmetric':
            css += """
    align-items: center;
    justify-content: center;"""
        elif balance.get('horizontal_balance', 0) > 0.7:
            css += """
    justify-content: center;"""
        
        css += "\n}"
        
        return css
    
    def _determine_layout_type(self, analysis: Dict[str, Any]) -> str:
        """Determine the best CSS layout type based on analysis."""
        alignment = analysis.get('alignment', {})
        proximity = analysis.get('proximity', {})
        repetition = analysis.get('repetition', {})
        
        # Check for grid pattern
        if alignment.get('grid_detected', False) or repetition.get('pattern_detected', {}).get('pattern_type') == 'grid':
            return 'grid'
        
        # Check for flex patterns
        if alignment.get('horizontal_alignment', 0) > 0.6 or alignment.get('vertical_alignment', 0) > 0.6:
            return 'flex'
        
        # Default to flex for modern layout
        return 'flex'
    
    def _calculate_padding(self, white_space: Dict[str, Any]) -> str:
        """Calculate appropriate padding based on white space analysis."""
        ratio = white_space.get('white_space_ratio', 0.3)
        
        if ratio > 0.6:
            return "40px"
        elif ratio > 0.3:
            return "20px"
        else:
            return "10px"
    
    def _generate_color_scheme(self, analysis: Dict[str, Any]) -> str:
        """Generate CSS color scheme based on color analysis."""
        color_harmony = analysis.get('color_harmony', {})
        
        # Create CSS custom properties for colors
        css = """/* Color Scheme */
:root {"""
        
        # Add primary colors (assuming we have access to dominant colors from analysis)
        # Note: In a real implementation, we'd need to pass color data through the analysis
        harmony_type = color_harmony.get('harmony_type', 'mixed')
        temperature = color_harmony.get('color_temperature', 'neutral')
        
        # Generate appropriate color scheme based on analysis
        if harmony_type == 'complementary':
            css += """
    --primary-color: #2563eb;
    --secondary-color: #dc2626;
    --accent-color: #f59e0b;"""
        elif harmony_type == 'analogous':
            css += """
    --primary-color: #3b82f6;
    --secondary-color: #6366f1;
    --accent-color: #8b5cf6;"""
        elif harmony_type == 'triadic':
            css += """
    --primary-color: #ef4444;
    --secondary-color: #22c55e;
    --accent-color: #3b82f6;"""
        else:  # Default/mixed
            if temperature == 'warm':
                css += """
    --primary-color: #dc2626;
    --secondary-color: #f59e0b;
    --accent-color: #ea580c;"""
            elif temperature == 'cool':
                css += """
    --primary-color: #2563eb;
    --secondary-color: #06b6d4;
    --accent-color: #8b5cf6;"""
            else:
                css += """
    --primary-color: #374151;
    --secondary-color: #6b7280;
    --accent-color: #3b82f6;"""
        
        # Add neutral colors
        css += """
    --background-color: #ffffff;
    --text-color: #1f2937;
    --border-color: #e5e7eb;
    --shadow-color: rgba(0, 0, 0, 0.1);
}"""
        
        return css
    
    def _generate_layout_styles(self, analysis: Dict[str, Any]) -> str:
        """Generate layout-specific CSS based on alignment and composition."""
        alignment = analysis.get('alignment', {})
        composition = analysis.get('composition', {})
        proximity = analysis.get('proximity', {})
        
        css = """/* Layout Styles */"""
        
        # Grid layout if detected
        if alignment.get('grid_detected', False):
            group_count = proximity.get('group_count', 3)
            columns = max(2, min(4, group_count))
            
            css += f"""
.grid-layout {{
    display: grid;
    grid-template-columns: repeat({columns}, 1fr);
    gap: 20px;
    align-items: start;
}}"""
        
        # Flex layout styles
        css += """
.flex-layout {
    display: flex;
    flex-wrap: wrap;
    gap: 20px;
}"""
        
        # Alignment classes
        if alignment.get('horizontal_alignment', 0) > 0.7:
            css += """
.aligned-horizontal {
    align-items: center;
}"""
        
        if alignment.get('vertical_alignment', 0) > 0.7:
            css += """
.aligned-vertical {
    justify-content: center;
}"""
        
        # Rule of thirds positioning
        if composition.get('rule_of_thirds', 0) > 0.3:
            css += """
.thirds-position-1 { position: absolute; left: 33.33%; top: 33.33%; }
.thirds-position-2 { position: absolute; left: 66.66%; top: 33.33%; }
.thirds-position-3 { position: absolute; left: 33.33%; top: 66.66%; }
.thirds-position-4 { position: absolute; left: 66.66%; top: 66.66%; }"""
        
        return css
    
    def _generate_typography_styles(self, analysis: Dict[str, Any]) -> str:
        """Generate typography styles."""
        typography = analysis.get('typography', {})
        hierarchy = analysis.get('hierarchy', {})
        
        css = """/* Typography */"""
        
        # Base typography
        css += """
h1, h2, h3, h4, h5, h6 {
    margin-bottom: 0.5em;
    color: var(--text-color);
}

p {
    margin-bottom: 1em;
    color: var(--text-color);
}"""
        
        # Hierarchy-based typography
        levels = hierarchy.get('levels', 1)
        if levels > 1:
            css += """
h1 { font-size: 2.5em; font-weight: bold; }
h2 { font-size: 2em; font-weight: 600; }
h3 { font-size: 1.5em; font-weight: 600; }"""
        
        # Text alignment
        text_alignment = typography.get('text_alignment', 'left')
        css += f"""
.text-content {{
    text-align: {text_alignment};
}}"""
        
        return css
    
    def _generate_element_styles(self, analysis: Dict[str, Any]) -> str:
        """Generate styles for individual elements."""
        contrast = analysis.get('contrast', {})
        repetition = analysis.get('repetition', {})
        
        css = """/* Element Styles */"""
        
        # Card/element base styles
        css += """
.element {
    background: var(--background-color);
    border-radius: 8px;
    transition: all 0.3s ease;
}"""
        
        # Add shadow based on contrast level
        contrast_level = contrast.get('contrast_level', 'medium')
        if contrast_level == 'high':
            css += """
.element {
    box-shadow: 0 8px 25px var(--shadow-color);
}"""
        elif contrast_level == 'medium':
            css += """
.element {
    box-shadow: 0 4px 15px var(--shadow-color);
}"""
        else:
            css += """
.element {
    box-shadow: 0 2px 10px var(--shadow-color);
}"""
        
        # Repeated elements
        repeated_shapes = repetition.get('shape_repetition', {})
        for shape_type, count in repeated_shapes.items():
            css += f"""
.{shape_type}-element {{
    /* Repeated {shape_type} styling */
    border: 2px solid var(--primary-color);
}}"""
        
        # Focal point elements
        css += """
.focal-point {
    border: 3px solid var(--accent-color);
    transform: scale(1.05);
}

.focal-point:hover {
    transform: scale(1.1);
}"""
        
        return css
    
    def _generate_html_structure(self, analysis: Dict[str, Any]) -> str:
        """Generate HTML structure based on analysis."""
        alignment = analysis.get('alignment', {})
        proximity = analysis.get('proximity', {})
        hierarchy = analysis.get('hierarchy', {})
        composition = analysis.get('composition', {})
        
        # Determine main layout structure
        if alignment.get('grid_detected', False):
            return self._generate_grid_html(analysis)
        else:
            return self._generate_flex_html(analysis)
    
    def _generate_grid_html(self, analysis: Dict[str, Any]) -> str:
        """Generate HTML for grid-based layout."""
        proximity = analysis.get('proximity', {})
        hierarchy = analysis.get('hierarchy', {})
        
        group_count = proximity.get('group_count', 4)
        primary_elements = hierarchy.get('primary_elements', 1)
        
        html = """    <div class="container">
        <div class="main-container grid-layout">"""
        
        # Generate grid items
        for i in range(group_count):
            is_focal = i < primary_elements
            focal_class = " focal-point" if is_focal else ""
            
            html += f"""
            <div class="element{focal_class}">
                <h{2 if is_focal else 3}>Element {i + 1}</h{2 if is_focal else 3}>
                <p>Content for element {i + 1}</p>
            </div>"""
        
        html += """
        </div>
    </div>"""
        
        return html
    
    def _generate_flex_html(self, analysis: Dict[str, Any]) -> str:
        """Generate HTML for flex-based layout."""
        hierarchy = analysis.get('hierarchy', {})
        composition = analysis.get('composition', {})
        
        primary_elements = hierarchy.get('primary_elements', 1)
        focal_points = composition.get('focal_points', [])
        
        html = """    <div class="container">
        <div class="main-container flex-layout">"""
        
        # Main content area
        html += """
            <main class="element focal-point">
                <h1>Main Content</h1>
                <p>This is the primary content area based on the detected hierarchy and focal points.</p>
            </main>"""
        
        # Secondary elements
        secondary_count = max(2, min(4, len(focal_points)))
        for i in range(secondary_count):
            html += f"""
            <section class="element">
                <h3>Section {i + 1}</h3>
                <p>Secondary content area {i + 1}</p>
            </section>"""
        
        html += """
        </div>
    </div>"""
        
        return html
    
    def _rgb_to_hex(self, rgb: Tuple[int, int, int]) -> str:
        """Convert RGB tuple to hex color string."""
        return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
    
    def _generate_responsive_styles(self) -> str:
        """Generate responsive design styles."""
        return """
/* Responsive Design */
@media (max-width: 768px) {
    .grid-layout {
        grid-template-columns: 1fr;
    }
    
    .flex-layout {
        flex-direction: column;
    }
    
    .main-container {
        padding: 10px;
    }
}

@media (max-width: 480px) {
    .element {
        margin-bottom: 15px;
    }
    
    h1 { font-size: 1.8em; }
    h2 { font-size: 1.5em; }
    h3 { font-size: 1.2em; }
}"""
    
    def _generate_animation_styles(self, analysis: Dict[str, Any]) -> str:
        """Generate animation styles based on design principles."""
        repetition = analysis.get('repetition', {})
        
        css = """/* Animations */"""
        
        # Add subtle animations for repeated elements
        if repetition.get('overall_repetition', 0) > 0.5:
            css += """
.element {
    animation: fadeInUp 0.6s ease-out;
    animation-fill-mode: both;
}

.element:nth-child(2) { animation-delay: 0.1s; }
.element:nth-child(3) { animation-delay: 0.2s; }
.element:nth-child(4) { animation-delay: 0.3s; }

@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(30px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}"""
        
        # Hover effects
        css += """
.element:hover {
    transform: translateY(-5px);
    box-shadow: 0 12px 30px var(--shadow-color);
}"""
        
        return css
    
    def generate_design_report(self, analysis: Dict[str, Any]) -> str:
        """Generate a human-readable report of the design analysis."""
        report = "# Design Analysis Report\n\n"
        
        # Overall summary
        balance = analysis.get('balance', {})
        contrast = analysis.get('contrast', {})
        alignment = analysis.get('alignment', {})
        
        report += "## Overall Assessment\n"
        report += f"- **Balance**: {balance.get('balance_type', 'unknown').title()} "
        report += f"(Score: {balance.get('overall_balance', 0):.2f})\n"
        report += f"- **Contrast**: {contrast.get('contrast_level', 'unknown').title()} "
        report += f"(Score: {contrast.get('overall_contrast', 0):.2f})\n"
        report += f"- **Alignment**: {'Grid detected' if alignment.get('grid_detected') else 'Free-form layout'} "
        report += f"(Score: {alignment.get('overall_alignment', 0):.2f})\n\n"
        
        # Color harmony
        color_harmony = analysis.get('color_harmony', {})
        report += "## Color Analysis\n"
        report += f"- **Harmony Type**: {color_harmony.get('harmony_type', 'unknown').title()}\n"
        report += f"- **Temperature**: {color_harmony.get('color_temperature', 'unknown').title()}\n"
        report += f"- **Harmony Score**: {color_harmony.get('harmony_score', 0):.2f}\n\n"
        
        # Composition
        composition = analysis.get('composition', {})
        report += "## Composition\n"
        report += f"- **Rule of Thirds**: {composition.get('rule_of_thirds', 0):.2f}\n"
        report += f"- **Golden Ratio**: {composition.get('golden_ratio', 0):.2f}\n"
        report += f"- **Focal Points**: {len(composition.get('focal_points', []))}\n\n"
        
        # Repetition and patterns
        repetition = analysis.get('repetition', {})
        pattern = repetition.get('pattern_detected', {})
        report += "## Patterns and Repetition\n"
        report += f"- **Pattern Type**: {pattern.get('pattern_type', 'none').title()}\n"
        report += f"- **Pattern Confidence**: {pattern.get('confidence', 0):.2f}\n"
        report += f"- **Repetition Score**: {repetition.get('overall_repetition', 0):.2f}\n\n"
        
        # White space
        white_space = analysis.get('white_space', {})
        report += "## Spacing and Layout\n"
        report += f"- **White Space Usage**: {white_space.get('usage', 'unknown').title()}\n"
        report += f"- **White Space Ratio**: {white_space.get('white_space_ratio', 0):.2f}\n"
        report += f"- **Spacing Balance**: {white_space.get('balance', 'unknown').title()}\n\n"
        
        # Hierarchy
        hierarchy = analysis.get('hierarchy', {})
        report += "## Visual Hierarchy\n"
        report += f"- **Hierarchy Levels**: {hierarchy.get('levels', 0)}\n"
        report += f"- **Clarity Score**: {hierarchy.get('clarity', 0):.2f}\n"
        report += f"- **Primary Elements**: {hierarchy.get('primary_elements', 0)}\n\n"
        
        # Recommendations
        report += "## Design Recommendations\n"
        report += self._generate_recommendations(analysis)
        
        return report
    
    def _generate_recommendations(self, analysis: Dict[str, Any]) -> str:
        """Generate design recommendations based on analysis."""
        recommendations = []
        
        # Balance recommendations
        balance = analysis.get('balance', {})
        if balance.get('overall_balance', 0) < 0.5:
            recommendations.append("- Consider redistributing elements for better visual balance")
        
        # Contrast recommendations
        contrast = analysis.get('contrast', {})
        if contrast.get('overall_contrast', 0) < 0.15:
            recommendations.append("- Increase contrast between elements for better readability")
        elif contrast.get('overall_contrast', 0) > 0.5:
            recommendations.append("- Consider reducing contrast for a more harmonious design")
        
        # Alignment recommendations
        alignment = analysis.get('alignment', {})
        if alignment.get('overall_alignment', 0) < 0.3:
            recommendations.append("- Improve element alignment using grids or guides")
        
        # Color harmony recommendations
        color_harmony = analysis.get('color_harmony', {})
        if color_harmony.get('harmony_score', 0) < 0.6:
            recommendations.append("- Consider using a more harmonious color scheme")
        
        # White space recommendations
        white_space = analysis.get('white_space', {})
        if white_space.get('balance') == 'poor':
            ratio = white_space.get('white_space_ratio', 0)
            if ratio < 0.2:
                recommendations.append("- Add more white space for better readability")
            else:
                recommendations.append("- Reduce white space to create more visual impact")
        
        if not recommendations:
            recommendations.append("- Design shows good adherence to fundamental design principles")
        
        return "\n".join(recommendations)
    
    def generate_css_variables(self, analysis: Dict[str, Any]) -> Dict[str, str]:
        """Generate CSS custom properties based on analysis."""
        variables = {}
        
        # Spacing variables based on white space analysis
        white_space = analysis.get('white_space', {})
        ratio = white_space.get('white_space_ratio', 0.3)
        
        variables['--spacing-sm'] = f"{max(5, int(ratio * 20))}px"
        variables['--spacing-md'] = f"{max(10, int(ratio * 40))}px"
        variables['--spacing-lg'] = f"{max(20, int(ratio * 80))}px"
        
        # Border radius based on shape analysis
        variables['--border-radius'] = "8px"  # Default
        
        # Animation timing
        variables['--transition-speed'] = "0.3s"
        
        return variables
