"""Assemble the five archived STM32F746 projects without changing their sources."""

import argparse
from pathlib import Path


COURSE = Path(__file__).resolve().parent

# Only shared build inputs absent from each archive come from earlier labs.
# Later layers replace matching files, in particular the UART/DMA interrupts.
LAYERS = {
    "2lunxvn": ("1LED",),
    "3zhongduan": ("1LED", "2lunxvn"),
    "4DMAcode": ("1LED", "2lunxvn"),
    "5DMAreceive": ("1LED", "2lunxvn", "4DMAcode"),
    "6SmartGate": ("1LED",),
}


def lab(name):
    (path,) = COURSE.glob(f"{name}-*")
    return path


def project_files(name):
    files = {}
    for layer in (*LAYERS[name], name):
        root = lab(layer)
        for pattern in ("*.ld", "Core/Startup/*.s", "Core/Inc/*.h", "Core/Src/*.c",
                        "Drivers/**/*.h", "Drivers/**/*.c", "Drivers/**/LICENSE.txt"):
            for src in root.glob(pattern):
                files[src.relative_to(root)] = src

    # The shared Cortex-M headers are identical. Never import device files from lab 7.
    cmsis = Path("Drivers/CMSIS")
    for header in (lab("7Project") / cmsis / "Include").glob("*.h"):
        files[cmsis / "Include" / header.name] = header
    files[cmsis / "LICENSE.txt"] = lab("7Project") / cmsis / "LICENSE.txt"
    for filename in ("syscalls.c", "sysmem.c"):
        path = Path("Core/Src") / filename
        files[path] = lab("2lunxvn") / path

    # Always use this project's own entry point and CubeIDE configuration.
    for filename in ("Core/Src/main.c", ".project", ".cproject", f"{name}.ioc"):
        files[Path(filename)] = lab(name) / filename
    return files


def export(destination):
    destination = destination.resolve()
    if destination.is_relative_to(COURSE.parents[2]):
        raise ValueError("Choose a new directory outside the repository")
    destination.mkdir(exist_ok=False)
    for name in LAYERS:
        for path, source in project_files(name).items():
            target = destination / name / path
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as output:
                output.write(source.read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="New directory outside the repository")
    args = parser.parse_args()
    try:
        export(args.destination)
    except (OSError, ValueError) as error:
        parser.error(str(error))
