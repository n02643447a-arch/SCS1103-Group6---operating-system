import psutil
import csv
import time
import datetime

CPU_THRESHOLD = 80.0
MEMORY_THRESHOLD = 80.0
VIOLATIONS_NEEDED = 3
SAMPLE_INTERVAL = 2
CSV_FILE = "watchdog_results.csv"

violation_counts = {}


def write_to_csv(timestamp, pid, name, status, cpu, memory,
                 violation_count, warning):
    with open(CSV_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            timestamp, pid, name, status,
            f"{cpu:.1f}", f"{memory:.1f}",
            violation_count, warning
        ])


try:
    with open(CSV_FILE, "x", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([
            "Date_Time", "PID", "Process_Name", "Status",
            "CPU_Percent", "Memory_Percent",
            "Violation_Count", "Warning_Issued"
        ])
except FileExistsError:
    pass


print("=== WATCHDOG SYSTEM STARTED ===")
print(f"CPU Threshold: {CPU_THRESHOLD}%")
print(f"Memory Threshold: {MEMORY_THRESHOLD}%")
print(f"Persistence Rule: {VIOLATIONS_NEEDED} consecutive violations")
print(f"Saving to: {CSV_FILE}")
print("Press CTRL+C to stop\n")


for proc in psutil.process_iter():
    try:
        proc.cpu_percent(interval=None)
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        continue


try:
    while True:
        for proc in psutil.process_iter(['pid', 'name', 'status']):
            try:
                info = proc.info
                pid = info['pid']
                name = info['name']
                status = info['status']

                cpu = proc.cpu_percent(interval=None)
                memory = proc.memory_percent()

                now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                warning = "No"

                if cpu > CPU_THRESHOLD or memory > MEMORY_THRESHOLD:
                    violation_counts[pid] = violation_counts.get(pid, 0) + 1
                    count = violation_counts[pid]

                    print(f"[{now}] VIOLATION {count}/{VIOLATIONS_NEEDED} - PID: {pid} | {name} | CPU: {cpu:.1f}% | Mem: {memory:.1f}%")

                    if count >= VIOLATIONS_NEEDED:
                        warning = "YES - WARNING ISSUED"
                        print(f">>> WARNING! {name} (PID {pid}) exceeded thresholds {VIOLATIONS_NEEDED} times! <<<")

                        write_to_csv(now, pid, name, status, cpu, memory, count, warning)
                        violation_counts[pid] = 0

                else:
                    if pid in violation_counts:
                        violation_counts[pid] = 0

                    print(f"[{now}] OK - PID: {pid} | {name} | CPU: {cpu:.1f}% | Mem: {memory:.1f}% | Status: {status}")

            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        print(f"\n--- Scan complete. Waiting {SAMPLE_INTERVAL} seconds... ---\n")
        time.sleep(SAMPLE_INTERVAL)

except KeyboardInterrupt:
    print("\nWatchdog Stopped by User.")