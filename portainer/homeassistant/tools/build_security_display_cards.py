"""Draw the 240x240 security cards for the living room GeekMagic display.

Usage: python3 build_security_display_cards.py OUT_DIR MDI_TTF CHROME_PROFILE_DIR
Writes OUT_DIR/sheet.png and OUT_DIR/cards.json (card names in sheet order).
Cut the sheet into /media/security_cards/<name>.png on the Beelink (10 cards per row).
Card names: mode_*, and pending_/alarm_/failed_/env_ + sensor object_id.
"""
import json, os, subprocess, sys

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
COLS = 10
RED, AMBER, GREEN, BLUE = "#ed1515", "#d97a00", "#17a93a", "#1464d2"
ICON = {"shield": "F0498", "home": "F068A", "night": "F0594", "off": "F099E", "run": "F070E", "timer": "F13AB",
        "door": "F081C", "window": "F05B1", "motion": "F0D91", "vibrate": "F0566", "tamper": "F0026", "smoke": "F0392",
        "fire": "F0238", "water": "F058C", "alert": "F0026", "cancel": "F099E"}
S = {  # object_id: (icon, text)
    "appartment_entry_door_sensor_contact": ("door", "Вхідні двері"),
    "childroom_door_sensor_contact": ("door", "Двері дитячої"),
    "bathroom_door_sensor_contact": ("door", "Двері ванної"),
    "childroom_window_sensor_contact": ("window", "Вікно в дитячій"),
    "childroom_window_sensor_tamper": ("tamper", "Датчик у дитячій"),
    "0xa4c13858a269b68c_contact": ("window", "Вікно в спальні"),
    "0xa4c13858a269b68c_tamper": ("tamper", "Датчик у спальні"),
    "childroom_vibration_sensor_vibration": ("vibrate", "Вібрація, дитяча"),
    "hue_motion_sensor_1_motion": ("motion", "Рух у коридорі"),
    "kamera_koridor_motion": ("motion", "Рух у коридорі"),
    "livingroom_pir_sensor_occupancy": ("motion", "Рух у вітальні"),
    "livingroom_presence_sensor_occupancy": ("motion", "Рух у вітальні"),
    "kitchen_pir_sensor_occupancy": ("motion", "Рух на кухні"),
    "bathroom_presence_sensor_occupancy": ("motion", "Рух у ванній"),
    "corridor_smoke_sensor_smoke": ("fire", "Коридор"),
    "kitchen_smoke_sensor_smoke": ("fire", "Кухня"),
    "bathroom_water_sensor_water_leak": ("water", "Ванна"),
    "kitchen_water_sensor_water_leak": ("water", "Кухня"),
    "childroom_water_sensor_water_leak": ("water", "Дитяча"),
}
cards = [
    ("mode_arming", BLUE, "run", "Охорона", "Час виходити"),
    ("mode_armed_away", BLUE, "shield", "Повна охорона", "Увімкнено"),
    ("mode_armed_home", BLUE, "home", "Часткова охорона", "Увімкнено"),
    ("mode_armed_night", BLUE, "night", "Нічна охорона", "Увімкнено"),
    ("mode_disarmed", GREEN, "off", "Охорону знято", ""),
]
for key, (icon, text) in {**S, "generic": ("alert", "Датчик")}.items():
    env = icon in ("fire", "water")
    if env:
        cards.append((f"env_{key}", RED, icon, "Дим!" if icon == "fire" else "Вода!", text))
        text = ("Дим: " if icon == "fire" else "Вода: ") + text.lower()
    cards.append((f"pending_{key}", AMBER, "timer", "Зніми охорону", text))
    cards.append((f"alarm_{key}", RED, icon, "Тривога!", text))
    cards.append((f"failed_{key}", AMBER, icon, "Охорону не ввімкнено", "Відкритий датчик" if key == "generic" else text))

out, ttf, profile = map(os.path.abspath, sys.argv[1:4])
os.makedirs(out, exist_ok=True)
html = f"""<meta charset=utf-8><style>@font-face{{font-family:M;src:url('file://{ttf}')}}
body{{margin:0;width:{COLS*240}px;display:flex;flex-wrap:wrap;font-family:Helvetica,Arial,sans-serif;color:#fff}}
.c{{width:240px;height:240px;box-sizing:border-box;padding:8px 6px 12px;display:flex;flex-direction:column;align-items:center;justify-content:space-between;text-align:center;overflow:hidden}}
i{{font:normal 104px/104px M}} b{{display:block;font-size:32px;line-height:33px;text-transform:uppercase;letter-spacing:-.5px}}
.f i{{font-size:80px;line-height:80px}} span{{display:block;font-size:25px;line-height:27px;font-weight:700;margin-top:6px}}</style>"""
for name, color, icon, title, sub in cards:
    html += f'<div class="c{" f" if name.startswith("failed") else ""}" style="background:{color}"><i>&#x{ICON[icon]};</i><div><b>{title}</b>' + (f"<span>{sub}</span>" if sub else "") + "</div></div>"
page = os.path.join(out, "sheet.html")
open(page, "w").write(html)
json.dump([c[0] for c in cards], open(os.path.join(out, "cards.json"), "w"))
rows = -(-len(cards) // COLS)
subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", "--force-device-scale-factor=1",
                f"--user-data-dir={profile}", f"--window-size={COLS*240},{rows*240}", f"--screenshot={out}/sheet.png", "file://" + page],
               check=True, capture_output=True, timeout=50)
print(len(cards), "cards")
