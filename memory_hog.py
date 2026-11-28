import time

data = []

print("Memory Hog Started")

for i in range(50):
    data.append("X" * 10_000_000)
    print(f"Allocated {(i + 1) * 10} MB")
    time.sleep(0.5)

print("Memory Hog Finished - Holding memory for 30 seconds")
time.sleep(30)