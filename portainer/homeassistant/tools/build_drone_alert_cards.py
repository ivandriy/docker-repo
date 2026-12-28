"""Draw the two 240x240 drone threat cards with a Shahed-136 silhouette (top view).

Usage: python3 build_drone_alert_cards.py OUT_DIR CHROME_PROFILE_DIR
Copy the results to /media on the Beelink; automation.livingroom_display_war_alert shows them.
"""
import os, subprocess, sys

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# Nose up: blunt nose, fuselage, cropped delta wing, wingtip fins, rear engine and propeller.
SHAHED = """<svg width="150" height="132" viewBox="0 0 200 176"><g transform="rotate(0 100 88)" fill="#fff">
<path d="M100 2 C108 2 113 12 114 26 L116 48 L184 124 L184 146 L118 146 L115 156 L85 156 L82 146 L16 146 L16 124 L84 48 L86 26 C87 12 92 2 100 2Z"/>
<rect x="9" y="106" width="9" height="50" rx="3"/><rect x="182" y="106" width="9" height="50" rx="3"/>
<rect x="96" y="154" width="8" height="12"/><rect x="66" y="164" width="68" height="8" rx="4"/></g>
<g fill="none" stroke="BG" stroke-width="3.5" stroke-linecap="round"><path d="M85 54 L83 140 M115 54 L117 140"/><path d="M28 134 H72 M128 134 H172"/><path d="M89 27 H111"/></g></svg>"""
CARDS = {"geekmagic_alert_drone_near": ("Дрони<br>біля дому", 38, "#ed1515"), "geekmagic_alert_drone_kyiv": ("Дрони<br>над Києвом", 35, "#ff7b00")}

out, profile = map(os.path.abspath, sys.argv[1:3])
for name, (text, size, bg) in CARDS.items():
    page = f"{out}/{name}.html"
    open(page, "w").write(f"""<meta charset=utf-8><style>body{{margin:0;width:240px;height:240px;background:{bg};white-space:nowrap;color:#fff;text-align:center;
font:700 {size}px/40px Helvetica,Arial,sans-serif;text-transform:uppercase;letter-spacing:-1px;overflow:hidden}}svg{{display:block;margin:9px auto 7px}}</style>{SHAHED.replace('BG', bg)}{text}""")
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1", f"--user-data-dir={profile}",
                    "--window-size=240,240", f"--screenshot={out}/{name}.png", "file://" + page], check=True, capture_output=True, timeout=30)
