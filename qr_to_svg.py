#!/usr/bin/env python3
"""
QR Code to SVG Generator
A unified, configurable QR code generator that supports multiple products.
Generates QR codes in SVG format with different styles and error correction levels.
SVG files can be viewed in browsers and imported into most CAD/design programs.
"""

import qrcode
import os
try:
    import tomllib  # Python 3.11+
except ImportError:
    import tomli as tomllib  # Fallback for older Python
import shutil
from xml.etree import ElementTree as ET

# =============================================================================
# CONSTANTS
# =============================================================================

CONFIG_FILE = "products_config.toml"
BASE_URL = "http://9o.at/"
OUTPUT_DIR_PREFIX = "qr_codes_svg"

# Error correction levels mapping
ERROR_LEVELS = {
    'L': (qrcode.constants.ERROR_CORRECT_L, 'Low (7% correction)'),
    'M': (qrcode.constants.ERROR_CORRECT_M, 'Medium (15% correction)'),
    'Q': (qrcode.constants.ERROR_CORRECT_Q, 'Quartile (25% correction)'),
    'H': (qrcode.constants.ERROR_CORRECT_H, 'High (30% correction)')
}

# QR code styles
QR_STYLES = ['filled', 'outline', 'merged', 'path', 'dots', 'rounded']

# SVG border settings
BORDER_COLOR = '#cccccc'
BORDER_WIDTH = '0.05'

# =============================================================================
# CONFIGURATION LOADING
# =============================================================================

def load_config():
    """
    Load the products configuration from the TOML config file.
    
    Returns:
        dict: Configuration dictionary
    """
    config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), CONFIG_FILE)
    with open(config_path, 'rb') as f:
        return tomllib.load(f)


def build_url(product_config, defaults):
    """
    Build the URL for the QR code based on product configuration.
    
    Args:
        product_config: Product-specific configuration
        defaults: Default configuration values
    
    Returns:
        str: The URL to encode
    """
    url = product_config.get('url', 'auto')
    
    if url != 'auto':
        return url
    
    base_url = defaults.get('base_url', BASE_URL)
    short_id = product_config['short_id']
    hw_version = product_config['hardware_version']
    suffix = product_config.get('url_suffix', '')
    
    # Build URL: base_url + short_id + "_" + hw_version [+ "_" + suffix]
    url = f"{base_url}{short_id}_{hw_version}"
    if suffix:
        url += f"_{suffix}"
    
    return url


# =============================================================================
# QR CODE GENERATION
# =============================================================================

def create_qr_code(data, error_correction_level):
    """
    Create a QR code with specified error correction level.
    
    Args:
        data: String to encode
        error_correction_level: Error correction level (L, M, Q, H)
    
    Returns:
        QR code instance
    """
    qr = qrcode.QRCode(
        version=None,  # Let it auto-determine the version
        error_correction=error_correction_level,
        box_size=1,
        border=0,  # No border for cleaner SVG
    )
    qr.add_data(data)
    qr.make(fit=True)
    
    return qr


def qr_to_svg_filled(qr_code, filename, qr_size_mm):
    """
    Convert QR code to SVG format with filled rectangles.
    
    Args:
        qr_code: QR code instance
        filename: Output SVG filename
        qr_size_mm: Size of the QR code in millimeters
    """
    matrix = qr_code.get_matrix()
    module_count = len(matrix)
    module_size = qr_size_mm / module_count
    
    svg = ET.Element('svg', {
        'xmlns': 'http://www.w3.org/2000/svg',
        'width': f'{qr_size_mm}mm',
        'height': f'{qr_size_mm}mm',
        'viewBox': f'0 0 {qr_size_mm} {qr_size_mm}',
        'version': '1.1'
    })
    
    # Add white background
    ET.SubElement(svg, 'rect', {
        'x': '0', 'y': '0',
        'width': str(qr_size_mm), 'height': str(qr_size_mm),
        'fill': 'white'
    })
    
    qr_group = ET.SubElement(svg, 'g', {'id': 'qr-code'})
    
    for row_idx, row in enumerate(matrix):
        for col_idx, module in enumerate(row):
            if module:
                x = col_idx * module_size
                y = row_idx * module_size
                ET.SubElement(qr_group, 'rect', {
                    'x': f'{x:.4f}', 'y': f'{y:.4f}',
                    'width': f'{module_size:.4f}', 'height': f'{module_size:.4f}',
                    'fill': 'black'
                })
    
    # Add border
    ET.SubElement(svg, 'rect', {
        'x': '0', 'y': '0',
        'width': str(qr_size_mm), 'height': str(qr_size_mm),
        'fill': 'none', 'stroke': BORDER_COLOR, 'stroke-width': BORDER_WIDTH
    })
    
    tree = ET.ElementTree(svg)
    tree.write(filename, encoding='UTF-8', xml_declaration=True)
    print(f"Saved: {filename}")


def qr_to_svg_outline(qr_code, filename, qr_size_mm):
    """
    Convert QR code to SVG format with outlined rectangles.
    
    Args:
        qr_code: QR code instance
        filename: Output SVG filename
        qr_size_mm: Size of the QR code in millimeters
    """
    matrix = qr_code.get_matrix()
    module_count = len(matrix)
    module_size = qr_size_mm / module_count
    
    svg = ET.Element('svg', {
        'xmlns': 'http://www.w3.org/2000/svg',
        'width': f'{qr_size_mm}mm',
        'height': f'{qr_size_mm}mm',
        'viewBox': f'0 0 {qr_size_mm} {qr_size_mm}',
        'version': '1.1'
    })
    
    ET.SubElement(svg, 'rect', {
        'x': '0', 'y': '0',
        'width': str(qr_size_mm), 'height': str(qr_size_mm),
        'fill': 'white'
    })
    
    qr_group = ET.SubElement(svg, 'g', {'id': 'qr-code'})
    
    for row_idx, row in enumerate(matrix):
        for col_idx, module in enumerate(row):
            if module:
                x = col_idx * module_size
                y = row_idx * module_size
                ET.SubElement(qr_group, 'rect', {
                    'x': f'{x:.4f}', 'y': f'{y:.4f}',
                    'width': f'{module_size:.4f}', 'height': f'{module_size:.4f}',
                    'fill': 'none', 'stroke': 'black', 'stroke-width': '0.02'
                })
    
    ET.SubElement(svg, 'rect', {
        'x': '0', 'y': '0',
        'width': str(qr_size_mm), 'height': str(qr_size_mm),
        'fill': 'none', 'stroke': BORDER_COLOR, 'stroke-width': BORDER_WIDTH
    })
    
    tree = ET.ElementTree(svg)
    tree.write(filename, encoding='UTF-8', xml_declaration=True)
    print(f"Saved: {filename}")


def qr_to_svg_merged(qr_code, filename, qr_size_mm):
    """
    Convert QR code to SVG format with merged adjacent modules (optimized).
    Creates horizontal runs of black modules as single rectangles.
    
    Args:
        qr_code: QR code instance
        filename: Output SVG filename
        qr_size_mm: Size of the QR code in millimeters
    """
    matrix = qr_code.get_matrix()
    module_count = len(matrix)
    module_size = qr_size_mm / module_count
    
    svg = ET.Element('svg', {
        'xmlns': 'http://www.w3.org/2000/svg',
        'width': f'{qr_size_mm}mm',
        'height': f'{qr_size_mm}mm',
        'viewBox': f'0 0 {qr_size_mm} {qr_size_mm}',
        'version': '1.1'
    })
    
    ET.SubElement(svg, 'rect', {
        'x': '0', 'y': '0',
        'width': str(qr_size_mm), 'height': str(qr_size_mm),
        'fill': 'white'
    })
    
    qr_group = ET.SubElement(svg, 'g', {'id': 'qr-code'})
    
    for row_idx, row in enumerate(matrix):
        col_idx = 0
        while col_idx < module_count:
            if row[col_idx]:
                width = 1
                while col_idx + width < module_count and row[col_idx + width]:
                    width += 1
                
                x = col_idx * module_size
                y = row_idx * module_size
                rect_width = width * module_size
                
                ET.SubElement(qr_group, 'rect', {
                    'x': f'{x:.4f}', 'y': f'{y:.4f}',
                    'width': f'{rect_width:.4f}', 'height': f'{module_size:.4f}',
                    'fill': 'black'
                })
                
                col_idx += width
            else:
                col_idx += 1
    
    ET.SubElement(svg, 'rect', {
        'x': '0', 'y': '0',
        'width': str(qr_size_mm), 'height': str(qr_size_mm),
        'fill': 'none', 'stroke': BORDER_COLOR, 'stroke-width': BORDER_WIDTH
    })
    
    tree = ET.ElementTree(svg)
    tree.write(filename, encoding='UTF-8', xml_declaration=True)
    print(f"Saved: {filename}")


def qr_to_svg_path(qr_code, filename, qr_size_mm):
    """
    Convert QR code to SVG format using a single path element (most compact).
    
    Args:
        qr_code: QR code instance
        filename: Output SVG filename
        qr_size_mm: Size of the QR code in millimeters
    """
    matrix = qr_code.get_matrix()
    module_count = len(matrix)
    module_size = qr_size_mm / module_count
    
    svg = ET.Element('svg', {
        'xmlns': 'http://www.w3.org/2000/svg',
        'width': f'{qr_size_mm}mm',
        'height': f'{qr_size_mm}mm',
        'viewBox': f'0 0 {qr_size_mm} {qr_size_mm}',
        'version': '1.1'
    })
    
    ET.SubElement(svg, 'rect', {
        'x': '0', 'y': '0',
        'width': str(qr_size_mm), 'height': str(qr_size_mm),
        'fill': 'white'
    })
    
    path_data = []
    for row_idx, row in enumerate(matrix):
        for col_idx, module in enumerate(row):
            if module:
                x = col_idx * module_size
                y = row_idx * module_size
                path_data.append(f'M {x:.4f},{y:.4f}')
                path_data.append(f'h {module_size:.4f}')
                path_data.append(f'v {module_size:.4f}')
                path_data.append(f'h -{module_size:.4f}')
                path_data.append('z')
    
    if path_data:
        ET.SubElement(svg, 'path', {
            'd': ' '.join(path_data),
            'fill': 'black',
            'fill-rule': 'evenodd'
        })
    
    ET.SubElement(svg, 'rect', {
        'x': '0', 'y': '0',
        'width': str(qr_size_mm), 'height': str(qr_size_mm),
        'fill': 'none', 'stroke': BORDER_COLOR, 'stroke-width': BORDER_WIDTH
    })
    
    tree = ET.ElementTree(svg)
    tree.write(filename, encoding='UTF-8', xml_declaration=True)
    print(f"Saved: {filename}")


def qr_to_svg_dots(qr_code, filename, qr_size_mm):
    """
    Convert QR code to SVG format with round dots instead of squares.
    Special handling for finder patterns (alignment squares) with rounded corners.
    Optimized for KiCad import - no background or border.
    
    Args:
        qr_code: QR code instance
        filename: Output SVG filename
        qr_size_mm: Size of the QR code in millimeters
    """
    matrix = qr_code.get_matrix()
    module_count = len(matrix)
    module_size = qr_size_mm / module_count
    radius = module_size * 0.48
    finder_corner_radius = module_size * 0.5
    
    svg = ET.Element('svg', {
        'xmlns': 'http://www.w3.org/2000/svg',
        'width': f'{qr_size_mm}mm',
        'height': f'{qr_size_mm}mm',
        'viewBox': f'0 0 {qr_size_mm} {qr_size_mm}',
        'version': '1.1'
    })
    
    qr_group = ET.SubElement(svg, 'g', {'id': 'qr-code'})
    
    def is_in_finder_pattern(row, col):
        """Check if the position is within one of the three finder patterns."""
        if row < 7 and col < 7:
            return True
        if row < 7 and col >= module_count - 7:
            return True
        if row >= module_count - 7 and col < 7:
            return True
        return False
    
    def draw_finder_pattern(x_start, y_start):
        """Draw a complete finder pattern as a path (ring + center)."""
        outer_size = 7 * module_size
        inner_offset = module_size
        inner_size = 5 * module_size
        
        path_data = []
        r_outer = finder_corner_radius
        
        # Outer rectangle with rounded corners
        path_data.append(f'M {x_start + r_outer:.4f},{y_start:.4f}')
        path_data.append(f'L {x_start + outer_size - r_outer:.4f},{y_start:.4f}')
        path_data.append(f'Q {x_start + outer_size:.4f},{y_start:.4f} {x_start + outer_size:.4f},{y_start + r_outer:.4f}')
        path_data.append(f'L {x_start + outer_size:.4f},{y_start + outer_size - r_outer:.4f}')
        path_data.append(f'Q {x_start + outer_size:.4f},{y_start + outer_size:.4f} {x_start + outer_size - r_outer:.4f},{y_start + outer_size:.4f}')
        path_data.append(f'L {x_start + r_outer:.4f},{y_start + outer_size:.4f}')
        path_data.append(f'Q {x_start:.4f},{y_start + outer_size:.4f} {x_start:.4f},{y_start + outer_size - r_outer:.4f}')
        path_data.append(f'L {x_start:.4f},{y_start + r_outer:.4f}')
        path_data.append(f'Q {x_start:.4f},{y_start:.4f} {x_start + r_outer:.4f},{y_start:.4f}')
        path_data.append('Z')
        
        # Inner rectangle (counter-clockwise to create hole)
        path_data.append(f'M {x_start + inner_offset:.4f},{y_start + inner_offset:.4f}')
        path_data.append(f'L {x_start + inner_offset:.4f},{y_start + inner_offset + inner_size:.4f}')
        path_data.append(f'L {x_start + inner_offset + inner_size:.4f},{y_start + inner_offset + inner_size:.4f}')
        path_data.append(f'L {x_start + inner_offset + inner_size:.4f},{y_start + inner_offset:.4f}')
        path_data.append('Z')
        
        ET.SubElement(qr_group, 'path', {
            'd': ' '.join(path_data),
            'fill': 'black',
            'fill-rule': 'evenodd'
        })
        
        # Center black square (3x3)
        center_offset = 2 * module_size
        center_size = 3 * module_size
        center_radius = finder_corner_radius * 0.5
        
        ET.SubElement(qr_group, 'rect', {
            'x': f'{x_start + center_offset:.4f}',
            'y': f'{y_start + center_offset:.4f}',
            'width': f'{center_size:.4f}',
            'height': f'{center_size:.4f}',
            'rx': f'{center_radius:.4f}',
            'ry': f'{center_radius:.4f}',
            'fill': 'black'
        })
    
    # Draw the three finder patterns
    draw_finder_pattern(0, 0)
    draw_finder_pattern((module_count - 7) * module_size, 0)
    draw_finder_pattern(0, (module_count - 7) * module_size)
    
    # Mark finder pattern positions
    finder_patterns_drawn = set()
    for row in range(module_count):
        for col in range(module_count):
            if is_in_finder_pattern(row, col):
                finder_patterns_drawn.add((row, col))
    
    # Draw remaining modules as circles
    for row_idx, row in enumerate(matrix):
        for col_idx, module in enumerate(row):
            if module and (row_idx, col_idx) not in finder_patterns_drawn:
                cx = (col_idx + 0.5) * module_size
                cy = (row_idx + 0.5) * module_size
                ET.SubElement(qr_group, 'circle', {
                    'cx': f'{cx:.4f}',
                    'cy': f'{cy:.4f}',
                    'r': f'{radius:.4f}',
                    'fill': 'black'
                })
    
    tree = ET.ElementTree(svg)
    tree.write(filename, encoding='UTF-8', xml_declaration=True)
    print(f"Saved: {filename}")


def qr_to_svg_rounded_squares(qr_code, filename, qr_size_mm):
    """
    Convert QR code to SVG format with rounded square modules.
    
    Args:
        qr_code: QR code instance
        filename: Output SVG filename
        qr_size_mm: Size of the QR code in millimeters
    """
    matrix = qr_code.get_matrix()
    module_count = len(matrix)
    module_size = qr_size_mm / module_count
    corner_radius = module_size * 0.25
    
    svg = ET.Element('svg', {
        'xmlns': 'http://www.w3.org/2000/svg',
        'width': f'{qr_size_mm}mm',
        'height': f'{qr_size_mm}mm',
        'viewBox': f'0 0 {qr_size_mm} {qr_size_mm}',
        'version': '1.1'
    })
    
    ET.SubElement(svg, 'rect', {
        'x': '0', 'y': '0',
        'width': str(qr_size_mm), 'height': str(qr_size_mm),
        'fill': 'white'
    })
    
    qr_group = ET.SubElement(svg, 'g', {'id': 'qr-code'})
    
    for row_idx, row in enumerate(matrix):
        for col_idx, module in enumerate(row):
            if module:
                x = col_idx * module_size
                y = row_idx * module_size
                ET.SubElement(qr_group, 'rect', {
                    'x': f'{x:.4f}', 'y': f'{y:.4f}',
                    'width': f'{module_size:.4f}', 'height': f'{module_size:.4f}',
                    'rx': f'{corner_radius:.4f}', 'ry': f'{corner_radius:.4f}',
                    'fill': 'black'
                })
    
    ET.SubElement(svg, 'rect', {
        'x': '0', 'y': '0',
        'width': str(qr_size_mm), 'height': str(qr_size_mm),
        'fill': 'none', 'stroke': BORDER_COLOR, 'stroke-width': BORDER_WIDTH
    })
    
    tree = ET.ElementTree(svg)
    tree.write(filename, encoding='UTF-8', xml_declaration=True)
    print(f"Saved: {filename}")


# Style function mapping
STYLE_FUNCTIONS = {
    'filled': qr_to_svg_filled,
    'outline': qr_to_svg_outline,
    'merged': qr_to_svg_merged,
    'path': qr_to_svg_path,
    'dots': qr_to_svg_dots,
    'rounded': qr_to_svg_rounded_squares
}


# =============================================================================
# HTML PREVIEW GENERATION
# =============================================================================

def create_html_preview(output_dir, url, qr_size_mm):
    """Create an HTML file to preview all SVG files."""
    import glob
    svg_files = sorted(glob.glob(os.path.join(output_dir, "*.svg")))
    
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>QR Code SVG Preview</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }}
        .header {{
            text-align: center;
            color: white;
            margin-bottom: 30px;
        }}
        h1 {{
            margin: 0;
            font-size: 2.5em;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }}
        .info {{
            margin-top: 10px;
            font-size: 0.9em;
            opacity: 0.95;
        }}
        .info code {{
            background: rgba(255,255,255,0.2);
            padding: 2px 6px;
            border-radius: 3px;
        }}
        .container {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }}
        .qr-card {{
            background: white;
            border-radius: 12px;
            padding: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            text-align: center;
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }}
        .qr-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 15px 40px rgba(0,0,0,0.3);
        }}
        .qr-card img, .qr-card object {{
            width: 100%;
            max-width: 200px;
            height: auto;
            border: 2px solid #f0f0f0;
            border-radius: 8px;
            background: white;
        }}
        .qr-title {{
            margin-top: 15px;
            font-size: 0.85em;
            color: #666;
            word-break: break-all;
            font-family: 'Courier New', monospace;
        }}
        .badges {{
            margin-top: 10px;
            display: flex;
            justify-content: center;
            gap: 5px;
            flex-wrap: wrap;
        }}
        .error-level {{
            padding: 3px 10px;
            border-radius: 12px;
            font-size: 0.75em;
            font-weight: bold;
            text-transform: uppercase;
        }}
        .level-L {{ background-color: #d4edda; color: #155724; }}
        .level-M {{ background-color: #d1ecf1; color: #0c5460; }}
        .level-Q {{ background-color: #fff3cd; color: #856404; }}
        .level-H {{ background-color: #f8d7da; color: #721c24; }}
        .style-badge {{
            padding: 3px 10px;
            border-radius: 12px;
            font-size: 0.75em;
            background-color: #e9ecef;
            color: #495057;
            text-transform: capitalize;
        }}
        .download-link {{
            display: inline-block;
            margin-top: 10px;
            padding: 5px 15px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            text-decoration: none;
            border-radius: 20px;
            font-size: 0.8em;
            transition: opacity 0.3s ease;
        }}
        .download-link:hover {{
            opacity: 0.8;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>QR Code SVG Preview</h1>
        <div class="info">
            <p>Generated QR codes for:</p>
            <code>{url}</code>
            <p>Size: {qr_size_mm}mm × {qr_size_mm}mm | Format: SVG (Scalable Vector Graphics)</p>
        </div>
    </div>
    
    <div class="container">
"""
    
    for svg_path in svg_files:
        filename = os.path.basename(svg_path)
        name_parts = filename.replace('.svg', '').split('_')
        
        if len(name_parts) >= 4:
            level = name_parts[2]
            style = name_parts[3]
        else:
            level = 'Unknown'
            style = 'Unknown'
        
        level_desc = {'L': '7%', 'M': '15%', 'Q': '25%', 'H': '30%'}.get(level, '')
        
        html_content += f"""
        <div class="qr-card">
            <object data="{filename}" type="image/svg+xml" width="200" height="200">
                <img src="{filename}" alt="{filename}">
            </object>
            <div class="qr-title">{filename}</div>
            <div class="badges">
                <span class="error-level level-{level}">{level}: {level_desc}</span>
                <span class="style-badge">{style}</span>
            </div>
            <a href="{filename}" download class="download-link">Download SVG</a>
        </div>
"""
    
    html_content += """
    </div>
</body>
</html>
"""
    
    html_path = os.path.join(output_dir, "preview.html")
    with open(html_path, 'w') as f:
        f.write(html_content)


# =============================================================================
# FILE COPYING TO PRODUCT DIRECTORY
# =============================================================================

def copy_qr_to_product_directory(svg_source, product_config):
    """
    Copy the selected QR code to the product's PCB directory.
    
    Args:
        svg_source: Path to the source SVG file
        product_config: Product configuration dictionary
    
    Raises:
        FileNotFoundError: If the hardware version directory doesn't exist
    """
    project_dir = product_config['project_directory']
    hw_version = product_config['hardware_version']
    
    # Build paths
    pcb_hw_dir = os.path.join(project_dir, 'PCB', hw_version)
    qr_code_dir = os.path.join(pcb_hw_dir, 'QR_code')
    
    # Check if hardware version directory exists
    if not os.path.isdir(pcb_hw_dir):
        raise FileNotFoundError(
            f"Hardware version directory does not exist: {pcb_hw_dir}\n"
            f"Please ensure the PCB/{hw_version}/ folder exists in the project directory."
        )
    
    # Create QR_code directory if it doesn't exist
    os.makedirs(qr_code_dir, exist_ok=True)
    
    # Copy the file
    dest_filename = os.path.basename(svg_source)
    dest_path = os.path.join(qr_code_dir, dest_filename)
    shutil.copy2(svg_source, dest_path)
    
    print(f"\nCopied QR code to: {dest_path}")
    return dest_path


# =============================================================================
# MAIN PROGRAM
# =============================================================================

def select_product(config):
    """
    Display product selection menu and get user choice.
    
    Args:
        config: Configuration dictionary
    
    Returns:
        tuple: (product_key, product_config)
    """
    products = config['products']
    product_keys = list(products.keys())
    
    print("\n" + "=" * 60)
    print("QR Code Generator - Product Selection")
    print("=" * 60)
    
    for i, key in enumerate(product_keys, 1):
        product = products[key]
        print(f"  {i}. {product['name']} (v{product['hardware_version']})")
    
    print()
    
    while True:
        try:
            choice = input("Select a product (enter number): ").strip()
            index = int(choice) - 1
            if 0 <= index < len(product_keys):
                selected_key = product_keys[index]
                return selected_key, products[selected_key]
            else:
                print(f"Please enter a number between 1 and {len(product_keys)}")
        except ValueError:
            print("Please enter a valid number")


def generate_qr_codes(product_key, product_config, defaults):
    """
    Generate all QR code variations for a product.
    
    Args:
        product_key: Key name of the product
        product_config: Product configuration
        defaults: Default configuration values
    
    Returns:
        tuple: (output_dir, grid_sizes) where grid_sizes is a dict mapping level to grid size
    """
    # Build URL
    url = build_url(product_config, defaults)
    
    # Get QR code size
    qr_size_mm = product_config.get('qr_size_mm', defaults.get('qr_size_mm', 10))
    
    # Create output directory
    if product_key == "RS485_Adapter":
        output_dir = OUTPUT_DIR_PREFIX
    else:
        output_dir = f"{OUTPUT_DIR_PREFIX}_{product_key}"
    
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"\nGenerating QR codes in SVG format")
    print(f"Product: {product_config['name']}")
    print(f"Encoded URL: {url}")
    print(f"QR code size: {qr_size_mm}mm x {qr_size_mm}mm")
    print("-" * 60)
    
    # Track grid sizes for each error level
    grid_sizes = {}
    
    # Generate all styles for all error correction levels
    for level_name, (level, description) in ERROR_LEVELS.items():
        print(f"\nGenerating QR codes with {description}...")
        
        qr = create_qr_code(url, level)
        matrix = qr.get_matrix()
        grid_size = len(matrix)
        grid_sizes[level_name] = grid_size
        
        print(f"  Grid size: {grid_size}x{grid_size} modules")
        
        for style_name, style_func in STYLE_FUNCTIONS.items():
            filename = os.path.join(output_dir, f"qr_code_{level_name}_{style_name}.svg")
            style_func(qr, filename, qr_size_mm)
    
    # Create HTML preview
    create_html_preview(output_dir, url, qr_size_mm)
    print(f"\nHTML preview created: {output_dir}/preview.html")
    
    return output_dir, grid_sizes


def validate_grid_size(expected_grid_size, actual_grid_size, level_name):
    """
    Validate the QR code grid size against expected value.
    
    Args:
        expected_grid_size: Expected size (int or "any")
        actual_grid_size: Actual grid size from generated QR code
        level_name: Error correction level name for error message
    
    Returns:
        bool: True if valid, raises error if invalid
    
    Raises:
        ValueError: If grid size doesn't match expected value
    """
    if expected_grid_size == "any":
        print(f"  Grid size for {level_name}: {actual_grid_size}x{actual_grid_size} modules")
        return True
    
    expected = int(expected_grid_size)
    if actual_grid_size != expected:
        raise ValueError(
            f"Grid size mismatch for error level {level_name}!\n"
            f"  Expected: {expected}x{expected} modules\n"
            f"  Actual: {actual_grid_size}x{actual_grid_size} modules\n"
            f"  The URL may be too long for the specified grid size, or expected_grid_size needs adjustment."
        )
    
    print(f"  Grid size for {level_name}: {actual_grid_size}x{actual_grid_size} modules (matches expected)")
    return True


def select_qr_to_copy(output_dir, product_config, grid_sizes, defaults):
    """
    Let user select which QR code to copy to the product directory.
    
    Args:
        output_dir: Directory containing generated QR codes
        product_config: Product configuration
        grid_sizes: Dictionary mapping error levels to grid sizes
        defaults: Default configuration values
    
    Returns:
        str: Path to the copied file, or None if user skips
    """
    # Get configured type and style
    qr_type = product_config.get('qr_type', defaults.get('qr_type', 'L'))
    qr_style = product_config.get('qr_style', defaults.get('qr_style', 'dots'))
    expected_grid_size = product_config.get('expected_grid_size', defaults.get('expected_grid_size', 'any'))
    
    # Build expected filename
    default_filename = f"qr_code_{qr_type}_{qr_style}.svg"
    default_path = os.path.join(output_dir, default_filename)
    
    print("\n" + "=" * 60)
    print("Copy QR Code to Product Directory")
    print("=" * 60)
    print(f"Default selection (from config): {default_filename}")
    print(f"Expected grid size: {expected_grid_size}")
    print(f"Target: {product_config['project_directory']}PCB/{product_config['hardware_version']}/QR_code/")
    print()
    
    # Ask user for confirmation or custom selection
    print("Options:")
    print("  1. Use default selection")
    print("  2. Choose different type/style")
    print("  3. Skip copying")
    print()
    
    while True:
        choice = input("Enter choice (1/2/3): ").strip()
        
        if choice == '1':
            # Validate grid size for the selected error level
            try:
                validate_grid_size(expected_grid_size, grid_sizes[qr_type], qr_type)
            except ValueError as e:
                print(f"\nError: {e}")
                return None
            
            # Use default
            if os.path.exists(default_path):
                try:
                    return copy_qr_to_product_directory(default_path, product_config)
                except FileNotFoundError as e:
                    print(f"\nError: {e}")
                    return None
            else:
                print(f"Error: Default file not found: {default_path}")
                return None
        
        elif choice == '2':
            # Custom selection
            print("\nAvailable error correction levels:")
            for level in ERROR_LEVELS.keys():
                grid = grid_sizes.get(level, '?')
                print(f"  - {level} (grid: {grid}x{grid})")
            selected_level = input("Enter level (L/M/Q/H): ").strip().upper()
            
            if selected_level not in ERROR_LEVELS:
                print("Invalid level. Using L.")
                selected_level = 'L'
            
            # Validate grid size for the selected error level
            try:
                validate_grid_size(expected_grid_size, grid_sizes[selected_level], selected_level)
            except ValueError as e:
                print(f"\nError: {e}")
                return None
            
            print("\nAvailable styles:")
            for style in QR_STYLES:
                print(f"  - {style}")
            selected_style = input("Enter style: ").strip().lower()
            
            if selected_style not in QR_STYLES:
                print("Invalid style. Using dots.")
                selected_style = 'dots'
            
            custom_filename = f"qr_code_{selected_level}_{selected_style}.svg"
            custom_path = os.path.join(output_dir, custom_filename)
            
            if os.path.exists(custom_path):
                try:
                    return copy_qr_to_product_directory(custom_path, product_config)
                except FileNotFoundError as e:
                    print(f"\nError: {e}")
                    return None
            else:
                print(f"Error: File not found: {custom_path}")
                return None
        
        elif choice == '3':
            print("Skipping copy to product directory.")
            return None
        
        else:
            print("Please enter 1, 2, or 3")


def main():
    """Main function to generate QR codes."""
    # Load configuration
    try:
        config = load_config()
    except FileNotFoundError:
        print(f"Error: Configuration file '{CONFIG_FILE}' not found.")
        print("Please ensure the config file exists in the same directory as this script.")
        return
    except tomllib.TOMLDecodeError as e:
        print(f"Error: Invalid TOML in configuration file: {e}")
        return
    
    defaults = config.get('defaults', {})
    
    # Select product
    product_key, product_config = select_product(config)
    
    print(f"\nSelected: {product_config['name']}")
    
    # Generate QR codes
    output_dir, grid_sizes = generate_qr_codes(product_key, product_config, defaults)
    
    print("\n" + "=" * 60)
    print("Generation complete!")
    print(f"Files saved in: {output_dir}/")
    print("\nGenerated styles:")
    for style in QR_STYLES:
        print(f"  - {style}")
    print("\nError correction levels and grid sizes:")
    for level, grid in grid_sizes.items():
        print(f"  - {level}: {grid}x{grid} modules")
    print("\nSVG files can be:")
    print("  - Viewed in any web browser")
    print("  - Imported into CAD/design software")
    print("  - Edited in vector graphics programs")
    print("  - Scaled to any size without quality loss")
    
    # Print command to open HTML preview
    preview_path = os.path.join(output_dir, "preview.html")
    print(f"\nTo view the preview, run:")
    print(f"  open {preview_path}")
    
    # Copy to product directory
    select_qr_to_copy(output_dir, product_config, grid_sizes, defaults)


if __name__ == "__main__":
    main()