# scratch_train_classifier.py
import torch
import torch.nn as nn
import torch.optim as optim
from torchvision import datasets, transforms
from torch.utils.data import DataLoader, random_split
import os
import tempfile
import shutil
import hashlib
import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

# Configure matplotlib for headless environment
import matplotlib
matplotlib.use('Agg')

SPLIT_SEED = 42
CLASSES = ("8PSK", "BPSK", "PAM4", "QAM16", "QAM64", "QPSK")


def split_dataset(dataset):
    train_size = int(0.8 * len(dataset))
    return random_split(dataset, [train_size, len(dataset) - train_size],
                        generator=torch.Generator().manual_seed(SPLIT_SEED))


def save_split(path, train_set, test_set):
    dataset = train_set.dataset

    def filenames(subset):
        return [Path(dataset.samples[i][0]).relative_to(dataset.root).as_posix()
                for i in subset.indices]

    manifest = {"seed": SPLIT_SEED, "classes": dataset.class_to_idx,
                "train": filenames(train_set), "test": filenames(test_set)}
    Path(path).write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")


def save_checked_model(model, path, *, staged_report=None):
    if not all(torch.isfinite(t).all() for t in model.state_dict().values()):
        raise ValueError("Non-finite classifier weights")
    with tempfile.TemporaryDirectory(dir=os.path.dirname(path)) as tmp:
        staged = Path(tmp) / "modulation_model.pth"
        torch.save(model.state_dict(), staged)
        restored = torch.load(staged, weights_only=True, map_location="cpu")
        model.load_state_dict(restored, strict=True)
        if not all(torch.isfinite(t).all() for t in model.state_dict().values()):
            raise ValueError("Non-finite checkpoint")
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
    dataset_dir = os.path.join(current_dir, "dataset")
    
    # 1. Image preprocessing pipeline
    transform = transforms.Compose([
        transforms.Grayscale(num_output_channels=1),
        transforms.Resize((64, 64)),
        transforms.ToTensor(),
        transforms.Normalize((0.5,), (0.5,))
    ])
    
    if not os.path.isdir(dataset_dir):
        raise FileNotFoundError(f"Dataset directory not found: {dataset_dir}")
        
    dataset = datasets.ImageFolder(root=dataset_dir, transform=transform)
    classes = dataset.classes
    if tuple(classes) != CLASSES or dataset.class_to_idx != dict(zip(CLASSES, range(len(CLASSES)))):
        raise ValueError(f"Expected class folders {CLASSES}, found {classes}")
    print(f"Found classes: {classes}")
    print(f"Total dataset size: {len(dataset)}")
    
    # 2. Split dataset into train (80%) and test (20%)
    train_dataset, test_dataset = split_dataset(dataset)
    
    train_loader = DataLoader(train_dataset, batch_size=64, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=64, shuffle=False)
    
    # 3. Simple CNN Architecture suitable for Constellation Classification
    class ConstellationCNN(nn.Module):
        def __init__(self, num_classes=6):
            super(ConstellationCNN, self).__init__()
            self.features = nn.Sequential(
                nn.Conv2d(1, 16, kernel_size=3, padding=1),
                nn.ReLU(),
                nn.MaxPool2d(2, 2), # 32x32
                
                nn.Conv2d(16, 32, kernel_size=3, padding=1),
                nn.ReLU(),
                nn.MaxPool2d(2, 2), # 16x16
                
                nn.Conv2d(32, 64, kernel_size=3, padding=1),
                nn.ReLU(),
                nn.MaxPool2d(2, 2)  # 8x8
            )
            self.classifier = nn.Sequential(
                nn.Linear(64 * 8 * 8, 128),
                nn.ReLU(),
                nn.Dropout(0.3),
                nn.Linear(128, num_classes)
            )
            
        def forward(self, x):
            x = self.features(x)
            x = x.view(x.size(0), -1)
            x = self.classifier(x)
            return x

    model = ConstellationCNN(num_classes=len(classes)).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    
    # 4. Training loop
    epochs = 8
    train_losses = []
    test_accs = []
    
    print("Training constellation classifier...")
    for epoch in range(epochs):
        model.train()
        running_loss = 0.0
        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            
            optimizer.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            if not torch.isfinite(loss):
                raise ValueError(f"Non-finite training loss at epoch {epoch + 1}")
            loss.backward()
            optimizer.step()
            
            running_loss += loss.item() * images.size(0)
            
        epoch_loss = running_loss / len(train_loader.dataset)
        train_losses.append(epoch_loss)
        
        # Validation accuracy
        model.eval()
        correct = 0
        total = 0
        with torch.no_grad():
            for images, labels in test_loader:
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                if not torch.isfinite(outputs).all():
                    raise ValueError("Non-finite evaluation logits")
                _, predicted = torch.max(outputs, 1)
                total += labels.size(0)
                correct += (predicted == labels).sum().item()
                
        test_acc = 100 * correct / total
        test_accs.append(test_acc)
        print(f"Epoch {epoch+1}/{epochs} - Loss: {epoch_loss:.4f} - Test Acc: {test_acc:.2f}%")
        
    print("Training completed!")
    
    # Save model weights
    model_path = os.path.join(current_dir, "modulation_model.pth")
    with tempfile.TemporaryDirectory(dir=current_dir) as tmp:
        staged = Path(tmp) / "modulation_split.json"
        save_split(staged, train_dataset, test_dataset)
        save_checked_model(model, model_path, staged_report=staged)
    with open(model_path, "rb") as checkpoint:
        print(f"Saved {model_path}  SHA-256 {hashlib.sha256(checkpoint.read()).hexdigest()}")
    
    # 5. Plot training curves
    plt.figure(figsize=(10, 4))
    plt.subplot(1, 2, 1)
    plt.plot(range(1, epochs+1), train_losses, 'r-o', label='Training Loss')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.title('Training Loss Curve')
    plt.grid(True)
    plt.legend()
    
    plt.subplot(1, 2, 2)
    plt.plot(range(1, epochs+1), test_accs, 'b-s', label='Test Accuracy')
    plt.xlabel('Epoch')
    plt.ylabel('Accuracy (%)')
    plt.title('Test Accuracy Curve')
    plt.grid(True)
    plt.legend()
    
    plt.tight_layout()
    curves_path = os.path.join(current_dir, "training_curves.png")
    plt.savefig(curves_path, dpi=150)
    plt.close()
    print(f"Training curves saved as {curves_path}")

if __name__ == "__main__":
    main()
