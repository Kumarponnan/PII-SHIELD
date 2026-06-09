import os
from PIL import Image, ImageDraw

def create_icon(size, active=True):
    # Create an image with transparent background
    img = Image.new('RGBA', (size, size), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    
    # Shield shape coordinates relative to size
    # Let's draw a nice shield
    margin = size // 8
    top = margin
    bottom = size - margin
    left = margin
    right = size - margin
    mid_x = size // 2
    
    # Shield points:
    # 1. Top left
    # 2. Top right
    # 3. Middle right curve start
    # 4. Bottom point
    # 5. Middle left curve start
    points = [
        (left + (right-left)//4, top),
        (right - (right-left)//4, top),
        (right, top + (bottom-top)//3),
        (mid_x, bottom),
        (left, top + (bottom-top)//3)
    ]
    
    # Background color
    if active:
        # Deep blue-purple gradient base or solid
        bg_color = (79, 70, 229, 255) # Indigo
        emblem_color = (253, 224, 71, 255) # Golden yellow
    else:
        bg_color = (107, 114, 128, 255) # Gray
        emblem_color = (209, 213, 219, 255) # Light gray
        
    # Draw outer shield shadow or border
    draw.polygon(points, fill=bg_color)
    
    # Draw a smaller shield inside
    inner_margin = max(1, size // 16)
    inner_points = [
        (points[0][0], points[0][1] + inner_margin),
        (points[1][0], points[1][1] + inner_margin),
        (points[2][0] - inner_margin, points[2][1]),
        (points[3][0], points[3][1] - inner_margin),
        (points[4][0] + inner_margin, points[4][1])
    ]
    
    # Draw inner shield or line
    draw.polygon(inner_points, fill=None, outline=emblem_color, width=max(1, size//24))
    
    # Draw checkmark inside inner shield to represent protection
    # Let's define checkmark coordinates
    # Just draw a simple checkmark or letter 'P'
    cx = mid_x
    cy = size // 2
    if size >= 48:
        # Draw nice checkmark
        # Start at left-mid, go down to bottom-mid, then up to top-right
        cw = size // 8
        draw.line([
            (cx - cw, cy),
            (cx - cw//3, cy + cw),
            (cx + cw, cy - cw)
        ], fill=emblem_color, width=max(2, size//16))
    
    return img

def main():
    os.makedirs('extension/images', exist_ok=True)
    
    # Generate sizes
    sizes = [16, 48, 128]
    for size in sizes:
        img = create_icon(size, active=True)
        img.save(f'extension/images/icon-{size}.png')
        
    # Generate background active/inactive icons
    create_icon(128, active=True).save('extension/images/icon-active-128.png')
    create_icon(128, active=False).save('extension/images/icon-inactive-128.png')
    
    print("Successfully generated all extension icons!")

if __name__ == '__main__':
    main()
