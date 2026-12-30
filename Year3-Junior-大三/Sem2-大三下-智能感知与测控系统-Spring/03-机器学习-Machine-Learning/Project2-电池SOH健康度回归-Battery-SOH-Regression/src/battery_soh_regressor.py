# scratch_train_regressor.py
import os
import tempfile
import openpyxl
import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import matplotlib.pyplot as plt

# Configure matplotlib for headless environment
import matplotlib
matplotlib.use('Agg')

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

def regression_metrics(actual, predicted):
    actual = np.asarray(actual, dtype=np.float64)
    predicted = np.asarray(predicted, dtype=np.float64)
    if actual.ndim != 1 or not actual.size or actual.shape != predicted.shape:
        raise ValueError("Expected matching, non-empty SOH vectors")
    residual = actual - predicted
    mse = float(np.mean(residual ** 2))
    mae = float(np.mean(np.abs(residual)))
    if not np.isfinite([mse, mae]).all():
        raise ValueError("Non-finite SOH predictions or errors")
    if actual.size < 2:
        return mse, mae, None, "fewer than two test samples"
    if np.all(actual == actual[0]):
        return mse, mae, None, "constant test target"
    total = np.sum((actual - actual.mean()) ** 2)
    r2 = float(1.0 - np.sum(residual ** 2) / total)
    if not np.isfinite(r2):
        raise ValueError("Non-finite R2")
    return mse, mae, r2, None


def save_checked_model(path, model, x_min, x_max, sample):
    if not all(torch.isfinite(t).all() for t in model.state_dict().values()):
        raise ValueError("Non-finite model parameters")
    payload = {"model_state_dict": model.state_dict(),
               "X_min": x_min.tolist(), "X_max": x_max.tolist()}
    # Verify the serialized checkpoint with the same scaler and one raw sample.
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(path))) as tmp:
        staged = os.path.join(tmp, "battery_model.pth")
        torch.save(payload, staged)
        saved = torch.load(staged, map_location="cpu", weights_only=True)
        model.load_state_dict(saved["model_state_dict"], strict=True)
        lo, hi = (np.asarray(saved[key], dtype=np.float32) for key in ("X_min", "X_max"))
        if not np.array_equal(lo, x_min) or not np.array_equal(hi, x_max):
            raise ValueError("Invalid scaling parameters")
        span = hi - lo
        span[span == 0] = 1
        probe = torch.as_tensor((sample - lo) / span, device=next(model.parameters()).device)
        model.eval()
        with torch.no_grad():
            if not torch.isfinite(model(probe)).all():
                raise ValueError("Non-finite checkpoint prediction")
        os.replace(staged, path)


def main():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    torch.manual_seed(42)
    np.random.seed(42)
    data_dir = os.path.join(current_dir, "CLACEdata")
    
    train_files = [
        "CS2_33.xlsx", "CS2_34.xlsx", "CS2_35.xlsx", 
        "CS2_36.xlsx", "CS2_37.xlsx", "CS2_38.xlsx",
        "CX2_34.xlsx"
    ]
    test_file = "CX2_36.xlsx"
    
    missing = [name for name in train_files + [test_file]
               if not os.path.isfile(os.path.join(data_dir, name))]
    if missing:
        raise FileNotFoundError(f"Missing SOH workbooks in {data_dir}: {', '.join(missing)}")

    # 1. Load data
    X_train_list = []
    y_train_list = []
    
    for f in train_files:
        fp = os.path.join(data_dir, f)
        X_f, y_f = load_battery_data(fp)
        X_train_list.append(X_f)
        y_train_list.append(y_f)
    X_train = np.vstack(X_train_list)
    y_train = np.concatenate(y_train_list)
    
    test_fp = os.path.join(data_dir, test_file)
    X_test, y_test = load_battery_data(test_fp)
    
    print(f"Train set size: {X_train.shape[0]} samples")
    print(f"Test set size: {X_test.shape[0]} samples")
    
    # 2. Normalize features (MinMax scaling)
    X_min = X_train.min(axis=0)
    X_max = X_train.max(axis=0)
    # Avoid division by zero
    X_range = X_max - X_min
    if not np.isfinite(X_range).all():
        raise ValueError("Non-finite feature range")
    X_range[X_range == 0] = 1.0
    
    X_train_norm = (X_train - X_min) / X_range
    X_test_norm = (X_test - X_min) / X_range
    if not np.isfinite(X_train_norm).all() or not np.isfinite(X_test_norm).all():
        raise ValueError("Non-finite normalized features")
    
    # 3. Create PyTorch datasets & dataloaders
    X_train_t = torch.tensor(X_train_norm, dtype=torch.float32)
    y_train_t = torch.tensor(y_train, dtype=torch.float32).unsqueeze(1)
    X_test_t = torch.tensor(X_test_norm, dtype=torch.float32)
    
    # 4. Define MLP architecture
    class BatteryMLP(nn.Module):
        def __init__(self):
            super(BatteryMLP, self).__init__()
            self.net = nn.Sequential(
                nn.Linear(4, 64),
                nn.ReLU(),
                nn.Linear(64, 32),
                nn.ReLU(),
                nn.Linear(32, 16),
                nn.ReLU(),
                nn.Linear(16, 1)
            )
        def forward(self, x):
            return self.net(x)
            
    model = BatteryMLP()
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=0.005)
    
    # 5. Training loop
    epochs = 2000
    print("Training SOH Regressor Neural Network...")
    for epoch in range(epochs):
        model.train()
        optimizer.zero_grad()
        predictions = model(X_train_t)
        loss = criterion(predictions, y_train_t)
        if not torch.isfinite(loss):
            raise ValueError(f"Non-finite training loss at epoch {epoch + 1}")
        loss.backward()
        optimizer.step()
        
        if (epoch + 1) % 200 == 0:
            print(f"Epoch {epoch+1}/{epochs} | Training MSE Loss: {loss.item():.6f}")
            
    # Evaluation on test battery (unseen CX2_36)
    model.eval()
    with torch.no_grad():
        y_pred_t = model(X_test_t)
        y_pred = y_pred_t.reshape(-1).cpu().numpy()

    mse, mae, r2, reason = regression_metrics(y_test, y_pred)
    score = f"{r2:.4f}" if r2 is not None else f"undefined ({reason})"
    print("\n" + "="*40)
    print("Test Evaluation on Battery CX2_36:")
    print(f"  Mean Squared Error (MSE): {mse:.6f}")
    print(f"  Mean Absolute Error (MAE): {mae:.6f}")
    print(f"  R-squared (R2) Score: {score}")
    print("="*40)
    
    save_checked_model("battery_model.pth", model, X_min, X_max, X_test[:1])
    print("Model saved to battery_model.pth")

    # 7. Plot actual vs predicted SOH decay curve
    plt.figure(figsize=(8, 5))
    cycles = np.arange(1, len(y_test) + 1)
    plt.plot(cycles, y_test, 'k-', label='Actual SOH', linewidth=2)
    plt.plot(cycles, y_pred, 'r--', label='Predicted SOH (MLP)', linewidth=2)
    plt.xlabel('Battery Cycle')
    plt.ylabel('SOH (State of Health)')
    plt.title('SOH Estimation Results on Test Battery (CX2_36)', fontsize=12, fontweight='bold')
    plt.grid(True, linestyle=':', alpha=0.6)
    plt.legend(fontsize=10)
    plt.tight_layout()
    plt.savefig("soh_prediction_fit.png", dpi=150)
    plt.close()
    print("Plot saved to soh_prediction_fit.png")

if __name__ == "__main__":
    main()
