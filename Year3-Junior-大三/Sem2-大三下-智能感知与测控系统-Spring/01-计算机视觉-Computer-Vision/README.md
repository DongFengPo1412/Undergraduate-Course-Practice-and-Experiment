# Academic Portfolio: Computer Vision (计算机视觉)

This directory contains the academic portfolio for the **Computer Vision (计算机视觉)** course at University of Electronic Science and Technology of China (UESTC). It includes source code, input assets, and three comprehensive experimental reports documenting the design and implementation of core computer vision algorithms.

## Student Information
- **Name**: 刘超然 (Chao-Ran Liu)
- **Department**: School of Automation Engineering (自动化工程学院)
- **Major**: Automation (自动化)

---

## Directory Structure

```text
01-计算机视觉-Computer-Vision/
├── Reports-课程实验报告/
├── Source-视觉算法源码/
├── Tasks-课堂实验任务/
└── README.md
```

---

## Task Details & Code Descriptions

### Task 1: Image Restoration & Face Blending
- **File**: `Source-视觉算法源码/face_blend.py` & `Source-视觉算法源码/image_inpainting.py`
- **Methodology**:
  - **Inpainting**: Utilizes Fast Marching Method (FMM) (Telea's algorithm) to reconstruct defective pixel values along the boundary of scratches.
  - **Face Blending**: Uses the first Haar face detection to locate the midline, falling back to the image center. Constructs a feathering mask with Gaussian blur and performs Alpha Blending:
    $$\text{Result} = \text{Original} \odot M_{\text{smooth}} + \text{Cyborg} \odot (1 - M_{\text{smooth}})$$
- **Execution**:
  ```bash
  python Source-视觉算法源码/face_blend.py
  python Source-视觉算法源码/image_inpainting.py
  ```

### Task 2: Lens Distortion and Correction
- **File**: `Source-视觉算法源码/camera_undistort.py`
- **Methodology**:
  - Simulates optical radial distortion (barrel distortion) on a black-and-white checkerboard pattern ($k_1 = -0.25$, $k_2 = 0.05$).
  - Builds a camera matrix from the image dimensions, then uses `undistortPoints` and bilinear `remap` to distort the grid. The same parameters are passed to `undistort` for correction.
  - The photo example uses preset lens parameters. The separate MATLAB session in `Source-视觉算法源码/Assets/calibrationSession.mat` is not loaded by this script.
- **Execution**:
  ```bash
  python Source-视觉算法源码/camera_undistort.py
  ```

### Task 3: Panoramic Image Stitching & Bounding Box Crop
- **File**: `Source-视觉算法源码/image_stitching.py`
- **Methodology**:
  - Stitches `1.jpg`, `2.jpg` and `3.jpg` with OpenCV’s `Stitcher_PANORAMA` preset. The script leaves projection and blending to OpenCV.
  - Crops to the outer bounding rectangle of pixels with grayscale intensity above 10. Dark corners can remain inside that rectangle.
- **Execution**:
  ```bash
  python Source-视觉算法源码/image_stitching.py
  ```

---

## Environment & Dependency setup

Run the four commands from this course directory. The blend, inpainting and stitching commands exit with a nonzero status if a required input is missing or unreadable. A failed stitch also returns a nonzero status. Check the exit code before using existing output. The classroom copy `CV3.py` expects three images in the working directory. Use `Source-视觉算法源码/image_stitching.py` with the bundled images. Outputs are written beside the inputs in `Source-视觉算法源码/Assets/`. Use a working copy to preserve archived images. The Python examples use these packages.
- `opencv-python` (supports `cv2.Stitcher` and `cv2.inpaint`)
- `numpy` (supports Windows Unicode paths for file decodes)
- `matplotlib` (handles plotting)

To install dependencies:
```bash
python -m pip install opencv-python numpy matplotlib
```
