# CS3S662-Morse-Robot
CS3S662 Morse Reading Robot
README — Setup, Installation and Running Instructions
---
What This Program Does
This program runs on a LEGO Mindstorms EV3 robot running the ev3dev
operating system. The robot drives along a paper track printed with
red and white Morse code bars, reads and times each bar, decodes the
Morse message, and displays it on the EV3 screen.
---
Hardware Required
LEGO Mindstorms EV3 brick
MicroSD card (4GB or larger) with ev3dev flashed
Colour sensor connected to port 3 (pointing down at track)
Touch sensor connected to port 1
Infrared sensor connected to port 4 (pointing forward)
Large motor connected to port B (left wheel)
Large motor connected to port C (right wheel)
USB cable (mini USB to USB-A)
Windows or Mac laptop
---
Part 1 — Flashing ev3dev to the MicroSD Card
ev3dev is a Linux-based operating system for the EV3 that allows
Python programs to run on the brick.
Step 1 — Download the ev3dev image
Go to: https://github.com/ev3dev/ev3dev/releases
Download: ev3dev-stretch-ev3-generic-2020-04-10.zip (355MB)
Step 2 — Download Balena Etcher (Windows)
Go to: https://balena.io/etcher
Download and install the Windows version.
Step 3 — Flash on Windows
Insert microSD card into laptop
Open Balena Etcher
Click "Flash from file" and select the zip file
Click "Select target" and select your microSD card
WARNING: Do NOT select your laptop hard drive
Click "Flash" and wait 10-15 minutes
Step 3 (Alternative) — Flash on Mac
Open Terminal and run these commands:
    # Find your SD card disk number
diskutil list
    # Look for a disk labelled "SD CARD" - note the disk number e.g. disk6
    # Unmount it
    diskutil unmountDisk /dev/disk6

    # Unzip the downloaded file
    cd Downloads
    unzip ev3dev-stretch-ev3-generic-2020-04-10.zip

    # Flash (replace disk6 with your actual disk number)
    sudo dd if=ev3dev-stretch-ev3-generic-2020-04-10/ev3dev-stretch-ev3-generic-2020-04-10.img of=/dev/rdisk6 bs=4m

    # Wait silently - no output is normal - takes 10-15 minutes
    # When done, eject safely
    diskutil eject /dev/disk6



Step 4 — Insert and boot
Remove microSD card from laptop
Insert into the slot on the side of the EV3 brick
Press the centre button to turn on the EV3
Wait 2 minutes for first boot - you will see ev3dev logo
When the menu appears showing File Browser, Device Browser etc
the brick is ready
---
Part 2 — Connecting to the EV3
Step 1 — Connect USB cable
Plug the mini USB end into the top of the EV3 brick.
Plug the USB-A end into your laptop.
Step 2 — Open SSH connection
On Windows — open Command Prompt:
Start menu > type "cmd" > press Enter
On Mac — open Terminal:
Applications > Utilities > Terminal
Step 3 — Connect via SSH
Type this command and press Enter:
    ssh robot@ev3dev.local

If asked "Are you sure you want to continue connecting?" type:
yes
When asked for password type:
maker
You will see the ev3dev welcome screen and the prompt:
robot@ev3dev:~$
You are now inside the EV3 and can run commands.
---
Part 3 — Verifying Sensor Connections
Before running the program, verify that all sensors are connected
to the correct ports using these commands:
    # List all connected sensors
ls /sys/class/lego-sensor/
    # Check sensor 0 type and port
    cat /sys/class/lego-sensor/sensor0/driver\_name
    cat /sys/class/lego-sensor/sensor0/address

    # Check sensor 1 type and port
    cat /sys/class/lego-sensor/sensor1/driver\_name
    cat /sys/class/lego-sensor/sensor1/address

    # Check sensor 2 type and port
    cat /sys/class/lego-sensor/sensor2/driver\_name
    cat /sys/class/lego-sensor/sensor2/address



Expected output:
sensor0 = lego-ev3-touch   on ev3-ports:in1
sensor1 = lego-ev3-color   on ev3-ports:in3
sensor2 = lego-ev3-ir      on ev3-ports:in4
If any sensor is on a different port, update the port constants
at the top of morse_robot.py before running.
---
Part 4 — Uploading the Program
Option A — Using nano (type directly on EV3)
In your SSH session type:
    nano morse_robot.py

This opens a text editor. Paste the program code.
When done:
Press Ctrl+X
Press Y
Press Enter
Option B — Using SCP (copy file from laptop)
On Windows (in Command Prompt):
scp morse_robot.py robot@ev3dev.local:/home/robot/
On Mac (in Terminal):
scp morse_robot.py robot@ev3dev.local:/home/robot/
Verify the file is there
    ls /home/robot/

You should see morse_robot.py listed.
---
Part 5 — Running the Program
Method 1 — Run via SSH terminal (shows output on laptop)
In your SSH session:
    python3 morse_robot.py

The terminal will show all sensor readings, calibration, dots,
dashes, and the final decoded message.
To stop the program at any time:
Press Ctrl+C
The robot will stop immediately.
Method 2 — Run via brickrun (shows output on EV3 screen)
First make the file executable:
    chmod +x morse_robot.py

Then run using brickrun:
    brickrun /home/robot/morse_robot.py

The EV3 screen will show the program output instead of the terminal.
This is the recommended method for demonstration.
---
Part 6 — Operating the Robot
Once the program is running:
Step 1 — Place robot on track
Position the robot at the start of the Morse code track.
The colour sensor must be 1-2cm above the track surface.
The black edge must be on the LEFT.
The green edge must be on the RIGHT.
Step 2 — Start
Press the TOUCH SENSOR (the button on the sensor connected to port 1).
The robot will beep and begin driving.
Step 3 — During the run
The robot will:
Follow the track automatically
Print DOT and DASH readings to the terminal
Show "Calibrating..." then "Unit=X.XXX" on screen
Step 4 — Long white gap (mid-message pause)
If the track has a long white gap the robot will stop and beep.
The screen shows "1x=Go  2x=End"
Press touch sensor ONCE within 2 seconds to continue reading
Press touch sensor TWICE within 2 seconds to finish and show message
Step 5 — Obstacle detection
Place any object in front of the infrared sensor while running.
The robot stops and shows "OBSTACLE!" on screen.
Remove the object and the robot resumes automatically.
Step 6 — End of message
When the robot reaches the green right edge it stops automatically.
The decoded message appears on the EV3 screen and in the terminal.
The message stays on screen for 10 seconds then the program exits.
---
Part 7 — Colour Sensor Values
These are the colour values confirmed on the physical track.
If using a different track, run the test script below first.
    BLACK = 1   (left edge)
RED   = 5   (Morse mark)
WHITE = 6   (gap between marks)
GREEN = 3   (right edge)

Quick colour test script
Run this to check values on a new track:
    python3 -c "
from ev3dev2.sensor import INPUT_3
from ev3dev2.sensor.lego import ColorSensor
import time
cs = ColorSensor(INPUT_3)
cs.mode = 'COL-COLOR'
while True:
print(cs.color)
time.sleep(0.3)
"

Move the sensor over each colour and note the numbers.
Press Ctrl+C to stop.
Update BLACK, RED, WHITE, GREEN constants in morse_robot.py
if values differ.
---
Part 8 — Speed Tuning
If the robot reads incorrectly, adjust these constants in the
top section of morse_robot.py:
    BASE_SPEED = 100   # Overall forward speed (50-200)
TURN_SPEED = 30    # Steering correction amount (10-60)

If robot falls off track: reduce TURN_SPEED
If robot misses marks: reduce BASE_SPEED
If robot is too slow: increase BASE_SPEED gradually
---
Part 9 — Troubleshooting
Problem: "ssh: Could not resolve hostname ev3dev.local"
Solution: Make sure USB cable is connected and EV3 is fully booted.
Try connecting again after 30 seconds.
Try: ssh robot@192.168.0.1
Problem: "DeviceNotFound: ColorSensor is not connected"
Solution: Check sensor is plugged into correct port.
Run sensor verification commands from Part 3.
Update port constants in morse_robot.py.
Problem: Robot reads wrong colours (all zeros)
Solution: Sensor is too far from track.
Lower the robot so sensor is 1-2cm from surface.
Problem: Robot drives off the track immediately
Solution: Check black edge is on LEFT and green on RIGHT.
Swap the steer_left and steer_right logic if needed.
Problem: Message reads as wrong letters
Solution: Run multiple times and check if consistent.
If inconsistent: reduce BASE_SPEED.
If consistently wrong: check colour values match track.
Problem: Motors keep running after Ctrl+C
Solution: Run this emergency stop command:
python3 -c "from ev3dev2.motor import LargeMotor, OUTPUT_B, OUTPUT_C; LargeMotor(OUTPUT_B).stop(); LargeMotor(OUTPUT_C).stop()"
---
File Structure
    morse_robot.py    Main program file
README.md         This file

---
Dependencies
All dependencies are included in the ev3dev image.
No additional installation required.
    ev3dev2           EV3 Python library (pre-installed)
Python 3          Interpreter (pre-installed on ev3dev)

---
References
Braitenberg, V. (1984) Vehicles: Experiments in Synthetic Psychology.
Cambridge, MA: MIT Press.
ev3dev (2020) ev3dev Python library.
https://ev3dev-lang.readthedocs.io
ITU (2009) ITU-R M.1677-1: International Morse Code. Geneva: ITU.
GEARS Simulator: https://gears.aposteriori.com.sg
---
Module Information
Module:     CS3S662 Robotics and Autonomous Systems
Assessment: Coursework 2 - Morse Reading Robot
Weight:     50%
Deadline:   27th April 2026
