from PIL import Image, ImageDraw, ImageFont

def wrap_text(draw, text, font, max_width):
    """Teilt Text in mehrere Zeilen, wenn er zu breit ist."""
    words = text.split()
    lines = []
    line = ""
    for word in words:
        test_line = f"{line} {word}".strip()
        if draw.textlength(test_line, font=font) <= max_width:
            line = test_line
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def create_schedule_image(events, filename="spielplan.png", logo_path=None):
    # Layout
    width = 800
    margin = 40
    line_height = 40
    bg_color = "black"
    text_color = "white"
    date_color = "#33CCFF"

    # Fonts
    font_date = ImageFont.truetype("DejaVuSans-Bold.ttf", 36)
    font_event = ImageFont.truetype("DejaVuSans.ttf", 28)

    # Höhe berechnen
    dummy_img = Image.new("RGB", (width, 200))
    dummy_draw = ImageDraw.Draw(dummy_img)
    total_height = margin
    current_date = None
    for event in events:
        event_date = event["start"].date()
        if event_date != current_date:
            total_height += line_height
            current_date = event_date

        line = f"{event['start'].strftime('%H:%M')} {event['summary']} ({event['team']})"
        wrapped = wrap_text(dummy_draw, line, font_event, width - 2 * margin - 40)
        total_height += line_height * len(wrapped)

    total_height += margin

    # Bild anlegen
    img = Image.new("RGB", (width, total_height), bg_color)
    draw = ImageDraw.Draw(img)

    # Logo optional einfügen
    if logo_path:
        try:
            logo = Image.open(logo_path).convert("RGBA")
            logo.thumbnail((120, 120))
            img.paste(logo, (width - margin - logo.width, margin), logo)
        except Exception as e:
            print("Logo konnte nicht geladen werden:", e)

    # Inhalte zeichnen
    y = margin
    current_date = None
    row_index = 0

    for event in events:
        event_date = event["start"].date()
        if event_date != current_date:
            date_str = event["start"].strftime("%a %d.%m.")
            draw.text((margin, y), date_str, font=font_date, fill=date_color)
            y += line_height
            current_date = event_date

        # Text umbrechen
        time_str = event["start"].strftime("%H:%M")
        line = f"{time_str} {event['summary']} ({event['team']})"
        wrapped = wrap_text(draw, line, font_event, width - 2 * margin - 40)

        # Blockhöhe für komplettes Spiel
        block_height = line_height * len(wrapped)
        stripe_color = "#222" if row_index % 2 == 0 else "#333"
        draw.rectangle([(margin, y), (width - margin, y + block_height)], fill=stripe_color)

        # Text zeichnen
        ty = y
        for wline in wrapped:
            draw.text((margin + 20, ty + 5), wline, font=font_event, fill=text_color)
            ty += line_height

        y += block_height
        row_index += 1

    # Speichern
    img.save(filename)
    print(f"Spielplan gespeichert als {filename}")

