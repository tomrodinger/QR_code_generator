# QR Code to SVG Generator

A unified, configurable QR code generator that creates SVG files for multiple hardware products. The generated QR codes link to product documentation/resources and can be imported into PCB design software like KiCad.

## Features

- **Multi-product support** via TOML configuration
- **Multiple QR code styles**: filled, outline, merged, path, dots, rounded
- **All error correction levels**: L (7%), M (15%), Q (25%), H (30%)
- **Configurable QR code size** in millimeters
- **Auto URL generation** from product short ID + hardware version + suffix
- **Grid size validation** to ensure QR code matches expected dimensions
- **Automatic file copying** to product PCB directories
- **HTML preview** for easy visual comparison of all generated codes

## Prerequisites

- Python 3.11+ (for built-in `tomllib` support)
- Virtual environment with required packages

## Installation

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install qrcode
```

## Usage

```bash
# Activate the virtual environment
source venv/bin/activate

# Run the generator
python qr_to_svg.py
```

The program will:
1. Display a menu to select a product
2. Generate QR codes in all styles and error correction levels
3. Print the grid size for each error level
4. Offer to copy the configured QR code to the product's PCB directory
5. Display the command to open the HTML preview

## Configuration

Edit `products_config.toml` to configure products:

```toml
[products.RS485_Adapter]
name = "RS485 Adapter"          # Display name
short_id = "M17"                # Short identifier for URL
hardware_version = "1.2"        # Hardware version
url_suffix = "G000000000_..."   # Optional URL suffix
url = "auto"                    # "auto" or explicit URL
qr_size_mm = 10                 # QR code size in mm
project_directory = "/path/to/project/"  # Project root
qr_type = "L"                   # Default error level (L/M/Q/H)
qr_style = "dots"               # Default style
expected_grid_size = 29         # Expected grid size (or "any")
```

### URL Generation

When `url = "auto"`, the URL is built as:
```
{base_url}{short_id}_{hardware_version}[_{url_suffix}]
```

Example: `http://9o.at/M17_1.2_G000000000_kkkkkkkkkkkkkkkkkkkkk`

### Grid Size Validation

Set `expected_grid_size` to:
- A number (e.g., `29`) to validate the QR code has exactly that grid size
- `"any"` to skip validation and just report the actual size

## Output Structure

Generated files are saved to:
- `qr_codes_svg/` for RS485_Adapter (default)
- `qr_codes_svg_{ProductName}/` for other products

Each directory contains:
- SVG files: `qr_code_{L|M|Q|H}_{style}.svg`
- HTML preview: `preview.html`

## Copying to Product Directory

When you choose to copy a QR code, it's placed in:
```
{project_directory}/PCB/{hardware_version}/QR_code/
```

The program will:
- **Error** if `PCB/{hardware_version}/` doesn't exist
- **Create** `QR_code/` folder if it doesn't exist

## QR Code Styles

| Style | Description |
|-------|-------------|
| `filled` | Solid black squares |
| `outline` | Square outlines only |
| `merged` | Horizontally merged adjacent modules |
| `path` | Single SVG path (most compact) |
| `dots` | Circular dots with rounded finder patterns (KiCad optimized) |
| `rounded` | Rounded corner squares |

## Deprecated Files

The following product-specific scripts are now deprecated:
- `qr_to_svg_RS485_Adapter.py`
- `qr_to_svg_RS485_Controller.py`
- `qr_to_svg_RS485_Converter.py`

Use `qr_to_svg.py` instead.