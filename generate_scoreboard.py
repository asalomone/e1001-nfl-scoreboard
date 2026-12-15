import os
from datetime import datetime, timezone, timedelta
import requests
from PIL import Image, ImageDraw, ImageFont

FAVORITE_TEAM = "NE"
ESPN_SCOREBOARD_URL = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
WIDTH, HEIGHT = 800, 480
EST = timezone(timedelta(hours=-5))
OUTPUT_PATH = "docs/scoreboard.png"

def get_fonts():
    bold_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    reg_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

    if os.path.exists(bold_path) and os.path.exists(reg_path):
        return {
            "header": ImageFont.truetype(bold_path, 20),
            "sub": ImageFont.truetype(reg_path, 14),
            "pats_badge": ImageFont.truetype(bold_path, 18),
            "pats_main": ImageFont.truetype(bold_path, 22),
            "team_bold": ImageFont.truetype(bold_path, 17),
            "team_reg": ImageFont.truetype(reg_path, 17),
            "status_bold": ImageFont.truetype(bold_path, 15),
            "status_reg": ImageFont.truetype(reg_path, 14),
        }
    default = ImageFont.load_default()
    return {k: default for k in [
        "header", "sub", "pats_badge", "pats_main",
        "team_bold", "team_reg", "status_bold", "status_reg"
    ]}

def fetch_and_parse():
    res = requests.get(ESPN_SCOREBOARD_URL, timeout=15)
    res.raise_for_status()
    data = res.json()

    week_num = data.get("week", {}).get("number", "?")
    events = data.get("events", [])
    pats_game, other_games = None, []

    for ev in events:
        comp = ev["competitions"][0]
        status_type = comp["status"]["type"]
        state = status_type["state"]
        detail = status_type["shortDetail"].replace(" - ", " ").upper()

        competitors = comp["competitors"]
        home = next(c for c in competitors if c["homeAway"] == "home")
        away = next(c for c in competitors if c["homeAway"] == "away")

        game_info = {
            "away_abbr": away["team"]["abbreviation"],
            "away_score": str(away.get("score", "0")),
            "away_win": away.get("winner", False),
            "home_abbr": home["team"]["abbreviation"],
            "home_score": str(home.get("score", "0")),
            "home_win": home.get("winner", False),
            "state": state,
            "detail": detail,
        }

        if FAVORITE_TEAM in (game_info["away_abbr"], game_info["home_abbr"]):
            pats_game = game_info
        else:
            other_games.append(game_info)

    state_priority = {"in": 0, "post": 1, "pre": 2}
    other_games.sort(key=lambda g: state_priority.get(g["state"], 3))
    return week_num, pats_game, other_games

def render_png():
    fonts = get_fonts()
    week_num, pats_game, other_games = fetch_and_parse()

    img = Image.new("1", (WIDTH, HEIGHT), 1)
    draw = ImageDraw.Draw(img)

    # Header bar
    draw.rectangle([0, 0, WIDTH, 46], fill=0)
    draw.text((16, 12), f"NFL WEEK {week_num} SCOREBOARD", font=fonts["header"], fill=1)
    now_str = datetime.now(EST).strftime("UPDATED %a %I:%M %p EST").upper()
    draw.text((560, 15), now_str, font=fonts["sub"], fill=1)

    # Featured Patriots card
    y_pats = 54
    draw.rectangle([12, y_pats, 788, y_pats + 54], outline=0, width=2)
    draw.rectangle([12, y_pats, 146, y_pats + 54], fill=0)
    draw.text((32, y_pats + 17), "PATRIOTS", font=fonts["pats_badge"], fill=1)

    if pats_game:
        matchup = f"{pats_game['away_abbr']} @ {pats_game['home_abbr']}"
        draw.text((168, y_pats + 15), matchup, font=fonts["pats_main"], fill=0)
        if pats_game["state"] == "pre":
            draw.text((480, y_pats + 15), pats_game["detail"], font=fonts["pats_main"], fill=0)
        else:
            score_str = f"{pats_game['away_abbr']} {pats_game['away_score']}  -  {pats_game['home_abbr']} {pats_game['home_score']}"
            draw.text((345, y_pats + 15), score_str, font=fonts["pats_main"], fill=0)
            draw.text((625, y_pats + 15), pats_game["detail"], font=fonts["pats_main"], fill=0)
    else:
        draw.text((250, y_pats + 15), "NEW ENGLAND PATRIOTS - BYE WEEK", font=fonts["pats_main"], fill=0)

    # 2-column game grid
    col_x, col_w, row_h, start_y = [12, 406], 382, 48, 118
    for idx, g in enumerate(other_games[:14]):
        col, row = idx % 2, idx // 2
        x = col_x[col]
        y = start_y + (row * (row_h + 2))
        is_live = (g["state"] == "in")
        bg, fg = (0, 1) if is_live else (1, 0)

        draw.rectangle([x, y, x + col_w, y + row_h], fill=bg, outline=0, width=1)

        if g["state"] == "pre":
            draw.text((x + 14, y + 14), f"{g['away_abbr']} @ {g['home_abbr']}", font=fonts["team_bold"], fill=fg)
            draw.text((x + 215, y + 16), g["detail"], font=fonts["status_reg"], fill=fg)
        else:
            away_font = fonts["team_bold"] if (g["away_win"] or is_live) else fonts["team_reg"]
            home_font = fonts["team_bold"] if (g["home_win"] or is_live) else fonts["team_reg"]
            draw.text((x + 14, y + 5), g["away_abbr"], font=away_font, fill=fg)
            draw.text((x + 115, y + 5), g["away_score"], font=away_font, fill=fg)
            draw.text((x + 14, y + 25), g["home_abbr"], font=home_font, fill=fg)
            draw.text((x + 115, y + 25), g["home_score"], font=home_font, fill=fg)
            draw.line([x + 165, y + 6, x + 165, y + row_h - 6], fill=fg, width=1)

            if is_live:
                draw.text((x + 180, y + 6), "LIVE", font=fonts["status_bold"], fill=fg)
                draw.text((x + 180, y + 25), g["detail"], font=fonts["status_reg"], fill=fg)
            else:
                draw.text((x + 180, y + 15), g["detail"], font=fonts["status_bold"], fill=fg)

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    img.save(OUTPUT_PATH, format="PNG")
    print(f"Saved {OUTPUT_PATH}")

if __name__ == "__main__":
    render_png()
