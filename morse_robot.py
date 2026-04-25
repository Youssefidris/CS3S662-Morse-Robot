#!/usr/bin/env python3
import signal
import sys
import time
from ev3dev2.sensor import INPUT_1, INPUT_3, INPUT_4
from ev3dev2.sensor.lego import ColorSensor, TouchSensor, InfraredSensor
from ev3dev2.motor import LargeMotor, OUTPUT_C, OUTPUT_D
from ev3dev2.display import Display
from ev3dev2.sound import Sound
from ev3dev2.console import Console

cs  = ColorSensor(INPUT_3)
btn = TouchSensor(INPUT_1)
ir  = InfraredSensor(INPUT_4)
lm  = LargeMotor(OUTPUT_D)
rm  = LargeMotor(OUTPUT_C)
lcd = Display()
spk = Sound()
con = Console()

cs.mode = 'COL-COLOR'
ir.mode = 'IR-PROX'

# Colour values confirmed on physical track
BLACK = 1
RED   = 5
WHITE = 6
GREEN = 3

# Two-speed system: slow forward, fast edge correction
BASE_SPEED = 60
TURN_SPEED = 600

# International Morse Code table (ITU, 2009)
MORSE_TABLE = {
    '.-':   'A', '-...': 'B', '-.-.': 'C', '-..':  'D',
    '.':    'E', '..-.': 'F', '--.':  'G', '....': 'H',
    '..':   'I', '.---': 'J', '-.-':  'K', '.-..': 'L',
    '--':   'M', '-.':   'N', '---':  'O', '.--.': 'P',
    '--.-': 'Q', '.-.':  'R', '...':  'S', '-':    'T',
    '..-':  'U', '...-': 'V', '.--':  'W', '-..-': 'X',
    '-.--': 'Y', '--..': 'Z',
    '-----':'0', '.----':'1', '..---':'2', '...--':'3',
    '....-':'4', '.....':'5', '-....':'6', '--...':'7',
    '---..':'8', '----.':'9',
    '.-.-.':'@'
}

def decode_letter(code):
    return MORSE_TABLE.get(code, '?')

def drive():
    lm.run_forever(speed_sp=BASE_SPEED)
    rm.run_forever(speed_sp=BASE_SPEED)

def steer_left():
    # Fast spin left - hit right (green) edge
    lm.run_forever(speed_sp=-TURN_SPEED)
    rm.run_forever(speed_sp=TURN_SPEED)

def steer_right():
    # Fast spin right - hit left (black) edge
    lm.run_forever(speed_sp=TURN_SPEED)
    rm.run_forever(speed_sp=-TURN_SPEED)

def stop():
    lm.stop(stop_action='brake')
    rm.stop(stop_action='brake')

def show_message(msg):
    try:
        con.reset_console()
        con.text_pixels(msg, False, 0, 50)
    except:
        pass
    try:
        lcd.clear()
        lcd.draw.text((0, 40), msg[:20])
        lcd.update()
    except:
        pass

def finish(msg):
    stop()
    if msg == '':
        msg = 'NO MSG'
    print('=== MESSAGE: ' + msg + ' ===')
    show_message(msg)
    spk.beep()
    time.sleep(10)
    sys.exit(0)

def emergency_stop(sig, frame):
    stop()
    print('Emergency stop!')
    sys.exit(0)

signal.signal(signal.SIGINT, emergency_stop)

# Wait for button press to start
show_message('Press button!')
print('Press touch sensor to start...')
while not btn.is_pressed:
    time.sleep(0.05)

# Start driving IMMEDIATELY on press - no release wait
spk.beep()
print('Starting!')
show_message('Running...')

unit_time     = None
mark_samples  = []   # collects first 3 marks for calibration
current_char  = ''
message       = ''
last_colour   = None
mark_start    = None
gap_start     = None
obstacle_mode = False

# Drive immediately
drive()

# Short debounce so button check in main loop
# does not trigger finish straight away
time.sleep(1)

while True:

    # Press button at any time to finish and show message
    if btn.is_pressed:
        if current_char:
            message += decode_letter(current_char)
        finish(message)

    # Obstacle detection
    # Threshold set to 5 to avoid carpet false triggers
    try:
        prox = ir.proximity
        if prox < 5:
            if not obstacle_mode:
                obstacle_mode = True
                stop()
                show_message('OBSTACLE!')
                print('Obstacle! Waiting...')
        else:
            if obstacle_mode:
                obstacle_mode = False
                print('Obstacle cleared!')
                show_message('Running...')
                drive()
    except:
        pass

    if obstacle_mode:
        time.sleep(0.05)
        continue

    colour = cs.color
    now    = time.time()

    # Line following
    # BLACK = hit left edge = fast spin RIGHT back to track
    # GREEN = hit right edge = fast spin LEFT back to track
    # RED or WHITE = drive straight slowly
    if colour == BLACK:
        steer_right()
    elif colour == GREEN:
        steer_left()
    else:
        drive()

    # Morse reading - only act on colour changes
    if colour != last_colour:

        # RED starts - mark begins
        if colour == RED:
            mark_start = now

            # Only process gaps after calibration is complete
            if gap_start is not None and unit_time is not None:
                gap_dur   = now - gap_start
                gap_units = gap_dur / unit_time

                # Word space 7+ units - decode letter, add space, keep going
                if gap_units >= 7:
                    if current_char:
                        letter       = decode_letter(current_char)
                        message     += letter
                        current_char = ''
                        print('Letter: ' + letter)
                    message += ' '
                    print('Word space - message: ' + message)
                    show_message(message)

                # Character space 2-6 units - decode letter, keep going
                elif gap_units >= 2:
                    if current_char:
                        letter       = decode_letter(current_char)
                        message     += letter
                        current_char = ''
                        print('Letter: ' + letter)

        # WHITE starts - mark ends
        elif colour == WHITE and mark_start is not None:
            mark_dur   = now - mark_start
            mark_start = None
            gap_start  = now  # always set gap_start even during calibration

            # Ignore noise under 0.1 seconds
            if mark_dur < 0.1:
                last_colour = colour
                continue

            if unit_time is None:
                # Collecting calibration samples
                mark_samples.append(mark_dur)
                print('Sample ' + str(len(mark_samples)) + ': ' + str(round(mark_dur, 3)) + 's')
                show_message('Calibrating...')

                if len(mark_samples) >= 3:
                    # Use shortest sample as unit time
                    # Works correctly whether track starts with dot or dash
                    # as the dot is always the shortest mark
                    sorted_s = sorted(mark_samples)
                    dots = [s for s in sorted_s if s < sorted_s[0] * 1.8]
                    unit_time = sum(dots) / len(dots) if dots else sorted_s[0]
                    print('Calibrated! Unit = ' + str(round(unit_time, 3)) + 's')
                    show_message('Unit=' + str(round(unit_time, 3)))

                    # Classify ALL 3 collected samples and store in current_char
                    # Nothing is lost - all marks are part of the message
                    for s in mark_samples:
                        if s / unit_time >= 2:
                            current_char += '-'
                            print('DASH ' + str(round(s, 2)))
                        else:
                            current_char += '.'
                            print('DOT ' + str(round(s, 2)))
            else:
                # Normal reading after calibration
                mark_units = mark_dur / unit_time
                if mark_units >= 2:
                    current_char += '-'
                    print('DASH ' + str(round(mark_dur, 2)))
                else:
                    current_char += '.'
                    print('DOT ' + str(round(mark_dur, 2)))

    last_colour = colour
    time.sleep(0.02)
