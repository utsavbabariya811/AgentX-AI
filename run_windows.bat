@echo off
set "ROOT=%~dp0"
pushd "%ROOT%"
if not exist "..\.venv" (
  py -m venv "..\.venv"
)
call "..\.venv\Scripts\activate.bat"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py
pause
popd
