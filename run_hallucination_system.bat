@echo off
REM Run the NovaOps hallucination detection system

echo ======================================================
echo NovaOps Hallucination Detection System Startup
echo ======================================================

REM Create necessary directories
if not exist logs mkdir logs
if not exist data\hallucinations mkdir data\hallucinations
if not exist data\memory_sharing mkdir data\memory_sharing

REM Run the hallucination system in interactive mode
python hallucination_system.py --interactive

pause
