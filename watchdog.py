
# watchdog.py - The Watchdog System

import psutil
import time
import csv
from datetime import datetime

CPU_THRESHOLD = 80
MEMORY_THRESHOLD = 80
VIOLATIONS_NEEDED = 3

violation_counts = {}
CSV_FILE = "watchdog_results.csv"

print("Watchdog System Started...")

# Prepare CPU readings
for p in psutil.process_iter():
    try:
        p.cpu_percent(None)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        pass

try:
    while True:
        for p in psutil.process_iter(['pid', 'name']):
            try:
                pid = p.info['pid']
                name = p.info['name']

                # Ignore System Idle Process
                if pid == 0 or name == "System Idle Process":
                    continue

                cpu = p.cpu_percent(None)
                memory = p.memory_percent()

                if cpu > CPU_THRESHOLD or memory > MEMORY_THRESHOLD:
                    violation_counts[pid] = violation_counts.get(pid, 0) + 1

                    print(f"{name}: Violation {violation_counts[pid]}")

                    if violation_counts[pid] >= VIOLATIONS_NEEDED:
                        print(f"WARNING! High usage: {name}")

                        with open(CSV_FILE, "a", newline="") as f:
                            writer = csv.writer(f)

                            if f.tell() == 0:
                                writer.writerow(
                                    ["Time", "PID", "Name", "CPU", "Memory"]
                                )

                            writer.writerow([
                                datetime.now(), pid, name, cpu, memory
                            ])

                        violation_counts[pid] = 0

                else:
                    violation_counts[pid] = 0

            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        time.sleep(2)

except KeyboardInterrupt:
    print("Watchdog stopped.")
