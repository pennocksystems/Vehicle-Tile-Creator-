import pandas as pd
from PIL import Image, ImageDraw, ImageFont
import requests
from io import BytesIO
import os

# Load CSV data
csv_file = 'cars.csv'  # <-- update with your CSV file name
df = pd.read_csv(csv_file)

# Create output folder
output_dir = 'tiles'
os.makedirs(output_dir, exist_ok=True)

# Load fonts
font_title = ImageFont.truetype("arialbd.ttf", 28)  # Bold title
font_small = ImageFont.truetype("arial.ttf", 20)

def download_image(url):
    response = requests.get(url)
    return Image.open(BytesIO(response.content)).convert("RGB")

def create_tile(row):
    # Car details
    make = row['Make']
    model = row['Model']
    trim = row.get('Trim', '')
    year = str(row['Year'])
    location = f"{row['City']}, {row['State']}"
    miles_int = int(row['Mileage'])
    miles = f"{miles_int:,}"
    price = str(row['Price'])
    condition = row.get('Condition', '')
    sold = row.get('Sold', '').strip().lower() == 'yes'

    # Load and resize image
    image = download_image(row['ImageURL']).resize((225, 300))

    # Create new canvas
    canvas = Image.new("RGB", (450, 300), "white")
    canvas.paste(image, (0, 0))
    draw = ImageDraw.Draw(canvas)

    # Fonts (smaller)
    font_title_small = ImageFont.truetype("arialbd.ttf", 16)
    font_small = ImageFont.truetype("arial.ttf", 12)

    if sold:
        banner_size = 80  # Size of triangle

        # Draw the orange triangle directly on the canvas
        triangle = [(0, 0), (banner_size, 0), (0, banner_size)]
        draw.polygon(triangle, fill="orange")

        # Create transparent RGBA image for the text
        sold_text_img = Image.new("RGBA", (banner_size, banner_size), (255, 0, 0, 0))
        sold_draw = ImageDraw.Draw(sold_text_img)

        # SOLD text
        text = "SOLD"
        bbox = font_title_small.getbbox(text)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        text_x = (banner_size - text_w) // 2
        text_y = (banner_size - text_h) // 2
        sold_draw.text((text_x, text_y), text, font=font_title_small, fill="white")

        # Rotate the text image (about -45 degrees to align with triangle)
        rotated_text = sold_text_img.rotate(45, expand=True)

        # Paste it with slight offset so it aligns well inside the triangle
        canvas.paste(rotated_text, (-30, -30), rotated_text)

    # Right section background
    draw.rectangle([(225, 0), (450, 300)], fill="#e9f1f3")

    # Title
    title = f"{make} {model} {trim}".strip()
    draw.text((255, 10), title, font=font_title_small, fill="#007fa3")


    # Price tag (shortened and shifted right)
    offset = 40  # how far to shift everything horizontally

    # Rectangle (shifted right)
    draw.rectangle([(235 + offset, 40), (330 + offset, 65)], fill="#00a5c9")

    # Triangle notch (shifted right)
    draw.polygon([(235 + offset, 40), (225 + offset, 52), (235 + offset, 65)], fill="#00a5c9")

    # Price text (shifted right)
    draw.text((245 + offset, 44), f"${price}", font=font_title_small, fill="white")

    # Condition
    draw.text((290, 80), "Condition:", font=font_small, fill="#00a5c9")
    x, y = 250, 100
    line_height = 16
    for line in condition.split("\n"):
        bullet_line = "• " + line.strip()
        draw.text((x, y), bullet_line, font=font_small, fill="black")
        y += line_height

    # Footer - draw location, year, mileage separately with bold font
    x = 250
    y = 260
    spacing = 10  # space between text parts

    # Bold font for footer parts
    font_footer_bold = ImageFont.truetype("arialbd.ttf", 12)
    font_footer_regular = font_small  # regular smaller font

    # Draw location (bold)
    draw.text((x, y), location, font=font_footer_bold, fill="#007fa3")
    x += draw.textbbox((x, y), location, font=font_footer_bold)[2] - draw.textbbox((x, y), location, font=font_footer_bold)[0]

    # Draw separator " | " (regular font)
    sep1 = " | "
    draw.text((x, y), sep1, font=font_footer_regular, fill="#007fa3")
    x += draw.textbbox((x, y), sep1, font=font_footer_regular)[2] - draw.textbbox((x, y), sep1, font=font_footer_regular)[0]

    # Draw year (bold)
    draw.text((x, y), year, font=font_footer_bold, fill="#007fa3")
    x += draw.textbbox((x, y), year, font=font_footer_bold)[2] - draw.textbbox((x, y), year, font=font_footer_bold)[0]

    # Draw separator " | " (regular font)
    sep2 = " | "
    draw.text((x, y), sep2, font=font_footer_regular, fill="#007fa3")
    x += draw.textbbox((x, y), sep2, font=font_footer_regular)[2] - draw.textbbox((x, y), sep2, font=font_footer_regular)[0]

    # Draw mileage (bold)
    mileage_text = f"{miles} mi"
    draw.text((x, y), mileage_text, font=font_footer_bold, fill="#007fa3")

    # Save final image
    filename = f"{make}_{model}_{year}.jpg".replace(" ", "_")
    canvas.save(os.path.join(output_dir, filename))

# Loop through each row and create tile
for index, row in df.iterrows():
    try:
        create_tile(row)
        print(f"✅ Tile created for {row['Make']} {row['Model']}")
    except Exception as e:
        print(f"❌ Error with row {index}: {e}")