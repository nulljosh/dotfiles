"""Print every letter at every weight, to look at. python proof.py out.png"""
import sys
from PIL import Image, ImageDraw, ImageFont
F = lambda w, z: ImageFont.truetype(f"fonts/Crest-{w}.ttf", z)
im = Image.new("RGB", (2000, 2150), "white"); d = ImageDraw.Draw(im); y = 20
for w, z, t in [("Heavy", 120, "ABCDEFGHIJKLMNOPQ"), ("Heavy", 120, "RSTUVWXYZ&@?!0123"), ("Heavy", 120, "abcdefghijklmnopqrstu"), ("Heavy", 120, "vwxyz 456789 jaybulb"),
                ("Regular", 120, "ABCDEFGHIJKLMNOPQRS"), ("Regular", 120, "TUVWXYZ 0123456789"), ("Regular", 120, "abcdefghijklmnopqrstuvwxyz"),
                ("Regular", 100, "&@?!$%#*()[]{}/\\+=<>×~^.,:;‘’“”'\"-–—©"),
                ("Bold", 100, "Hamburgefonstiv scold Steller"), ("Semibold", 100, "Hamburgefonstiv AVATAR Type"),
                ("Regular", 44, "The quick brown jay jumps over a lazy fox, twice. Press start to play. 1,024 coins, 60 fps."),
                ("Regular", 30, "A studio in British Columbia making games with raccoons, lanterns and long nights. Built by hand, played by everyone."),
                ("Semibold", 30, "A studio in British Columbia making games with raccoons, lanterns and long nights. Built by hand, played by everyone.")]:
    d.text((40, y), t, fill="#0B1533", font=F(w, z)); y += int(z * 1.32) + 12
im.save(sys.argv[1])
