# Powder Level Monitor

[![English](https://img.shields.io/badge/lang-en-red)](https://ohara-lab-su.github.io/powder_level_monitor/en/) [![日本語](https://img.shields.io/badge/lang-ja-yellow)](https://ohara-lab-su.github.io/powder_level_monitor/ja/)

[![GitHub](https://img.shields.io/badge/GitHub-repository-black)](https://github.com/ohara-lab-su/powder_level_monitor) [![GitHub Pages](https://img.shields.io/badge/GitHub-Pages-blue)](https://ohara-lab-su.github.io/powder_level_monitor/en/) [![Ohara Lab](https://img.shields.io/badge/Ohara-Lab-green)](https://ohara-lab-su.github.io/en/)

Measure how far the powder surface in a container moves from a reference
level using a webcam.

## Measure with the local GUI

You can run the GUI on the camera computer without a
gRPC server. Install the package and its dependencies with Python 3.10 or
later, then run this command from the source directory.

```bash
python examples/monitor_gui_local.py
```

1. Select **ROI設定開始** and click the top left, top right, bottom right
   and bottom left corners in order.
2. Select **ROI登録** to register the region and clear the previous baseline.
3. When the blue line matches the surface, select **Baseline設定**.
4. Select **測定開始** to track displacement from the red baseline.

Select **測定停止** to stop measuring. Closing the window releases the camera.
Green outlines the registered region and yellow shows edits. A drop gives a
positive displacement. Percentages use the rectified height of 720 pixels.
Set `measure_height_mm` to the physical height for millimetre readings.
If detection fails, check the image and detection status before using a value.

For remote operation, use `examples/run_server.py` and `examples/monitor_gui.py`.

## Install from source

Run this from the extracted source directory.

```bash
python -m pip install .
```

```{toctree}
:maxdepth: 2
:caption: Contents

tutorials
api/modules
```

## Architecture and responsibilities

`ImageStream` owns camera connection, frame acquisition and image publishing. It is not a control server. `PowderControlDeviceClass` is the single measurement controller; it owns ROI, baseline, measurement lifecycle and measurement values. `PowderDetector` is the replaceable image-recognition implementation and has no camera, gRPC or baseline responsibility. `PowderLevelGrpcService` and `PowderLevelGrpcClient` expose the same control interface for remote operation without changing `grpc_frame`.

## Changes from 0.0.x to 0.1.x

In 0.0.x, `PowderControlDeviceClass` contained the image-recognition pipeline as well as measurement control. In 0.1.x, the recognition pipeline was moved into `PowderDetector`, and `image_stream_ctrl.py` was renamed to `image_stream.py` to reserve `ctrl` for the sole controller. The recognition method itself has not been improved or validated by this refactoring.

## Current detector algorithm

The input is a BGR frame, four ROI vertices in top-left, top-right, bottom-right, bottom-left order, and `ControlValues`. The ROI is rectified by perspective transformation to 360 × 720 pixels, then cropped by configurable margins. The crop is converted to grayscale, processed by CLAHE and Gaussian blur, thresholded using Otsu or a manual threshold (with optional inversion), and cleaned by morphological opening and closing. The mask is rejected if its white-pixel area or row occupancy is insufficient. For each image column, the first run whose window contains at least 70% white pixels is selected as a candidate surface point. Candidate Y coordinates are filtered by median absolute deviation (MAD), then fitted with a straight line using OpenCV's L2 `fitLine`. The detector returns a `SurfaceDetection`, a center Y in rectified coordinates and two display endpoints in original-camera coordinates; failures return four `None` values.

The algorithm assumes a contiguous thresholdable powder region with a nearly straight upper boundary. Reflections, changing illumination, curved surfaces and background may violate these assumptions. It is intended to be replaced as needed while retaining the external detector result contract and coordinate conventions.

## Local and remote operation

Local tests use the real webcam and call `PowderControlDeviceClass` directly, without communication. Production operation starts one gRPC service, and clients initiate measurement remotely. Neither mode duplicates the detection or measurement logic. See the tutorials for commands and the API reference for the Python interface.

## Check detection results

Otsu thresholding can report a surface even in a black frame. The frame and
its ID are read separately. Check `current_detected` and inspect the image
before relying on a reading. A previous value can survive a failed detection.

## Version history

Since v0.1.1, the GUI can run directly on the camera PC without a gRPC server.
