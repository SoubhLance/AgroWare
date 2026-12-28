@echo off
REM ============================================================================
REM  AgroWare - sequential headless training queue
REM
REM    a. EfficientNet-B0     (v3 leak-free split -> model_output_v3_leakfree\)
REM    b. DenseNet121
REM    c. ResNet50
REM    d. MobileNetV2
REM    e. comparison\compare_results.py  (-> comparison\leakfree_vs_original.txt)
REM    f. YOLO leaf detector with YOLOv8s (AGRO_YOLO_MODEL=yolov8s.pt)
REM
REM  Each step's start/end time and exit code go to logs\training_queue_<ts>.log.
REM  A failed step is logged and the queue continues (the steps are independent).
REM
REM  Usage: double-click, or from any folder:  scripts\run_training_queue.bat
REM  Dry run (checks + log only, nothing executed or registered):
REM         cmd /c "set QUEUE_DRY_RUN=1&& scripts\run_training_queue.bat"
REM  Tip:   keep the laptop plugged in and disable sleep while this runs.
REM ============================================================================
setlocal EnableExtensions EnableDelayedExpansion

REM --- project root = parent of this script's folder ---------------------------
pushd "%~dp0.."
set "ROOT=%CD%"
set "PY=%ROOT%\venv\python.exe"
set "NBDIR=%ROOT%\Model_training\notebooks"
set "KERNEL=agroware-venv"
set "KERNEL_DISPLAY=Python (AgroWare venv)"

for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do set "TS=%%i"
if not exist "%ROOT%\logs" mkdir "%ROOT%\logs"
set "LOG=%ROOT%\logs\training_queue_%TS%.log"
set /a FAILS=0
set "FAILED="

call :log "Queue started. Root=%ROOT%"
if defined QUEUE_DRY_RUN call :log "DRY RUN: nothing will be executed or registered."

REM --- preflight: interpreter ---------------------------------------------------
if not exist "%PY%" (
    call :log "FATAL: %PY% not found."
    goto :end
)

REM --- preflight: nbconvert (needed to execute notebooks headless) -------------
"%PY%" -c "import nbconvert, nbclient, nbformat" >nul 2>&1
if errorlevel 1 (
    call :log "FATAL: nbconvert/nbclient/nbformat are not installed in the venv."
    call :log "       Install once with:  venv\python.exe -m pip install nbconvert"
    call :log "       (pure-Python packages; does not touch numpy or pyarrow). Then re-run this script."
    if not defined QUEUE_DRY_RUN goto :end
)

REM --- preflight: kernel exists and points at THIS venv's python -----------------
REM "python3" resolves to D:\Anaconda's interpreter on this machine, so use a named kernel.
"%PY%" -m jupyter kernelspec list >> "%LOG%" 2>&1
"%PY%" -m jupyter kernelspec list 2>nul | findstr /r /c:"^ *%KERNEL% " >nul
if errorlevel 1 (
    call :log "Kernel '%KERNEL%' not found in 'jupyter kernelspec list'."
    call :register_kernel
) else (
    "%PY%" -c "import os,sys; from jupyter_client.kernelspec import KernelSpecManager as K; a=K().get_kernel_spec('%KERNEL%').argv[0]; print('kernel python:', a); sys.exit(0 if os.path.exists(a) and os.path.samefile(a, sys.executable) else 3)" >> "%LOG%" 2>&1
    if errorlevel 1 (
        call :log "Kernel '%KERNEL%' points at a different python."
        call :register_kernel
    ) else (
        call :log "Kernel '%KERNEL%' OK - launches %PY%"
    )
)

REM --- a-d: backbone notebooks (in place, as requested) -------------------------
call :run_nb "a. EfficientNet-B0" "%NBDIR%\efficientnetb0_training_pytorch.ipynb" ""
call :run_nb "b. DenseNet121"     "%NBDIR%\densenet121_training_pytorch.ipynb" ""
call :run_nb "c. ResNet50"        "%NBDIR%\resnet_training_pytorch (3).ipynb" ""
call :run_nb "d. MobileNetV2"     "%NBDIR%\mobilenetv2_training_pytorch.ipynb" ""

REM --- e: old vs new comparison ------------------------------------------------
call :log "START e. compare_results.py"
if defined QUEUE_DRY_RUN (
    call :log "END   e. compare_results.py exit=0 (dry run)"
    goto :step_f
)
"%PY%" -X utf8 "%ROOT%\comparison\compare_results.py" > "%ROOT%\comparison\leakfree_vs_original.txt" 2>&1
set "RC=!errorlevel!"
type "%ROOT%\comparison\leakfree_vs_original.txt"
type "%ROOT%\comparison\leakfree_vs_original.txt" >> "%LOG%"
call :log "END   e. compare_results.py exit=!RC!"
if not "!RC!"=="0" (
    set /a FAILS+=1
    set "FAILED=!FAILED! [e. compare_results]"
)

:step_f
REM --- f: YOLOv8s leaf detector --------------------------------------------------
REM Written to a separate executed copy so the YOLO26s run's outputs in the original
REM notebook are kept. Weights/metrics land in models\yolo\ keyed by model name.
set "AGRO_YOLO_MODEL=yolov8s.pt"
call :run_nb "f. YOLOv8s leaf detector" "%NBDIR%\yolo_detection_training.ipynb" "yolo_detection_training_yolov8s.ipynb"
set "AGRO_YOLO_MODEL="

:end
call :log "Queue finished. Failed steps: !FAILS! !FAILED!"
echo.
echo Log: %LOG%
popd
endlocal
exit /b 0


REM ============================================================================
REM  :run_nb  <step name>  <notebook path>  <output name or "" for in place>
REM ============================================================================
:run_nb
set "STEP=%~1"
set "NB=%~2"
set "OUTNAME=%~3"
if not exist "%NB%" (
    call :log "SKIP  %STEP%: notebook not found: %NB%"
    set /a FAILS+=1
    set "FAILED=!FAILED! [%STEP%: missing]"
    exit /b 0
)
if "%OUTNAME%"=="" (
    set "TARGET=--inplace"
) else (
    set "TARGET=--output %OUTNAME%"
)
call :log "START %STEP%  (%NB%)"
if defined QUEUE_DRY_RUN (
    call :log "      would run: nbconvert --execute !TARGET! kernel=%KERNEL% AGRO_YOLO_MODEL=%AGRO_YOLO_MODEL%"
    call :log "END   %STEP%  exit=0 (dry run)"
    exit /b 0
)
"%PY%" -m jupyter nbconvert --to notebook --execute !TARGET! "%NB%" --ExecutePreprocessor.timeout=-1 --ExecutePreprocessor.kernel_name=%KERNEL% >> "%LOG%" 2>&1
set "RC=!errorlevel!"
call :log "END   %STEP%  exit=!RC!"
if not "!RC!"=="0" (
    set /a FAILS+=1
    set "FAILED=!FAILED! [%STEP%]"
)
exit /b 0


REM ============================================================================
REM  :register_kernel   (ipykernel install --user, pointing at this venv)
REM ============================================================================
:register_kernel
if defined QUEUE_DRY_RUN (
    call :log "      would register: ipykernel install --user --name %KERNEL%"
    exit /b 0
)
call :log "Registering kernel '%KERNEL%' for %PY%"
"%PY%" -m ipykernel install --user --name %KERNEL% --display-name "%KERNEL_DISPLAY%" >> "%LOG%" 2>&1
if errorlevel 1 (
    call :log "FATAL: could not register kernel '%KERNEL%'. Notebook steps will fail."
) else (
    call :log "Kernel '%KERNEL%' registered."
)
exit /b 0


REM ============================================================================
REM  :log  <message>   -> console + log file, with timestamp
REM ============================================================================
:log
set "MSG=%~1"
for /f "delims=" %%t in ('powershell -NoProfile -Command "Get-Date -Format 'yyyy-MM-dd HH:mm:ss'"') do set "NOW=%%t"
echo [!NOW!] !MSG!
>> "%LOG%" echo [!NOW!] !MSG!
exit /b 0
