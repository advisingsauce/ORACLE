#These are various functions to explore the OS

import os
import subprocess as sp

#WRITE COMMAND LINES
def write_command(command):
    result = sp.run(command, shell=True, check=True, stdout=sp.PIPE, stderr=sp.PIPE, text=True)
    print(f"\033[1m{result.stdout}\033[0m")
