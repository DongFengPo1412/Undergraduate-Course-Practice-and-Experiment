import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import os
import tempfile
import shutil
from pathlib import Path
import matplotlib.pyplot as plt
import json

# Configure matplotlib for headless environment
import matplotlib
matplotlib.use('Agg')

# Set font family to Times New Roman for clean look
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif', 'Liberation Serif']
plt.rcParams['font.size'] = 10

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

def verification_rows(y_test, y_pred):
    rows = []
    for cycle in (100, 500, 1000):
        if cycle <= len(y_test):
            index = cycle - 1
            rows.append({
                "cycle": cycle,
                "actual_soh": float(y_test[index]),
                "predicted_soh": float(y_pred[index]),
                "error": abs(float(y_test[index]) - float(y_pred[index])),
            })
    return rows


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


def save_checked_model(path, model, x_min, x_max, sample, *, staged_report=None):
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
        if staged_report is None:
            os.replace(staged, path)
            return

        # Both files are ready. Roll back the small JSON if the model cannot be installed.
        report = Path(path).with_name(Path(staged_report).name)
        previous = Path(tmp) / "previous.json"
        if report.exists():
            shutil.copyfile(report, previous)
        os.replace(staged_report, report)
        try:
            os.replace(staged, path)
        except BaseException:
            if previous.exists():
                os.replace(previous, report)
            else:
                os.replace(report, staged_report)
            raise


def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    npz_path = os.path.join(current_dir, "battery_data.npz")
    
    if not os.path.isfile(npz_path):
        raise FileNotFoundError(f"Run preprocess_data.py first. Missing file: {npz_path}")

    from preprocess_data import load_prepared_data
    X_train, y_train, X_test, y_test = load_prepared_data(npz_path)
    for features, targets in ((X_train, y_train), (X_test, y_test)):
        if (features.dtype != np.float32 or targets.dtype != np.float32
                or targets.ndim != 1 or not targets.size or features.shape != (targets.size, 4)
                or not np.isfinite(features).all() or not np.isfinite(targets).all()):
            raise ValueError("Invalid SOH cache. Run preprocess_data.py again.")
    
    print(f"Train set size: {X_train.shape[0]} samples")
    print(f"Test set size: {X_test.shape[0]} samples")
    
    # 1. Normalize features (MinMax scaling based on training set)
    X_min = X_train.min(axis=0)
    X_max = X_train.max(axis=0)
    X_range = X_max - X_min
    if not np.isfinite(X_range).all():
        raise ValueError("Non-finite feature range")
    X_range[X_range == 0] = 1.0 # Prevent division by zero
    
    X_train_norm = (X_train - X_min) / X_range
    X_test_norm = (X_test - X_min) / X_range
    if not np.isfinite(X_train_norm).all() or not np.isfinite(X_test_norm).all():
        raise ValueError("Non-finite normalized features")
    
    # Convert to tensors
    X_train_t = torch.tensor(X_train_norm, dtype=torch.float32).to(device)
    y_train_t = torch.tensor(y_train, dtype=torch.float32).unsqueeze(1).to(device)
    X_test_t = torch.tensor(X_test_norm, dtype=torch.float32).to(device)
    
    model = BatteryMLP().to(device)
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=0.005)
    
    # 2. Training loop
    epochs = 2000
    print("Training SOH Regressor MLP...")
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
            print(f"Epoch {epoch+1}/{epochs} | Train MSE Loss: {loss.item():.6f}")
            
    # Evaluation on test battery (unseen CX2_36)
    model.eval()
    with torch.no_grad():
        y_pred_t = model(X_test_t)
        y_pred = y_pred_t.reshape(-1).cpu().numpy()

    mse, mae, r2, reason = regression_metrics(y_test, y_pred)
    score = f"{r2:.4f}" if r2 is not None else f"undefined ({reason})"
    print("\n" + "="*40)
    print("Test Evaluation on Battery CX2_36:")
    print(f"  MSE: {mse:.6f}")
    print(f"  MAE: {mae:.6f}")
    print(f"  R2 Score: {score}")
    print("="*40)
    
    # Store metrics in JSON
    metrics = {
        "mse": mse,
        "mae": mae,
        "r2_score": r2,
        "test_sample_count": len(y_test)
    }
    
    # The plot and JSON both number the first test sample as cycle 1.
    metrics["verifications"] = verification_rows(y_test, y_pred)

    if reason:
        metrics["r2_reason"] = reason
    metrics_path = os.path.join(current_dir, "regression_metrics.json")
    model_path = os.path.join(current_dir, "battery_model.pth")
    with tempfile.TemporaryDirectory(dir=current_dir) as tmp:
        staged = os.path.join(tmp, "regression_metrics.json")
        with open(staged, "w", encoding="utf-8") as f:
            json.dump(metrics, f, indent=4, ensure_ascii=False, allow_nan=False)
        save_checked_model(model_path, model, X_min, X_max, X_test[:1], staged_report=staged)
    print(f"Model saved to {model_path}")
    print(f"Metrics saved to {metrics_path}")
    
    # 4. Plot actual vs predicted SOH curve
    plt.figure(figsize=(7, 4.5))
    cycles = np.arange(1, len(y_test) + 1)
    plt.plot(cycles, y_test, 'k-', label='Actual SOH', linewidth=2)
    plt.plot(cycles, y_pred, 'r--', label='Predicted SOH (MLP)', linewidth=2)
    plt.xlabel('Battery Cycle')
    plt.ylabel('SOH (State of Health)')
    plt.title('SOH Estimation Results on Test Battery (CX2_36)', fontsize=11, fontweight='bold')
    plt.grid(True, linestyle=':', alpha=0.6)
    plt.legend(fontsize=9)
    plt.tight_layout()
    
    plot_path = os.path.join(current_dir, "soh_prediction_fit.png")
    plt.savefig(plot_path, dpi=150)
    plt.close()
    print(f"SOH Prediction fit plot saved to {plot_path}")

if __name__ == "__main__":
    main()
