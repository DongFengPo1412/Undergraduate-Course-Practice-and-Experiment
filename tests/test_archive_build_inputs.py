"""Check the eight archived VS solutions and the STM32F746 export without IDEs."""

from pathlib import Path
import re
import runpy
import tempfile
import unittest
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
COURSE = next(ROOT.glob("Year2-*/*/*-Micro-Embedded-Systems"))
F746 = runpy.run_path(str(COURSE / "export_f746.py"))


def sources(project):
    return [node.get("Include") for node in ET.parse(project).iterfind(".//{*}ClCompile[@Include]")]


class ArchiveBuildInputs(unittest.TestCase):
    def test_nemo_course_inputs(self):
        script, = ROOT.glob("Year3-*/*/*-Pattern-Recognition/Project2-*/Source-*/NonParametric_Nemo.m")
        data = script.parents[2] / "Projects-模式识别大作业2"
        for name in ("array_sample.mat", "Mask.mat", "309.bmp", "311.bmp", "313.bmp", "315.bmp", "317.bmp"):
            with self.subTest(name=name):
                self.assertGreater((data / name).stat().st_size, 0)

    def test_solutions_and_filters(self):
        for course in ("C-Programming-Labs", "Computer-Software-Basics"):
            solutions = sorted(ROOT.glob(f"Year*/*/*-{course}/Labs-*/Lab*/*.sln"))
            self.assertEqual(len(solutions), 4)
            for solution in solutions:
                with self.subTest(solution=solution):
                    name, = re.findall(r'"([^"]+\.vcxproj)"', solution.read_text("utf-8-sig"))
                    project = solution.parent / name
                    files = sources(project)
                    self.assertCountEqual(files, sources(Path(str(project) + ".filters")))
                    mains = []
                    for entry in files:
                        path = project.parent / entry.replace("\\", "/")
                        code = re.sub(rb"/\*.*?\*/|//[^\n]*", b"", path.read_bytes(), flags=re.S)
                        if re.search(rb"\bint\s+main\s*\(", code):
                            mains.append(path.name)
                    if course == "C-Programming-Labs" and len(files) > 1:
                        self.assertEqual(mains, files)
                        project_xml = ET.parse(project)
                        self.assertEqual(project_xml.findtext(".//{*}LabEntry"), str(len(files)))
                        for i, item in enumerate(project_xml.iterfind(".//{*}ClCompile[@Include]"), 1):
                            exclude = item.find("{*}ExcludedFromBuild")
                            self.assertEqual(exclude.text, "true")
                            self.assertEqual(exclude.get("Condition"), f"'$(LabEntry)'!='{i}'")
                    else:
                        self.assertEqual(len(mains), 1)

    def test_f746_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "labs"
            F746["export"](dest)
            self.assertEqual({d.name for d in dest.iterdir()}, set(F746["LAYERS"]))
            for project in dest.iterdir():
                with self.subTest(name=project.name):
                    name = project.name
                    archive = F746["lab"](name)
                    main = Path("Core/Src/main.c")
                    self.assertEqual((project / main).read_bytes(), (archive / main).read_bytes())
                    for header in re.findall(rb'#include\s+"([^"]+)"', (archive / main).read_bytes()):
                        self.assertTrue((archive / "Core/Inc" / header.decode()).is_file(), header)
                    self.assertFalse((project / "Debug").exists())
                    self.assertEqual(ET.parse(project / ".project").findtext("name"), name)
                    ioc = (project / f"{name}.ioc").read_text("utf-8")
                    self.assertIn(f"ProjectManager.ProjectName={name}\n", ioc)
                    self.assertIn(f"ProjectManager.ProjectFileName={name}.ioc\n", ioc)
                    config = ET.parse(project / ".cproject")
                    for builder in config.iter("builder"):
                        self.assertIn("workspace_loc:/" + name + "}", builder.get("buildPath"))
                    for path in ("Core/Src/sysmem.c", "Core/Src/syscalls.c", "Core/Src/stm32f7xx_it.c",
                                 "Core/Startup/startup_stm32f746nghx.s", "STM32F746NGHX_FLASH.ld",
                                 "Drivers/CMSIS/Include/core_cm7.h", "Core/Inc/stm32f7xx_hal_conf.h"):
                        self.assertTrue((project / path).is_file(), path)
                    self.assertEqual((project / "Core/Src/dma.c").is_file(), name.startswith(("4", "5")))
                    self.assertEqual((project / "Core/Src/spi.c").is_file(), name == "6SmartGate")
            with self.assertRaises(FileExistsError):
                F746["export"](dest)
        with self.assertRaises(ValueError):
            F746["export"](COURSE)


if __name__ == "__main__":
    unittest.main()
