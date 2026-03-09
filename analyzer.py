import ollama
import os
import shutil
from pathlib import Path
from datetime import datetime

NEW_LOGS_DIR = Path("new_logs") #directory for logs to be analyzed
OLD_LOGS_DIR = Path("old_logs") #directory previously analyzed logs
REPORTS_DIR = Path("reports") #directory for completed reports
MODEL = "llama3.2:1b" #select which model to use
CHUNK_SIZE = 100  # lines per chunk, adjust depending on model capabilities

def analyze_log_chunk(chunk: str) -> str:
    response = ollama.chat(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a network security analyst. Analyze log entries and identify: suspicious activity, source IPs/ports/protocols, potential threats, and provide a concise summary."
            },
            {
                "role": "user",
                "content": f"Analyze these network log entries:\n\n{chunk}"
            }
        ]
    )
    return response['message']['content']

def process_file(log_file: Path, report_file) -> None:
    print(f"  Analyzing: {log_file.name}")
    report_file.write(f"\n{'='*60}\n")
    report_file.write(f"FILE: {log_file.name}\n")
    report_file.write(f"{'='*60}\n")

    with open(log_file, "r", errors="replace") as f:
        lines = f.readlines()

    if not lines:
        report_file.write("  (empty file)\n")
        return

    # Process in chunks
    for i in range(0, len(lines), CHUNK_SIZE):
        chunk = "".join(lines[i:i + CHUNK_SIZE])
        chunk_num = (i // CHUNK_SIZE) + 1
        total_chunks = (len(lines) + CHUNK_SIZE - 1) // CHUNK_SIZE
        print(f"    Chunk {chunk_num}/{total_chunks}...")
        report_file.write(f"\n--- Chunk {chunk_num}/{total_chunks} (lines {i+1}-{min(i+CHUNK_SIZE, len(lines))}) ---\n")
        analysis = analyze_log_chunk(chunk)
        report_file.write(analysis + "\n")
        report_file.flush()

def main():
    # Setup directories
    NEW_LOGS_DIR.mkdir(exist_ok=True)
    OLD_LOGS_DIR.mkdir(exist_ok=True)
    REPORTS_DIR.mkdir(exist_ok=True)

    log_files = [f for f in NEW_LOGS_DIR.iterdir() if f.is_file()]
    
    if not log_files:
        print("No log files found in 'new_logs/'.")
        return

    print(f"Found {len(log_files)} file(s) to process.\n")

    # Timestamped report filename
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    report_path = REPORTS_DIR / f"report_{timestamp}.txt"

    with open(report_path, "a") as report_file:
        report_file.write(f"LOG ANALYSIS REPORT\n")
        report_file.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        report_file.write(f"{'='*60}\n")

        for log_file in sorted(log_files):
            try:
                process_file(log_file, report_file)
                # Move to old_logs after successful analysis
                dest = OLD_LOGS_DIR / log_file.name
                shutil.move(str(log_file), str(dest))
                print(f"  Moved to old_logs/\n")
            except Exception as e:
                print(f"  Error processing {log_file.name}: {e}\n")

    print(f"Done! Report saved to: {report_path}")

if __name__ == "__main__":
    main()