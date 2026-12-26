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

### From a camera frame to a reading

Pass the connected `ImageStream` to `PowderControlDeviceClass(image_source=...)`.
After `connect()`, register the four corners with `set_roi_points()`.
Each `process_once()` reads `get_latest_frame()` locally and passes the BGR
array, corners and `ControlValues` to `PowderDetector.detect(frame, roi_points, controls)`.
Check the fitted line before calling `set_baseline()`. In the OpenCV example
in `powder_monitor_ctrl.py`, `main()` binds B to the baseline, S to start or
stop, R to reset the region and Q to quit.

### Reading the measurement

Call `get_measurement()` and check the flags before interpreting a drop.

| Fields | Meaning |
| --- | --- |
| `measuring`, `current_detected` | Measurement active and surface detected in the latest processed image |
| `baseline_set`, `baseline_detected` | Reference height stored and both reference endpoints available |
| `level_y`, `baseline_level_y` | Current and reference heights in rectified pixels |
| `line_left`, `line_right` | Surface endpoints on the camera image |
| `baseline_line_left`, `baseline_line_right` | Reference endpoints on the camera image |
| `decrease_px` | Current y minus reference y |
| `decrease_ratio`, `decrease_mm` | Drop divided by 720 pixels and the corresponding physical displacement |
| `last_error` | Latest detection or control error |

Multiply the ratio by 100 for a percentage. A drop of 72 pixels corresponds
to 10% of the calibrated height. Perspective correction alone cannot supply
that height in millimetres.

## Changes from 0.0.x to 0.1.x

In 0.0.x, `PowderControlDeviceClass` contained the image-recognition pipeline as well as measurement control. In 0.1.x, the recognition pipeline was moved into `PowderDetector`, and `image_stream_ctrl.py` was renamed to `image_stream.py` to reserve `ctrl` for the sole controller. The recognition method itself has not been improved or validated by this refactoring.

## Current detector algorithm

The input is a BGR frame, four ROI vertices in top-left, top-right, bottom-right, bottom-left order, and `ControlValues`. The ROI is rectified by perspective transformation to 360 × 720 pixels, then cropped by configurable margins. The crop is converted to grayscale, processed by CLAHE and Gaussian blur, thresholded using Otsu or a manual threshold (with optional inversion), and cleaned by morphological opening and closing. The mask is rejected if its white-pixel area or row occupancy is insufficient. For each image column, the first run whose window contains at least 70% white pixels is selected as a candidate surface point. Candidate Y coordinates are filtered by median absolute deviation (MAD), then fitted with a straight line using OpenCV's L2 `fitLine`. The detector returns a `SurfaceDetection`, a center Y in rectified coordinates and two display endpoints in original-camera coordinates; failures return four `None` values.

The algorithm assumes a contiguous thresholdable powder region with a nearly straight upper boundary. Reflections, changing illumination, curved surfaces and background may violate these assumptions. It is intended to be replaced as needed while retaining the external detector result contract and coordinate conventions.

### Tuning the mask and line fit

`margin_x_ratio` and `margin_y_ratio` exclude the edges of the bottle.
Check that the surface stays inside the crop throughout the measurement.
`blur` controls smoothing. Modes 0 and 1 use Otsu's threshold, modes 2 and 3
use `manual_threshold`, and modes 1 and 3 invert the mask. White pixels
represent powder. Set `open_kernel` or `close_kernel` to 1 to skip that step.

`min_area` sets the minimum white pixel count. At least one row must reach
`row_ratio_threshold`. The column search checks up to `stable_rows` rows
from each white candidate. The 70% criterion applies to this window.
A replacement detector must return the center height in rectified coordinates
and both endpoints in camera coordinates for calibration and overlays to agree.

## Local and remote operation

Local tests use the real webcam and call `PowderControlDeviceClass` directly, without communication. Production operation starts one gRPC service, and clients initiate measurement remotely. Neither mode duplicates the detection or measurement logic. See the tutorials for commands and the API reference for the Python interface.

Run `python examples/run_server.py` on the camera computer. The example
uses camera 0, listens on `0.0.0.0:50051` and sets a 64 MB message limit.
Acquisition and processing start on the server. JPEG delivery through
`Events.Subscribe` starts after `start_stream()`. The service attaches the
EventBus with `_set_event_bus()`. Control requests use `Control.Call`.

Run `python examples/monitor_gui.py` on the client. Draw the four corners
in the same order as in the local GUI, send the region or clear unsent edits,
then set or clear the baseline and start or stop measurement.

The individual examples in `examples/` read status and measurements
(`status_client.py`, `measurement_client.py`), set and read the region
(`set_roi_client.py`, `get_roi_client.py`) and baseline
(`set_baseline_client.py`, `get_baseline_client.py`), and control acquisition
(`start_measurement_client.py`, `stop_measurement_client.py`).
The main dependencies are OpenCV, NumPy, grpcio, grpc_frame and x_logger.
The graphical client also requires PySide6.

## How the detector locates the surface

### Camera and measurement coordinates

Pass the BGR image and the ROI corners in top-left, top-right,
bottom-right, bottom-left order to `PowderDetector.detect()`.
`getPerspectiveTransform()` and `warpPerspective()` rectify the ROI
to 360 × 720 pixels. Set `measure_height_mm` for the full 720-pixel height.
Increasing image Y corresponds to a falling surface and positive displacement.
The horizontal and vertical margins exclude the container edge but may
also hide part of the surface.

### Segmenting the powder

The detector converts the cropped image to grayscale, applies CLAHE and
a Gaussian blur, then thresholds the result. Modes 0 and 1 use Otsu's
threshold, modes 2 and 3 use `manual_threshold`. Modes 1 and 3 invert the
mask. White pixels mark candidate powder. Opening removes small white
regions and closing fills small holes. Each operation is skipped when
its kernel is at most one.

### Selecting and fitting points

Reject a mask with fewer than `min_area` white pixels or a maximum row
occupancy below `row_ratio_threshold`. Scan each column from the top.
For each white pixel inspect up to `stable_rows` rows, stopping at the
bottom edge. For a window of n rows accept the first candidate containing
at least `max(1, int(n * 0.7))` white pixels.

With at least five points, reject vertical deviations from the median
above 8 pixels when MAD is below one pixel, otherwise above
`max(8, 3 * MAD)`. MAD is the median absolute deviation.
At least `max(12, width * 0.08)` points must remain. The detector fits
a straight line with `cv2.fitLine()` using the L2 distance.

### Reading the result

`SurfaceDetection.center_y` uses the cropped region. `current_level_y`
uses the full rectified image, and the two line endpoints use camera
coordinates after inverse projection. Failure returns four `None` values.
`PowderControlDeviceClass` compares the level with the baseline and converts
the displacement to millimetres. Curvature, reflections and lighting can
move the fitted line away from the actual surface.

## Check detection results

Otsu thresholding can report a surface even in a black frame. The frame and
its ID are read separately. Check `current_detected` and inspect the image
before relying on a reading. A previous value can survive a failed detection.

## Version history

Since v0.1.1, the GUI can run directly on the camera PC without a gRPC server.
