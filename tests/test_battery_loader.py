import importlib.util
import os
from pathlib import Path
import re
import shutil
import tempfile
import uuid
import unittest
from unittest import mock
import zipfile
import numpy as np
import openpyxl

ROOT = Path(__file__).resolve().parents[1]
SOURCE = next(ROOT.glob('Year3*/*/03-*/*/src/battery_soh_regressor.py'))
spec = importlib.util.spec_from_file_location('battery_course', SOURCE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

PREPROCESS_SOURCE = next(ROOT.glob('Year3*/*/03-*/Projects-*Modulation*/*-Dir/preprocess_data.py'))
preprocess_spec = importlib.util.spec_from_file_location('battery_preprocess', PREPROCESS_SOURCE)
preprocess_module = importlib.util.module_from_spec(preprocess_spec)
preprocess_spec.loader.exec_module(preprocess_module)

LOADERS = (
    ('battery_soh_regressor', module.load_battery_data),
    ('preprocess_data', preprocess_module.load_battery_data),
)


class BatteryInputTests(unittest.TestCase):
    def _make_dir(self):
        directory = Path(os.environ.get('PORTFOLIO_TEST_TMP', tempfile.gettempdir())) / ('battery-loader-' + uuid.uuid4().hex)
        directory.mkdir(parents=True)
        self.addCleanup(shutil.rmtree, directory, ignore_errors=True)
        return directory

    def workbook(self, rows, *, write_only=False, strip_dimension=False, create_sheet=True):
        directory = self._make_dir()
        path = directory / 'sample.xlsx'
        wb = openpyxl.Workbook(write_only=write_only)
        ws = wb.create_sheet() if (write_only and create_sheet) else (None if write_only else wb.active)
        if ws is not None:
            for row in rows:
                ws.append(row)
        wb.save(path)
        wb.close()
        if strip_dimension:
            raw_path = directory / 'raw.xlsx'
            path.replace(raw_path)
            with zipfile.ZipFile(raw_path, 'r') as zin, zipfile.ZipFile(path, 'w') as zout:
                for item in zin.infolist():
                    data = zin.read(item.filename)
                    if item.filename.startswith('xl/worksheets/sheet') and item.filename.endswith('.xml'):
                        text = data.decode('utf-8')
                        text = re.sub(r'<dimension\b[^>]*/>', '', text)
                        data = text.encode('utf-8')
                    zout.writestr(item, data)
        return path

    def assert_closes_on_error(self, loader, path, expected_regex=None):
        opened = []
        real_load = openpyxl.load_workbook

        def tracked_load(*args, **kwargs):
            wb = real_load(*args, **kwargs)
            original_close = wb.close
            state = {'closed': False}

            def tracked_close():
                state['closed'] = True
                return original_close()

            wb.close = tracked_close
            opened.append(state)
            return wb

        with mock.patch.object(openpyxl, 'load_workbook', side_effect=tracked_load):
            if expected_regex is not None:
                with self.assertRaisesRegex(ValueError, expected_regex):
                    loader(path)
            else:
                with self.assertRaises(ValueError):
                    loader(path)
        self.assertEqual(len(opened), 1)
        self.assertTrue(opened[0]['closed'])

    def test_complete_finite_rows_only(self):
        path = self.workbook([['cc_duration', 'cv_duration', 'timeInterval', 'ica_max', 'SOH'],
                              [1, 2, 3, 4, 0.8], [None, 2, 3, 4, 0.9], ['bad', 2, 3, 4, 0.9]])
        x, y = module.load_battery_data(path)
        self.assertEqual(x.shape, (1, 4))
        self.assertAlmostEqual(float(y[0]), 0.8, places=6)

    def test_finite_double_outside_training_range_is_rejected(self):
        for value in ([1, 2, 3, 4, 1e40], [1e40, 2, 3, 4, 0.9]):
            path = self.workbook([['cc_duration', 'cv_duration', 'timeInterval', 'ica_max', 'SOH'],
                                  [1, 2, 3, 4, 0.8], value])
            for name, loader in LOADERS:
                with self.subTest(loader=name):
                    self.assert_closes_on_error(loader, path, "float32")

    def test_invalid_cells_skip_only_the_affected_rows_in_both_loaders(self):
        header = ['cc_duration', 'cv_duration', 'timeInterval', 'ica_max', 'SOH']
        invalid = []
        for value in ('bad', '—', 'N/A', '#N/A', '=3+1', 'nan', '-inf'):
            for pos in (1, 4):
                row = [1, 2, 3, 4, 0.9]
                row[pos] = value
                invalid.append(row)
        mixed = self.workbook([header, [1, 2, 3, 4, 0.8], *invalid, [5, '6', 7, 8, '0.7']])
        empty = self.workbook([header, *invalid])
        for name, loader in LOADERS:
            with self.subTest(loader=name):
                x, y = loader(mixed)
                np.testing.assert_array_equal(x, [[1, 2, 3, 4], [5, 6, 7, 8]])
                np.testing.assert_allclose(y, [0.8, 0.7])
                self.assert_closes_on_error(loader, empty, "No finite complete samples")

    def test_empty_workbook_rejected(self):
        path = self.workbook([['cc_duration', 'cv_duration', 'timeInterval', 'ica_max', 'SOH']])
        for name, loader in LOADERS:
            with self.subTest(loader=name):
                self.assert_closes_on_error(loader, path)

    def test_short_and_empty_rows_across_workbook_variants(self):
        rows = [
            ['cc_duration', 'cv_duration', 'timeInterval', 'ica_max', 'SOH'],
            [1, 2, 3, 4, 0.8],
            [],
            [1, 2],
            [1, 2, 3, 4],
            [None, 2, 3, 4, 0.85],
            [5, 6, 7, 8, 0.7],
        ]
        variants = (
            ('regular', {'write_only': False, 'strip_dimension': False}),
            ('write_only', {'write_only': True, 'strip_dimension': False}),
            ('no_dimension', {'write_only': False, 'strip_dimension': True}),
        )
        for variant, opts in variants:
            path = self.workbook(rows, **opts)
            for name, loader in LOADERS:
                with self.subTest(variant=variant, loader=name):
                    x, y = loader(path)
                    self.assertEqual(x.dtype, np.float32)
                    self.assertEqual(y.dtype, np.float32)
                    np.testing.assert_allclose(x, np.array([[1, 2, 3, 4], [5, 6, 7, 8]], dtype=np.float32))
                    np.testing.assert_allclose(y, np.array([0.8, 0.7], dtype=np.float32))

    def test_reordered_headers_with_short_rows(self):
        rows = [
            ['SOH', 'extra', 'ica_max', 'timeInterval', 'cv_duration', 'cc_duration'],
            [0.8, 99, 4, 3, 2],
            [0.8, None, 4, 3, 2, 1],
        ]
        path = self.workbook(rows, write_only=True)
        for name, loader in LOADERS:
            with self.subTest(loader=name):
                x, y = loader(path)
                np.testing.assert_allclose(x, np.array([[1, 2, 3, 4]], dtype=np.float32))
                np.testing.assert_allclose(y, np.array([0.8], dtype=np.float32))

    def test_missing_required_headers_rejected_and_closed(self):
        cases = (
            (['cc_duration', 'cv_duration', 'timeInterval', 'ica_max'], 'SOH'),
            (['cc_duration', 'timeInterval', 'SOH'], 'cv_duration'),
        )
        for headers, missing_col in cases:
            path = self.workbook([headers, [1, 2, 3, 4]])
            for name, loader in LOADERS:
                with self.subTest(missing=missing_col, loader=name):
                    self.assert_closes_on_error(loader, path, expected_regex=missing_col)

    def test_empty_sheet_and_no_active_sheet_rejected_and_closed(self):
        empty_regular = self.workbook([])
        empty_write_only = self.workbook([], write_only=True, create_sheet=True)
        no_sheet_write_only = self.workbook([], write_only=True, create_sheet=False)
        for label, path in (
            ('empty_regular', empty_regular),
            ('empty_write_only', empty_write_only),
            ('no_sheet_write_only', no_sheet_write_only),
        ):
            for name, loader in LOADERS:
                with self.subTest(case=label, loader=name):
                    self.assert_closes_on_error(loader, path)


if __name__ == '__main__':
    unittest.main()
