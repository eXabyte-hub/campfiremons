#!/usr/bin/env python3
"""Draws the Weather Report item texture (16x16, our own art): a paper card with a sun peeking out from behind a
rain cloud. Writes kubejs/assets/campfiremons/textures/item/weather_report.png. Run from the repo root."""
from PIL import Image

N = 16
img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
px = img.putpixel
PAPER, EDGE, SHADE = (240, 232, 205, 255), (150, 132, 98, 255), (214, 202, 168, 255)
SUN, SUN_DARK = (255, 204, 51, 255), (230, 150, 20, 255)
CLOUD, CLOUD_DARK = (250, 250, 250, 255), (170, 180, 195, 255)
RAIN = (70, 140, 230, 255)

# the card: a 13x14 sheet with a darker outline and a shaded fold at the bottom right
for y in range(1, 15):
    for x in range(1, 14):
        edge = x in (1, 13) or y in (1, 14)
        px((x, y), EDGE if edge else PAPER)
for x, y in ((12, 13), (11, 13), (12, 12)):
    px((x, y), SHADE)
# sun, upper left
for x, y in ((4, 3), (5, 3), (3, 4), (4, 4), (5, 4), (6, 4), (3, 5), (4, 5), (5, 5), (6, 5), (4, 6), (5, 6)):
    px((x, y), SUN)
for x, y in ((4, 2), (2, 4), (7, 3), (2, 6), (6, 6)):
    px((x, y), SUN_DARK)
# cloud over the sun's lower right
for x, y in ((7, 5), (8, 5), (9, 5), (6, 6), (7, 6), (8, 6), (9, 6), (10, 6), (5, 7), (6, 7), (7, 7), (8, 7), (9, 7),
             (10, 7), (11, 7)):
    px((x, y), CLOUD)
for x in range(5, 12):
    px((x, 8), CLOUD_DARK)
# rain
for x, y in ((6, 10), (9, 10), (7, 12), (10, 11), (5, 12)):
    px((x, y), RAIN)
# two lines of "text" under it
for x in range(3, 12, 2):
    px((x, 13), SHADE)

img.save("kubejs/assets/campfiremons/textures/item/weather_report.png")
print("wrote kubejs/assets/campfiremons/textures/item/weather_report.png")
