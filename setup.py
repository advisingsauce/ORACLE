#This file will turn the AI into an app
from cx_Freeze import setup, Executable

setup(
    name="AI Assistant",
    version="0.1",
    description="An AI Assistant",
    executables=[Executable("main.py")],
)
