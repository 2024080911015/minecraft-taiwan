# Backward-compatible entry point.
#
# This project now generates a Minecraft Bedrock behavior pack. The old file
# name mentioned "datapack", which is a Java Edition feature and was confusing.

from pathlib import Path
import runpy


SCRIPT = Path(__file__).with_name("02_png_to_bedrock_pack.py")


if __name__ == "__main__":
    runpy.run_path(str(SCRIPT), run_name="__main__")
