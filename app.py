import os
import io
import base64
import socket
import textwrap
from flask import Flask, render_template, request
from PIL import Image, ImageDraw, ImageFont

app = Flask(__name__)

def draw_text_with_outline(draw, text, position, font):
    x, y = position
    outline_range = max(2, int(font.size / 15))
    for adj_x in range(-outline_range, outline_range + 1):
        for adj_y in range(-outline_range, outline_range + 1):
            draw.text((x + adj_x, y + adj_y), text, font=font, fill="black")
    draw.text((x, y), text, font=font, fill="white")

def fit_text(draw, text, max_width, max_height, font_path):
    text = text.upper().strip()
    # Razdelimo daljši tekst v več vrstic (približno 22 znakov na vrstico)
    wrapped_text = textwrap.fill(text, width=22)
    
    # Začnemo z večjo pisavo in jo manjšamo, dokler ne gre v okvir
    font_size = int(max_width / 9)
    min_font_size = 14
    
    while font_size >= min_font_size:
        try:
            font = ImageFont.truetype(font_path, font_size)
        except IOError:
            font = ImageFont.load_default()
            return wrapped_text, font
            
        bbox = draw.multiline_textbbox((0, 0), wrapped_text, font=font, align="center")
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Preverimo, ali se celoten tekst prilega širini (90% slike) in višini (35% slike)
        if text_width <= max_width * 0.90 and text_height <= max_height * 0.35:
            return wrapped_text, font
            
        font_size -= 2

    return wrapped_text, font

def draw_centered_multiline(draw, text, img_width, start_y, font):
    lines = text.split('\n')
    current_y = start_y
    line_spacing = int(font.size * 0.15)
    
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        line_width = bbox[2] - bbox[0]
        line_height = bbox[3] - bbox[1]
        x = (img_width - line_width) / 2
        draw_text_with_outline(draw, line, (x, current_y), font)
        current_y += line_height + line_spacing

def create_meme(image_file, top_text, bottom_text):
    img = Image.open(image_file).convert("RGB")
    
    max_width = 800
    if img.width > max_width:
        ratio = max_width / float(img.width)
        new_height = int(float(img.height) * ratio)
        img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)

    draw = ImageDraw.Draw(img)
    width, height = img.size
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

    # Zgornji tekst
    if top_text:
        wrapped_top, font_top = fit_text(draw, top_text, width, height, font_path)
        draw_centered_multiline(draw, wrapped_top, width, 15, font_top)

    # Spodnji tekst
    if bottom_text:
        wrapped_bottom, font_bottom = fit_text(draw, bottom_text, width, height, font_path)
        bbox = draw.multiline_textbbox((0, 0), wrapped_bottom, font=font_bottom, align="center")
        total_height = bbox[3] - bbox[1]
        # Upoštevamo še razmik med vrsticami
        num_lines = len(wrapped_bottom.split('\n'))
        total_height += (num_lines - 1) * int(font_bottom.size * 0.15)
        
        start_y = height - total_height - 25
        draw_centered_multiline(draw, wrapped_bottom, width, start_y, font_bottom)

    img_io = io.BytesIO()
    img.save(img_io, 'JPEG', quality=90)
    img_io.seek(0)
    return base64.b64encode(img_io.getvalue()).decode('utf-8')

@app.route('/', methods=['GET', 'POST'])
def index():
    meme_data = None
    container_id = socket.gethostname()
    
    if request.method == 'POST':
        if 'image' in request.files and request.files['image'].filename != '':
            image_file = request.files['image']
            top_text = request.form.get('top_text', '')
            bottom_text = request.form.get('bottom_text', '')
            meme_data = create_meme(image_file, top_text, bottom_text)
            
    return render_template('index.html', meme_data=meme_data, container_id=container_id)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
