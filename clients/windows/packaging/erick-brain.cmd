@echo off
rem Start the bundled Erick brain on ws://127.0.0.1:8765 (loopback only).
rem Then, in another terminal: erick-windows --text "..." [--private APP]
"%~dp0brain\python\python.exe" -B -m erick.cli serve %*
