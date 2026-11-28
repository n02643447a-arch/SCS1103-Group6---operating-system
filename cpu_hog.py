
import time

print("CPU Hog Started - Using CPU for 30 seconds")

end = time.time() + 30

while time.time() < end:
    x = 0
    for i in range(1000000):
        x += i

print("CPU Hog Finished")
