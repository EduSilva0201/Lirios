"""Recria os dados do buquê usados pela versão web."""

import struct
from pathlib import Path

from lirios import buque


if __name__ == "__main__":
    destino = Path(__file__).with_name("pontos.bin")
    with destino.open("wb") as arquivo:
        for x, y, z, (r, g, b), luz in buque():
            arquivo.write(struct.pack("<hhhBBBB", round(x * 10000),
                                      round(y * 10000), round(z * 10000),
                                      r, g, b, round(luz * 255)))

