import hashlib
import os
import tempfile
from pathlib import Path
import openpyxl
import numpy as np

def load_battery_data(file_path):
    print(f"Loading battery data from {os.path.basename(file_path)}...")
    wb = openpyxl.load_workbook(file_path, read_only=True)
    X = []
    y = []
    try:
        sheet = wb.active
        if sheet is None:
            raise ValueError(f"No active worksheet in {file_path}")

        # Read headers
        header_row = next(sheet.iter_rows(max_row=1), None)
        if header_row is None:
            raise ValueError(f"Missing header row in {file_path}")
        headers = [cell.value for cell in header_row]

        # Map headers to indices
        required = ('cc_duration', 'cv_duration', 'timeInterval', 'ica_max', 'SOH')
        missing = [name for name in required if name not in headers]
        if missing:
            raise ValueError(f"Missing required column(s) {', '.join(missing)} in {file_path}")
        cc_idx, cv_idx, time_idx, ica_idx, soh_idx = (headers.index(name) for name in required)
        max_idx = max(cc_idx, cv_idx, time_idx, ica_idx, soh_idx)

        for row in sheet.iter_rows(min_row=2):
            vals = [cell.value for cell in row]
            if len(vals) <= max_idx:
                continue
            if any(v is None for v in [vals[cc_idx], vals[cv_idx], vals[time_idx], vals[ica_idx], vals[soh_idx]]):
                continue
            try:
                features = np.asarray([vals[cc_idx], vals[cv_idx], vals[time_idx], vals[ica_idx]], dtype=np.float64)
                target = float(vals[soh_idx])
            except (ValueError, TypeError):
                continue
            if not np.isfinite(features).all() or not np.isfinite(target):
                continue
            X.append(features)
            y.append(target)
    finally:
        wb.close()

    if not X:
        raise ValueError(f'No finite complete samples in {file_path}')
    with np.errstate(over="ignore"):
        features = np.asarray(X, dtype=np.float32)
        targets = np.asarray(y, dtype=np.float32)
    if not np.isfinite(features).all() or not np.isfinite(targets).all():
        raise ValueError(f"Samples outside float32 range in {file_path}")
    return features, targets


TRAIN_FILES = ("CS2_33.xlsx", "CS2_34.xlsx", "CS2_35.xlsx", "CS2_36.xlsx",
               "CS2_37.xlsx", "CS2_38.xlsx", "CX2_34.xlsx")
TEST_FILE = "CX2_36.xlsx"
DATA_DIR = (Path(__file__).resolve().parents[2]
            / "Project2-电池SOH健康度回归-Battery-SOH-Regression" / "src" / "CLACEdata")


def source_hashes():
    # Order identifies the training batteries and the held-out battery.
    return [hashlib.sha256((DATA_DIR / name).read_bytes()).hexdigest()
            for name in (*TRAIN_FILES, TEST_FILE)]


def load_prepared_data(path):
    with np.load(path, allow_pickle=False) as data:
        if "source_sha256" not in data or data["source_sha256"].tolist() != source_hashes():
            raise ValueError("Missing or stale data sources. Run preprocess_data.py again.")
        return tuple(data[key] for key in ("X_train", "y_train", "X_test", "y_test"))


def main():
    hashes = source_hashes()
    training = [load_battery_data(DATA_DIR / name) for name in TRAIN_FILES]
    X_train = np.vstack([x for x, _ in training])
    y_train = np.concatenate([y for _, y in training])
    X_test, y_test = load_battery_data(DATA_DIR / TEST_FILE)
    print(f"Loaded Train set size: {X_train.shape[0]} samples")
    print(f"Loaded Test set size: {X_test.shape[0]} samples")

    npz_path = Path(__file__).resolve().with_name("battery_data.npz")
    fd, name = tempfile.mkstemp(dir=npz_path.parent, suffix=".npz")
    try:
        with os.fdopen(fd, "wb") as staged:
            np.savez(staged, X_train=X_train, y_train=y_train, X_test=X_test, y_test=y_test,
                     source_sha256=hashes)
        if source_hashes() != hashes:
            raise RuntimeError("Workbooks changed during preprocessing")
        os.replace(name, npz_path)
    finally:
        Path(name).unlink(missing_ok=True)
    print(f"Data successfully saved to {npz_path}")


if __name__ == "__main__":
    main()
