import psutil
import csv
import time
import datetime

# Monitoring settings
CPU_THRESHOLD = 80.0
MEMORY_THRESHOLD = 80.0
VIOLATIONS_NEEDED = 3
SAMPLE_INTERVAL = 2

violation_counts = {}

CSV_FILE = "watchdog_results.csv"

# Create CSV file and headings if it does not exist
try:
    with open(CSV_FILE, "x", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([
            "Date_Time",
            "PID",
            "Process_Name",
            "Status",
            "CPU_Percent",
            "Memory_Percent",
            "Violation_Count",
            "Warning_Issued"
        ])
except FileExistsError:
    pass

print("================================")
print("   WATCHDOG SYSTEM STARTED")
print("================================")

print("CPU Threshold:", CPU_THRESHOLD, "%")
print("Memory Threshold:", MEMORY_THRESHOLD, "%")
print("Required Violations:", VIOLATIONS_NEEDED)
print("Sampling Interval:", SAMPLE_INTERVAL, "seconds")

# Prepare CPU measurements
for process in psutil.process_iter():
    try:
        process.cpu_percent(interval=None)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        continue

print("\nMonitoring processes. Press CTRL+C to stop.")

try:
    while True:

        for process in psutil.process_iter(
            ['pid', 'name', 'status']
        ):
            try:
                pid = process.info['pid']
                name = process.info['name']
                status = process.info['status']

                cpu = process.cpu_percent(interval=None)
                memory = process.memory_percent()

                now = datetime.datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )

                warning = "No"

                # Check CPU and memory thresholds
                if cpu > CPU_THRESHOLD or memory > MEMORY_THRESHOLD:

                    violation_counts[pid] = (
                        violation_counts.get(pid, 0) + 1
                    )

                    count = violation_counts[pid]

                    print(
                        "VIOLATION", count,
                        "| PID:", pid,
                        "| Name:", name,
                        "| CPU:", round(cpu, 2),
                        "| Memory:", round(memory, 2)
                    )

                    # Issue warning after 3 violations
                    if count >= VIOLATIONS_NEEDED:

                        warning = "YES - WARNING ISSUED"

                        print(
                            "WARNING! Process",
                            name,
                            "has exceeded the threshold 3 times!"
                        )

                        violation_counts[pid] = 0

                else:
                    violation_counts[pid] = 0

                # Save process information
                with open(CSV_FILE, "a", newline="") as file:
                    writer = csv.writer(file)

                    writer.writerow([
                        now,
                        pid,
                        name,
                        status,
                        round(cpu, 2),
                        round(memory, 2),
                        violation_counts.get(pid, 0),
                        warning
                    ])

            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        print("\nScan complete. Waiting 2 seconds...\n")

        time.sleep(SAMPLE_INTERVAL)

except KeyboardInterrupt:
    print("\nWatchdog System stopped by user.")