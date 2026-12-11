import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "keyframes.jpg")
OUT = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")

if not os.path.isfile(SRC):
    raise SystemExit("keyframes.jpg missing next to main.py")
if os.path.getsize(SRC) > 1_048_576:
    raise SystemExit("keyframes.jpg over the 1 MiB gate")

shutil.copyfile(SRC, OUT)
print(OUT)
