This program takes network log files and uses a local LLM to analyze its' contents.
The LLM is instructed to look for potential intrusions and security threats.

How to run:
1. Edit the directory paths in the code.
  NEW_LOGS_DIR - Directory where logs to be analyzed are stored.
  OLD_LOGS_DIR - Directory where logs are stored post analysis.
  REPORTS_DIR - Directory where the generated analysis is stored.

2. Run analyzer.py.

Dependencies:
Ollama Python library
