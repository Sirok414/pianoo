from pygame import*
from settings import *
from keys import  create_key_rects, draw_keys

init()

window = display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
display.set_caption("Piano")

clock = time.Clock()

pressed_keys = set()
keys_rects = create_key_rects(7)

game = True
while game:
    for e in event.get():
        if e.type == QUIT:
            game = False

    window.fill(WHITE)
    draw_keys(window, keys_rects, pressed_keys)

    display.update()
    clock.tick(FPS)
