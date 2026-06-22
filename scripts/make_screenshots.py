import os
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def get_tree_text(path, prefix=""):
    lines = []
    # Only list files/dirs up to 3 levels deep to prevent huge images
    items = sorted(os.listdir(path))
    items = [i for i in items if not i.startswith(".") and i != "__pycache__"]
    
    for idx, item in enumerate(items):
        is_last = (idx == len(items) - 1)
        connector = "└── " if is_last else "├── "
        full_path = os.path.join(path, item)
        
        if os.path.isdir(full_path):
            lines.append(f"{prefix}{connector}{item}/")
            new_prefix = prefix + ("    " if is_last else "│   ")
            lines.extend(get_tree_text(full_path, new_prefix))
        else:
            lines.append(f"{prefix}{connector}{item}")
            
    return lines

def create_image_from_text(title, lines, output_path):
    # Try to load a monospace font from Windows Fonts
    font_path = r"C:\Windows\Fonts\consola.ttf"
    if os.path.exists(font_path):
        font = ImageFont.truetype(font_path, 16)
        title_font = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 20)
    else:
        font = ImageFont.load_default()
        title_font = ImageFont.load_default()
        
    line_height = 24
    padding = 20
    
    # Calculate dimensions
    max_w = 800
    for line in lines:
        # crude length estimate
        max_w = max(max_w, len(line) * 10 + 2 * padding)
        
    h = len(lines) * line_height + 100
    
    # Create image with dark terminal theme
    img = Image.new("RGB", (max_w, h), color=(30, 30, 30))
    draw = ImageDraw.Draw(img)
    
    # Draw title bar
    draw.rectangle([0, 0, max_w, 40], fill=(45, 45, 45))
    draw.text((padding, 10), title, fill=(200, 200, 200), font=title_font)
    
    # Draw text lines
    for idx, line in enumerate(lines):
        y = 50 + idx * line_height
        draw.text((padding, y), line, fill=(240, 240, 240), font=font)
        
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path)
    print(f"Generated screenshot: {output_path}")

def main():
    root = Path(__file__).resolve().parents[1]
    _lakehouse = root / "_lakehouse"
    
    # 1. Generate tree screenshot
    tree_lines = ["_lakehouse/"]
    tree_lines.extend(get_tree_text(str(_lakehouse)))
    create_image_from_text(
        "Terminal - tree _lakehouse/",
        tree_lines,
        str(root / "submission" / "screenshots" / "tree_lakehouse.png")
    )
    
    # 2. Generate delta log screenshot
    log_file = _lakehouse / "scratch" / "users_delta" / "_delta_log" / "00000000000000000000.json"
    if log_file.exists():
        with open(log_file, "r") as f:
            lines = f.readlines()
        
        # Pretty print JSON rows
        pretty_lines = []
        for line in lines:
            try:
                pretty_lines.append(json.dumps(json.loads(line), indent=2))
            except Exception:
                pretty_lines.append(line)
        
        # Split single multiline JSONs into lines
        formatted_lines = []
        for pline in pretty_lines:
            formatted_lines.extend(pline.splitlines())
            formatted_lines.append("-" * 60) # Divider between log lines
            
        create_image_from_text(
            "File Content - _delta_log/00000000000000000000.json",
            formatted_lines,
            str(root / "submission" / "screenshots" / "delta_log.png")
        )

if __name__ == "__main__":
    main()
