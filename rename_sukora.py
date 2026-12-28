import glob, re

# متن‌های «درباره»، مجوز و قدردانی دست نمی‌خورند تا نام سازنده‌ها بماند
KEEP = re.compile(r"about|licen|thank|credit|sponsor|open_source", re.I)

def rename(text):
    text = re.sub(r"(?<![/\w])Fold ?Craft ?Launcher(?![/\w])", "Sukora Launcher", text)
    return re.sub(r"(?<![\w/.\-@])FCL(?![\w/\-]|\.\w)", "Sukora", text)

def fix(match):
    head, name, body, tail = match.groups()
    return match.group(0) if KEEP.search(name) else head + rename(body) + tail

count = 0
for path in glob.glob("**/src/main/res/values*/*.xml", recursive=True):
    with open(path, encoding="utf-8") as f:
        old = f.read()
    new = re.sub(r'(<string\s+name="([^"]+)"[^>]*>)(.*?)(</string>)', fix, old, flags=re.S)
    if new != old:
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)
        count += 1
print("renamed in", count, "files")

# آیکون برنامه
import os, shutil

if os.path.exists("sukora_icon.png"):
    os.makedirs("FCL/src/main/res/drawable-nodpi", exist_ok=True)
    shutil.copy("sukora_icon.png", "FCL/src/main/res/drawable-nodpi/sukora_icon.png")
    manifest = "FCL/src/main/AndroidManifest.xml"
    with open(manifest, encoding="utf-8") as f:
        text = f.read()
    text, n = re.subn(r'(android:(?:icon|roundIcon)=)"@(?:mipmap/[^"]+|drawable/ic_launcher[^"]*)"',
                      r'\1"@drawable/sukora_icon"', text)
    with open(manifest, "w", encoding="utf-8") as f:
        f.write(text)
    print("icon entries replaced:", n)

# رنگ پیش‌فرض: صورتی ساکورا
colors = "FCL/src/main/res/values/colors.xml"
with open(colors, encoding="utf-8") as f:
    text = f.read()
for name, value in (("default_theme_color", "#E8759F"), ("default_theme_color_dark", "#D45A87")):
    text = re.sub(r'(<color name="%s">)[^<]*(</color>)' % name, r"\g<1>%s\g<2>" % value, text)
with open(colors, "w", encoding="utf-8") as f:
    f.write(text)
print("sakura colors applied")

# اعلان صفحه اصلی از مخزن خودمان خوانده شود
MINE = "https://raw.githubusercontent.com/SarHang-IR/SukoraLauncher/HEAD/announcement.json"
found = 0
for path in glob.glob("FCL/src/main/java/**/*.*", recursive=True):
    if not path.endswith((".java", ".kt")):
        continue
    with open(path, encoding="utf-8") as f:
        old = f.read()
    new, n = re.subn(r'"https?://[^"\n]*announcement[^"\n]*"', '"%s"' % MINE, old, flags=re.I)
    if n:
        found += n
        with open(path, "w", encoding="utf-8") as f:
            f.write(new)
print("announcement links replaced:", found)

# گزارش برای پیدا کردن منبع اعلان
for path in glob.glob("**/src/main/**/*.*", recursive=True):
    if not path.endswith((".java", ".kt", ".xml", ".json")) or "/values-" in path:
        continue
    with open(path, encoding="utf-8", errors="ignore") as f:
        for number, line in enumerate(f, 1):
            if re.search(r"announcement", line, re.I) and re.search(r"https?:|url", line, re.I):
                print("ANNOUNCE", path, number, line.strip()[:200])
