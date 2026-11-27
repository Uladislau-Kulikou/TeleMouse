from pynput.keyboard import Controller as KeyboardController, Key
from pynput.mouse import Controller as MouseController, Button
from math_funcs import OneEuroFilter
import globals as g
import time

kb = KeyboardController()
mouse = MouseController()

filter_x = OneEuroFilter(min_cutoff=1.0, beta=0.007)
filter_y = OneEuroFilter(min_cutoff=1.0, beta=0.007)

click_lock = False
lock_time = 0


previous_palm = None
target = None
last_output = None


def reset_mouse_motion():
    global previous_palm
    previous_palm = None
    filter_x.reset()
    filter_y.reset()


def move_mouse(hand_landmarks):
    global click_lock, previous_palm, target, last_output
    if click_lock:
        if time.monotonic() - lock_time < 0.15:
            reset_mouse_motion()
            return
        click_lock = False

    middle_mcp = hand_landmarks.landmark[9]
    palm = (middle_mcp.x, middle_mcp.y)
    position = mouse.position
    t = time.perf_counter()
    if previous_palm is None or position != last_output:
        # Re-anchor after tracking loss, external mouse movement or OS clipping.
        reset_mouse_motion()
        previous_palm = palm
        target = last_output = position
        filter_x.filter(position[0], t)
        filter_y.filter(position[1], t)
        return

    dx = (previous_palm[0] - palm[0]) * (g.screen_size[0] + g.offset_x) * g.sensitivity[0]
    dy = (palm[1] - previous_palm[1]) * (g.screen_size[1] + g.offset_y) * g.sensitivity[1]
    if dx * dx + dy * dy >= g.move_threshold ** 2:
        target = (target[0] + dx, target[1] + dy)
        previous_palm = palm

    output = (round(filter_x.filter(target[0], t)), round(filter_y.filter(target[1], t)))
    if output != position:
        mouse.position = output
    last_output = output


def set_volume(prev_hand_landmarks, hand_landmarks):
    if not prev_hand_landmarks:
        return
    cursor = hand_landmarks.landmark[9]
    prev_cursor = prev_hand_landmarks.landmark[9]

    delta_y = (cursor.y - prev_cursor.y) * (g.screen_size[1] + g.offset_y) * g.scroll_sensitivity[1]
    if abs(delta_y) < 5:
        return

    if delta_y < 0:
        __volume_up()
    else:
        __volume_down()

def go_back():
    kb.press(Key.alt)
    kb.press(Key.left)
    kb.release(Key.alt)
    kb.release(Key.left)

def __volume_up():
    kb.press(Key.media_volume_up)
    kb.release(Key.media_volume_up)


def __volume_down():
    kb.press(Key.media_volume_down)
    kb.release(Key.media_volume_down)


def mouse_down(but: Button):
    global click_lock, lock_time
    click_lock = True
    lock_time = time.monotonic()
    mouse.press(but)


def mouse_up(but: Button):
    mouse.release(but)


def press_alt_tab():
    kb.press(Key.alt)
    kb.press(Key.tab)


def release_alt_tab():
    mouse.click(Button.left)
    kb.release(Key.alt)
    kb.release(Key.tab)


def press_ctrl_tab():
    kb.press(Key.ctrl)
    kb.press(Key.tab)
    kb.release(Key.tab)


def release_ctrl_tab():
    mouse.click(Button.left)
    kb.release(Key.ctrl)


def fullscreen():
    kb.press('f')
    kb.release('f')


def scroll(prev_hand_landmarks, hand_landmarks):
    if not prev_hand_landmarks:
        return
    dy = hand_landmarks.landmark[9].y - prev_hand_landmarks.landmark[9].y
    dx = hand_landmarks.landmark[9].x - prev_hand_landmarks.landmark[9].x

    # Filtering noise
    if abs(dy) < 0.009 and abs(dx) < 0.009:
        return

    direction_y = 1 if dy > 0 else -1
    mouse.scroll(0, direction_y * g.scroll_sensitivity[0])

    direction_x = 1 if dx < 0 else -1
    mouse.scroll(direction_x * g.scroll_sensitivity[1], 0)

