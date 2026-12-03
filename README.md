# THE WORLD TODAY — 3 December 2026

[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/b/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Arifpratama19/news-image-20261203/rank.svg)](https://make.fun/b/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Arifpratama19/news-image-20261203/reward.svg)](https://make.fun/b/news-image-20261203)

A newspaper front page summing up Thursday 3 December 2026 in a single
1024×1024 image: 48 dated stories from 38 regions and beats, led by the
migrant boat disaster off Mauritania, with four illustrated scenes drawn in
code — the capsized boat, a drone strike over Ukraine, an LNG carrier hit in
the Strait of Hormuz, and the California floods — plus a markets ticker.

## How to run

Python 3.13, standard library only — no packages, no network, no fonts:

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

This writes a deterministic `entry.png` (1024×1024, byte-identical on every
run) to the output directory. An output path may also be given directly:

```sh
python3 main.py out/entry.png
```

The program implements its own 5×7 bitmap font and its own PNG encoder
(zlib + struct), so the image is drawn entirely from this repository.
