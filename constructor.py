import os
import shutil
import subprocess
import sys

"""This code automatically creates venv, downloads libs and compiles the server.exe"""

def build_exe(clean: bool):
    venv_path = "venv"
    python_bin = os.path.join(venv_path, "Scripts", "python.exe")
    libs = ['opencv-python',
            'mediapipe==0.10.14',
            'attrs',
            'pynput',
            'PyInstaller',
            'websockets']


    # Create virtual env is it was not found
    if not os.path.exists(venv_path):
        print("Virtual environment not found. Creating one...")
        subprocess.run([sys.executable, "-m", "venv", venv_path], check=True)

    # Installing/Updating dependencies
    print("Installing dependencies (cv2, mediapipe)...")
    subprocess.run([python_bin, "-m", "pip", "install", "--upgrade", "pip"], check=True)
    subprocess.run([python_bin, "-m", "pip", "install", *libs], check=True)

    try:
        subprocess.run([
            python_bin, "-m", "PyInstaller",
            "--onedir",
            "-y",
            "--clean",
            "--add-data=venv\Lib\site-packages\mediapipe;mediapipe/",
            "server.py"
        ], check=True)
    except subprocess.CalledProcessError as e:
        print(e)
        exit(1)

    print("Removing unnecessary files after compilation")

    if clean:
        for folder in ["build", "__pycache__"]:
            if os.path.exists(folder):
                shutil.rmtree(folder, ignore_errors=True)

        spec_file = f"server.spec"
        if os.path.exists(spec_file):
            os.remove(spec_file)


if __name__ == '__main__':
    build_exe(True)
