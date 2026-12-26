"""Check archived Vivado source sets and simulate standalone logic with Icarus."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DIGITAL = next(ROOT.glob("Year2-*/*/*-Digital-Electronics-and-FPGA"))
DAQ = next(ROOT.glob("Year3-*/*/*-Data-Acquisition-and-Processing/*-epr2"))
PROJECTS = sorted([*DIGITAL.rglob("*.xpr"), *DAQ.rglob("*.xpr")])
IVERILOG = os.environ.get("IVERILOG") or shutil.which("iverilog")
VVP = os.environ.get("VVP") or shutil.which("vvp")


def files(project, name=None):
    for group in ET.parse(project).iter("FileSet"):
        if name and group.get("Name") != name:
            continue
        for item in group.findall("File"):
            if name and item.find('.//Attr[@Name="AutoDisabled"][@Val="1"]') is not None:
                continue
            ref = item.get("Path").replace("$PPRDIR", ".")
            yield (project.parent / ref.replace("$PSRCDIR", project.stem + ".srcs")).resolve()


class VivadoSources(unittest.TestCase):
    def test_references(self):
        self.assertEqual(len(PROJECTS), 15)
        for project in PROJECTS:
            paths = list(files(project))
            with self.subTest(project=project):
                for path in paths:
                    self.assertTrue(path.is_relative_to(ROOT), path)
                    if path.is_file():
                        continue
                    # Vivado may keep the logical XCI inside a core container.
                    container = path.parent.with_suffix(".xcix")
                    self.assertEqual(path.suffix, ".xci", path)
                    self.assertIn(container, paths)
                    with zipfile.ZipFile(container) as archive:
                        self.assertIn(f"{path.parent.name}/{path.name}", archive.namelist())

    def test_acquisition_ip_and_waveform(self):
        for project in DAQ.rglob("*.xpr"):
            with self.subTest(project=project):
                for name in ("PLL", "ROM_WAVE", "adc_fifo", "ILA"):
                    ip, = files(project, name)
                    self.assertEqual(ip.name, name + ".xci")
                rom, = files(project, "ROM_WAVE")
                coe, = (elt.text for elt in ET.parse(rom).iter()
                        if elt.text and "PARAM_VALUE.Coe_File" in elt.attrib.values())
                wave = (rom.parent / coe).resolve()
                self.assertEqual(wave, project.parent / "sin512.coe")
                data = wave.read_text(encoding="ascii").split("=")[-1].strip().rstrip(";")
                samples = [int(n, 16) for n in data.split(",")]
                self.assertEqual(len(samples), 512)
                self.assertTrue(all(0 <= n <= 255 for n in samples))


@unittest.skipUnless(IVERILOG and VVP, "Icarus Verilog and vvp required")
class VivadoLogic(unittest.TestCase):
    def simulate(self, sources, top, bench=None):
        # Stage only selected files: some Windows tool builds cannot open Unicode paths.
        with tempfile.TemporaryDirectory() as temp:
            work = Path(temp)
            names = []
            for source in sources:
                if source.suffix == ".v":
                    shutil.copyfile(source, work / source.name)
                    names.append(source.name)
            if bench:
                (work / "check.v").write_text(bench, encoding="ascii")
                names.append("check.v")
            subprocess.run([IVERILOG, "-g2005", "-s", top, "-o", "dut", *names],
                           check=True, cwd=work, timeout=20)
            result = subprocess.run([VVP, "dut"], check=True, cwd=work, timeout=20,
                                    text=True, capture_output=True)
            self.assertIn("PASS:", result.stdout)

    def test_converter(self):
        project = next(p for p in PROJECTS if p.stem == "project_2")
        self.simulate([*files(project, "sources_1"), *files(project, "sim_1")], "Converter_tb")

    def test_display(self):
        project = next(p for p in PROJECTS if p.stem == "project_4")
        self.simulate(files(project, "sources_1"), "display_tb", r"""
module display_tb;
    reg clk = 0, rst = 0;
    reg [31:0] value;
    reg [1:0] mode = 0;
    wire [5:0] an;
    wire [7:0] seg;
    integer i;
    display_control dut(clk, rst, value, 8'h2b, mode, an, seg);
    task tick;
        begin #1 clk = 1; #1 clk = 0; #1; end
    endtask
    task check;
        input [31:0] bits;
        input [23:0] expected;
        begin
            value = bits;
            tick;
            if (dut.blank !== 0 ||
                {dut.digit[5], dut.digit[4], dut.digit[3],
                 dut.digit[2], dut.digit[1], dut.digit[0]} !== expected)
                $fatal(1, "Bad display for %h", bits);
        end
    endtask
    task invalid;
        input [31:0] bits;
        begin
            value = bits;
            tick;
            if (seg !== 8'hff) $fatal(1, "Expected blank for %h", bits);
        end
    endtask
    initial begin
        rst = 1; tick; rst = 0;
        check(32'h00000000, 24'h000000);
        check(32'h80000000, 24'h000000);
        check(32'h00000001, 24'h000000);
        check(32'h3fa00000, 24'h001250);
        mode = 2;
        check(32'h3eaaaaab, 24'h000333);
        mode = 3;
        check(32'h4479ffff, 24'h999999);
        invalid(32'h447a0000);
        invalid(32'hbf800000);
        invalid(32'h7f800000);
        invalid(32'h7fc00000);
        mode = 1;
        check(32'h7fc00000, 24'h00002b);
        mode = 0;
        rst = 1; tick; rst = 0;
        value = 32'h3fa00000;
        for (i = 1; i <= 12; i = i + 1) begin
            dut.refresh_counter = 0;
            tick;
            if (an !== ~(6'b1 << (i % 6)) || seg[7] !== (i % 6 != 3))
                $fatal(1, "Scan mismatch at %d", i);
        end
        $display("PASS: display");
    end
endmodule
""")

    def test_integer_normalization(self):
        for project in PROJECTS:
            if project.stem != "cacu":
                continue
            with self.subTest(project=project):
                self.simulate(files(project, "sources_1"), "normalize_tb", r"""
module normalize_tb;
    reg [31:0] value;
    wire [31:0] result;
    float_to_ieee754 dut(value, result);
    task check;
        input [31:0] n, expected;
        begin
            value = n; #1;
            if (result !== expected) $fatal(1, "Bad conversion for %d", n);
        end
    endtask
    initial begin
        check(0, 0);
        check(3, 32'h40400000);
        check(10, 32'h41200000);
        check(32'h80000000, 32'h4f000000);
        check(32'hffffffff, 32'h4f7fffff);
        $display("PASS: unsigned integer normalization");
    end
endmodule
""")


if __name__ == "__main__":
    unittest.main()
