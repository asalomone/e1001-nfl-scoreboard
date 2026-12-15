import os
import textwrap
from datetime import datetime, timezone, timedelta
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 800, 480
EST = timezone(timedelta(hours=-5))
OUTPUT_PATH = "docs/bible_verse.png"

# 30 short, concrete verses tailored for ages 4 and 6
VERSES_30_DAYS = [
    {"ref": "Psalm 56:3", "verse": "When I am afraid, I put my trust in you.", "note": "Whenever you feel scared, God is right beside you."},
    {"ref": "1 John 4:19", "verse": "We love because he first loved us.", "note": "God loved us first, so we can share love with others."},
    {"ref": "Genesis 1:1", "verse": "In the beginning God created the heavens and the earth.", "note": "God made the whole world—stars, oceans, animals, and you!"},
    {"ref": "Ephesians 4:32", "verse": "Be kind and compassionate to one another.", "note": "Use gentle words, share your toys, and help a friend."},
    {"ref": "Psalm 139:14", "verse": "I praise you because I am fearfully and wonderfully made.", "note": "God designed you carefully and made you special."},
    {"ref": "Luke 6:31", "verse": "Do to others as you would have them do to you.", "note": "Treat everyone the exact way you want to be treated."},
    {"ref": "Psalm 118:24", "verse": "This is the day that the Lord has made; let us rejoice and be glad in it.", "note": "Today is a gift from God—let's enjoy it with a happy heart!"},
    {"ref": "Proverbs 3:5", "verse": "Trust in the Lord with all your heart.", "note": "Even when things feel tricky, we can trust God's plan."},
    {"ref": "Philippians 4:13", "verse": "I can do all this through him who gives me strength.", "note": "Jesus gives us courage and strength to do hard things."},
    {"ref": "Psalm 119:105", "verse": "Your word is a lamp for my feet, a light on my path.", "note": "The Bible works like a flashlight showing us the right way to go."},
    {"ref": "Colossians 3:20", "verse": "Children, obey your parents in everything, for this pleases the Lord.", "note": "Listening to Mom and Dad makes God smile."},
    {"ref": "1 John 4:8", "verse": "Whoever does not love does not know God, because God is love.", "note": "Love is who God is, and He fills our hearts with it."},
    {"ref": "Joshua 1:9", "verse": "Be strong and courageous. Do not be afraid, for the Lord your God will be with you wherever you go.", "note": "At home, at school, or anywhere—you are never alone."},
    {"ref": "Psalm 150:6", "verse": "Let everything that has breath praise the Lord!", "note": "Every living thing can sing and thank God for His goodness."},
    {"ref": "Matthew 5:14", "verse": "You are the light of the world.", "note": "Your kindness shines brightly for everyone around you to see."},
    {"ref": "Psalm 136:1", "verse": "Give thanks to the Lord, for he is good. His love endures forever.", "note": "God's love never runs out and never stops."},
    {"ref": "Philippians 4:4", "verse": "Rejoice in the Lord always. I will say it again: Rejoice!", "note": "We can always find a reason to be joyful because of Jesus."},
    {"ref": "Hebrews 13:8", "verse": "Jesus Christ is the same yesterday and today and forever.", "note": "Things around us change, but Jesus' love never changes."},
    {"ref": "Psalm 23:1", "verse": "The Lord is my shepherd, I lack nothing.", "note": "Just like a good shepherd cares for sheep, God takes care of us."},
    {"ref": "Proverbs 17:17", "verse": "A friend loves at all times.", "note": "True friends stick together and help each other every day."},
    {"ref": "1 Thessalonians 5:16-18", "verse": "Rejoice always, pray continually, give thanks in all circumstances.", "note": "We can talk to God anytime and thank Him for His blessings."},
    {"ref": "Matthew 22:39", "verse": "Love your neighbor as yourself.", "note": "Everyone we meet is our neighbor—show them kindness!"},
    {"ref": "Psalm 145:9", "verse": "The Lord is good to all; he has compassion on all he has made.", "note": "God cares deeply for every person and every creature."},
    {"ref": "James 1:17", "verse": "Every good and perfect gift is from above.", "note": "Every good thing in our lives is a gift from God."},
    {"ref": "Numbers 6:24", "verse": "The Lord bless you and keep you.", "note": "God watches over you and keeps you safe."},
    {"ref": "John 3:16", "verse": "For God so loved the world that he gave his one and only Son.", "note": "God loves you so much that He sent Jesus to be our Savior."},
    {"ref": "Colossians 3:2", "verse": "Set your minds on things above, not on earthly things.", "note": "Focus on what pleases God and brings real joy."},
    {"ref": "Psalm 34:13", "verse": "Keep your tongue from evil and your lips from telling lies.", "note": "Always tell the truth and use your words to build people up."},
    {"ref": "1 Peter 5:7", "verse": "Cast all your anxiety on him because he cares for you.", "note": "Whenever you feel worried, give your worries to God."},
    {"ref": "Proverbs 30:5", "verse": "Every word of God is flawless; he is a shield to those who take refuge in him.", "note": "God's promises are always true, and He protects us."},
]

def get_fonts():
    bold_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    reg_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

    if os.path.exists(bold_path) and os.path.exists(reg_path):
        return {
            "header": ImageFont.truetype(bold_path, 20),
            "sub": ImageFont.truetype(reg_path, 15),
            "ref": ImageFont.truetype(bold_path, 28),
            "verse": ImageFont.truetype(bold_path, 30),
            "note_label": ImageFont.truetype(bold_path, 16),
            "note": ImageFont.truetype(reg_path, 19),
        }
    default = ImageFont.load_default()
    return {k: default for k in ["header", "sub", "ref", "verse", "note_label", "note"]}

def render_verse_png():
    fonts = get_fonts()
    now = datetime.now(EST)
    day_index = (now.timetuple().tm_yday - 1) % len(VERSES_30_DAYS)
    entry = VERSES_30_DAYS[day_index]

    img = Image.new("1", (WIDTH, HEIGHT), 1)
    draw = ImageDraw.Draw(img)

    # --- HEADER BAR (y: 0..48) ---
    draw.rectangle([0, 0, WIDTH, 48], fill=0)
    draw.text((18, 13), f"DAILY BIBLE VERSE  •  DAY {day_index + 1} OF 30", font=fonts["header"], fill=1)
    date_str = now.strftime("%a, %b %d").upper()
    draw.text((665, 16), date_str, font=fonts["sub"], fill=1)

    # --- MAIN VERSE FRAME (y: 66..356) ---
    draw.rectangle([20, 66, 780, 356], outline=0, width=3)

    # Reference pill badge
    ref_text = entry["ref"].upper()
    bbox = draw.textbbox((0, 0), ref_text, font=fonts["ref"])
    pill_w = (bbox[2] - bbox[0]) + 36
    draw.rectangle([40, 86, 40 + pill_w, 132], fill=0)
    draw.text((58, 93), ref_text, font=fonts["ref"], fill=1)

    # Wrapped large-print verse text (easy for early readers)
    wrapped_verse = textwrap.wrap(f'"{entry["verse"]}"', width=36)
    y_text = 152
    for line in wrapped_verse[:4]:
        draw.text((40, y_text), line, font=fonts["verse"], fill=0)
        y_text += 44

    # --- KID-FRIENDLY TAKEAWAY BOX (y: 374..460) ---
    draw.rectangle([20, 374, 780, 460], fill=0)
    draw.text((38, 386), "WHAT IT MEANS:", font=fonts["note_label"], fill=1)
    wrapped_note = textwrap.wrap(entry["note"], width=62)
    y_note = 412
    for line in wrapped_note[:2]:
        draw.text((38, y_note), line, font=fonts["note"], fill=1)
        y_note += 24

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    img.save(OUTPUT_PATH, format="PNG")
    print(f"Saved {OUTPUT_PATH} (Day {day_index + 1}: {entry['ref']})")

if __name__ == "__main__":
    render_verse_png()
