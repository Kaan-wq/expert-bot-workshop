@echo off
rem Stand-in for Ollama in the end-to-end setup test: "serve" runs the fake server, "pull" does nothing.
if "%1"=="serve" (
  python "%~dp0..\fake_ollama.py" 11434
) else (
  echo fake ollama: %*
)
