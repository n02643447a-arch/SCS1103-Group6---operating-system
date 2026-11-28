
# Controlled CPU-intensive task - Chapter 3 Testing
# Run this in a second VS Code terminal while watchdog is running

import time

print("CPU Hog Started - This will use 100% CPU for 30 seconds")

end = time.time() + 30

while time.time() < end:
    x = 0
    for i in range(1000000):
        x = x + i

print("CPU Hog Finished")
