import threading
from pygame import *
from settings import *
from keys import create_key_rects, draw_keys
from sounds import load_sounds
from ui.settings_menu import SettingsMenu
from buttons import Button
from time import sleep


init()
font.init()
font1 = font.SysFont("Comic sans MS", 70, bold=True)
font2 = font.SysFont("Comic sans MS", 30, bold=False)
font3 = font.SysFont("Comic sans MS", 20, bold=False)

window = display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
display.set_caption("Piano")

clock = time.Clock()

screen_mode = "main"
settings_menu = None
current_volume = 0.5
num_keys = 7
recording = False

SETTINGS_BTN = transform.scale(image.load("assets/images/settings_btn/btn_settings_NO_HOVER.png"),
    (50,50)
)

SETTINGS_BTN_HOVER = transform.scale(image.load("assets/images/settings_btn/btn_settings_HOVER.png"),
    (50,50)
)

STOP_REC_BTN = transform.scale(image.load("assets/images/rec_btn/stop_recording .png"),
                               (800,800)
                               )

REC_BTN = transform.scale(image.load("assets/images/rec_btn/recording.png"),
                               (800,800)
                               )

PLAY_BTN = transform.scale(image.load("assets/images/play_btn/play_btn.png"),
                               (1200,1200)
                               )

README_BTN = transform.scale(image.load("assets/images/readme_btn/readme.btn.png"),
                               (1200,1200)
                              )
show_readme = False


pressed_keys = set()
key_rects = create_key_rects(7)
keys_list = list(KEYS.keys())
sounds = load_sounds(KEYS)
main_txt = font1.render("Piano", True, (211, 200,50), (0, 0, 0,))
recorded_keys = []

KEY_MAP = {
    K_a: 0, K_s: 1, K_d: 2, K_f: 3, K_g: 4, K_h: 5, K_j: 6
}


def apply_settings(volume:float, keys_count:int):
    global current_volume,num_keys,key_rects,pressed_keys
    current_volume = float(max(0.0, min(1.0, volume)))
    for s in sounds.values():
        try:
            s.set_volume(current_volume)
        except Exception:
            pass
    keys_count = max(1,min(len(KEYS),keys_count))
    if keys_count != num_keys:
        num_keys = keys_count
        keys_list = list(KEYS.keys())[:num_keys]
        key_rects = create_key_rects(num_keys)
        pressed_keys = {i for i  in pressed_keys if i < num_keys}

def open_settings():
    global screen_mode, settings_menu
    screen_mode = "settings"
    settings_menu = SettingsMenu(
        window.get_rect(),
        initial_value=current_volume,
        initial_keys=num_keys,
        min_key = 1,
        max_key =len(KEYS),
        on_change=apply_settings,
        on_back=lambda: back_to_main()
    )

def back_to_main():
    global screen_mode, settings_menu
    screen_mode = "main"
    settings_menu = None

def record(pressed_key):
    global recorded_keys
    recorded_keys.append(pressed_key)

def clean_record():
    global recorded_keys
    recorded_keys = []


def play_record():
    global recorded_keys
    for key in recorded_keys:
        key.play()
        sleep(0.5)

def toggle_readme():
    global show_readme
    show_readme = not show_readme

def play_record_thread():
    global recorded_keys, recording
    if not recording:
        threading.Thread(target=play_record, daemon=True).start()

def switch_recording():
    global recording, btn_rec
    if recording:
        btn_rec.img = REC_BTN
        recording = False
    else:
        clean_record()
        btn_rec.img = STOP_REC_BTN
        recording = True

settings_btn = Button(
    20,20,60,60,
    action = open_settings,
    img = SETTINGS_BTN,
    img_hover = SETTINGS_BTN_HOVER,
)

btn_play = Button(
    900,40,160,120,
    action = play_record_thread(),
    img = PLAY_BTN,
    center=True,

)
btn_rec = Button(
    700,40,160,120,
    img = REC_BTN,
    center=True,
    action=switch_recording
)

btn_readme = Button(
    1020, 38, 160, 120,
    img = README_BTN,
    action = toggle_readme,
    center = True
)


game = True
while game:
    window.fill(WHITE)

    if screen_mode == "main":
        btn_rec.draw(window)
        btn_play.draw(window)
        settings_btn.draw(window)
        btn_readme.draw(window)
        window.blit(main_txt, (300, 90))
        draw_keys(window, key_rects, pressed_keys)
    if show_readme:
            overlay_rect = Rect(300, 200, 400, 200)
            draw.rect(window, (50, 50, 50), overlay_rect)
            draw.rect(window, WHITE, overlay_rect, 1)
            readme_txt = font3.render("привіт це довідка по піаніно", True,WHITE)
            text_rect = readme_txt.get_rect(center=overlay_rect.center)
            window.blit(readme_txt, text_rect)



    elif screen_mode == "settings" and settings_menu:
        settings_menu.draw(window, font2)

    for e in event.get():
        if e.type == QUIT:
            game = False


        if e.type == MOUSEBUTTONDOWN and show_readme:
            show_readme = False
            btn_readme.handle_event(e)

            if e.type == MOUSEBUTTONDOWN and show_readme:
                show_readme = True

        btn_readme.handle_event(e)
        if e.type == MOUSEBUTTONDOWN and show_readme:
            show_readme = True

        if e.type == KEYDOWN:
            if e.key in KEY_MAP:
                idx = KEY_MAP[e.key]
                if idx < num_keys:
                    sound = sounds[keys_list[idx]]
                    sound.play()
                    pressed_keys.add(idx)
                    record(sound)

        if e.type == KEYUP:
            if e.key in KEY_MAP:
                idx = KEY_MAP[e.key]
                if idx in pressed_keys:
                    pressed_keys.remove(idx)

        if not settings_menu:
            settings_btn.handle_event(e)
            btn_rec.handle_event(e)


            if e.type == MOUSEBUTTONDOWN:
                pos = e.pos



                if btn_play.rect.collidepoint(pos) and not recording:
                    play_record()
                for i, r in enumerate(key_rects):
                    if r.collidepoint(e.pos):
                        sounds[keys_list[i]].play()
                        pressed_keys.add(i)
                        if recording:
                            record(sounds [keys_list[i]])


        else:
            settings_menu.handle_event(e)


    if screen_mode == "main":
        if e.type == MOUSEBUTTONDOWN:
            for i, r in enumerate(key_rects):
                if r.collidepoint(e.pos):
                    sounds[keys_list[i]].play()
                    pressed_keys.add(i)
        if e.type == MOUSEBUTTONUP:
            pos = e.pos
            for i, r in enumerate(key_rects):
                if i in pressed_keys and r.collidepoint(pos):
                    pressed_keys.remove(i)

        if e.type == KEYDOWN:
            if e.key in KEY_MAP:
                idx = KEY_MAP[e.key]
                if idx < num_keys:
                    sound = sounds[keys_list[idx]]
                    sound.play()
                    pressed_keys.add(idx)
                    if recording:
                        record(sound)

        if e.type == KEYUP:
            if e.key in KEY_MAP:
                idx = KEY_MAP[e.key]
                if idx in pressed_keys:
                    pressed_keys.remove(idx)

    display.update()
    clock.tick(FPS)