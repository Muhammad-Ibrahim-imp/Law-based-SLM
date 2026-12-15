@echo off
setlocal
set "RUN=%~dp0..\results\laya_routing\c-20261115-finalist-02"
set "PYTHONPATH=%RUN%\runtime\3a38cbe83f6ef556f3125fb0065fdc5a55d05792"
set "HF_HUB_OFFLINE=1"
set "TRANSFORMERS_OFFLINE=1"
if not exist "%RUN%\.venv\Scripts\python.exe" (
    echo Local Laya environment is missing. See reports\laya_evaluation.md.
    exit /b 1
)
if not exist "%PYTHONPATH%\laya\train.py" (
    echo Pinned Laya source is missing. See reports\laya_evaluation.md.
    exit /b 1
)
"%RUN%\.venv\Scripts\python.exe" "%~dp0run_laya_router.py" %*
exit /b %ERRORLEVEL%
