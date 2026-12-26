[![English](https://img.shields.io/badge/docs-en-blue)](https://ohara-lab-su.github.io/powder_level_monitor/en/index.html) [![日本語](https://img.shields.io/badge/docs-ja-blue)](https://ohara-lab-su.github.io/powder_level_monitor/ja/index.html) [![GitHub](https://img.shields.io/badge/GitHub-repository-black)](https://github.com/ohara-lab-su/powder_level_monitor) [![Pages](https://img.shields.io/badge/GitHub-Pages-blue)](https://ohara-lab-su.github.io/powder_level_monitor/) [![Ohara Lab](https://img.shields.io/badge/Ohara-Lab-green)](https://ohara-lab-su.github.io/)

# Tutorials

## 1. Camera and measurement service

The server captures each frame and detects the powder surface. The CLI and GUI
use `grpc_frame` to control measurement. The client displays the images it
receives. Recognition runs on the original frames in the server process.

```text
Camera
  ↓
PowderLevelGrpcService
  ├── ImageStream
  └── PowderControlDeviceClass
  ↓
grpc_frame
  ↓
PowderLevelGrpcClient
  ├── CLI
  └── GUI
```

## 2. Connection settings

The example clients connect to a server on the same computer.

```python
SERVER_IP = "127.0.0.1"
SERVER_PORT = 50051
MAX_MESSAGE_MB = 64
```

For a remote server, set `SERVER_IP` to its address. The server listens on all
interfaces with these settings.

```python
GRPC_HOST = "0.0.0.0"
GRPC_PORT = 50051
```

## 3. Start the server

```bash
python examples/run_server.py
```

The script creates `PowderLevelGrpcService` and an `EventBus`, then calls
`create_grpc_server()`. It listens on `0.0.0.0:50051`, connects to the camera
and starts the capture and detection loops. If the camera connection fails,
startup stops with a `RuntimeError` containing the result of `get_status()`.

## 4. Check the server state

```bash
python examples/status_client.py
```

Use the same connection settings in your own client.

```python
from powder_level_monitor.server_grpc import PowderLevelGrpcClient
from x_logger import XLogger


logger = XLogger(
    log_level="debug",
    logger_name="status_client",
)

client = PowderLevelGrpcClient(
    server_ip="127.0.0.1",
    grpc_port=50051,
    timeout_sec=5.0,
    logger=logger,
    max_message_mb=64,
)

status = client.get_status()
print(status)
```

Read `state` in the returned status.

| State | Meaning |
|---|---|
| `DISCONNECTED` | No camera connection |
| `READY_NO_ROI` | Camera connected, region of interest (ROI) missing |
| `READY_NO_BASELINE` | ROI set, baseline missing |
| `READY` | Measurement can start |
| `MEASURING` | Measurement in progress |

## 5. Set the region of interest

### 5.1 Prepare the file

Save `roi.json` beside `examples/set_roi_client.py`. Replace the example
coordinates with points from your camera image.

```json
{
  "points": [
    [100, 80],
    [540, 80],
    [540, 430],
    [100, 430]
  ]
}
```

Enter the four vertices in this order.

```text
Top left → top right → bottom right → bottom left
```

All four points must be distinct and inside the image. The edges must not cross.

### 5.2 Send the ROI

```bash
python examples/set_roi_client.py
```

The script passes the four points to the server.

```python
client.set_roi_points(roi_data["points"])
```

Changing the ROI invalidates the baseline. Set a new one after each change.

### 5.3 Check the stored points

```bash
python examples/get_roi_client.py
```

To read the same points in Python, call the client directly.

```python
client.get_roi_points()
```

## 6. Set the baseline

Use the currently detected powder surface as the reference level.

```bash
python examples/set_baseline_client.py
```

```python
result = client.set_baseline()
```

If the detector cannot find the surface, `set_baseline()` returns `False`.
Read the error from the measurement.

```python
measurement = client.get_measurement()
print(measurement.get("last_error"))
```

Check the stored baseline before starting.

```bash
python examples/get_baseline_client.py
```

## 7. Start measurement

The camera must be connected, all four ROI points registered and the baseline set.

```bash
python examples/start_measurement_client.py
```

```python
result = client.start_measurement()
```

If the request fails, read the error from the server status.

```python
status = client.get_status()
print(status.get("last_error"))
```

## 8. Read the latest measurement

```bash
python examples/measurement_client.py
```

```python
measurement = client.get_measurement()
```

In this example, the surface has dropped 30.2 pixels from its baseline.

```json
{
  "measuring": true,
  "current_detected": true,
  "baseline_set": true,
  "baseline_detected": true,
  "level_y": 310.4,
  "baseline_level_y": 280.2,
  "decrease_px": 30.2,
  "decrease_mm": 4.19,
  "decrease_ratio": 0.0419,
  "last_error": null
}
```

`level_y` and `baseline_level_y` are vertical positions in the rectified
360 × 720 image. For an overlay on the original camera image, use `line_left`
and `line_right` for the current surface and `baseline_line_left` and
`baseline_line_right` for the reference. These endpoints have already been
mapped back to camera coordinates.

## 9. Use the GUI

With the server running, launch the monitor.

```bash
python examples/monitor_gui.py
```

The GUI subscribes to `camera.frame` on the EventBus, calls `start_stream()`,
displays incoming JPEG frames and polls `get_status()` and `get_measurement()`.

### Edit the ROI

1. Select **ROI設定開始** to start editing.
2. Click the top left, top right, bottom right and bottom left corners in order.
3. Select **ROI送信** to send the points.
4. Set the baseline again.

| Overlay | Colour |
|---|---|
| ROI stored on the server | Green |
| ROI being edited | Yellow |
| Baseline | Red |
| Current surface | Blue |

### Exit the GUI

The GUI calls `stop_stream()`, stops its EventBus subscription thread and
closes its gRPC client. This stops image transmission. Use the measurement
control to stop measuring.

## 10. Stop measurement

```python
client.stop_measurement()
```

The example client sends the same request.

```bash
python examples/stop_measurement_client.py
```

The server retains both the ROI and the baseline and stays available.

## 11. Clear the baseline or ROI

To clear only the baseline, call the baseline method.

```python
client.clear_baseline()
```

Clearing the ROI also stops measurement and invalidates the baseline.

```python
client.clear_roi_points()
```

## 12. Detector settings and calibration

Read the current settings with `get_detector_params()` and apply changes with
`set_detector_params()`.

```python
params = client.get_detector_params()
print(params)

client.set_detector_params(
    {
        "mode": 0,
        "blur": 5,
        "open_kernel": 3,
        "close_kernel": 5,
        "row_ratio_threshold": 0.2,
        "stable_rows": 4,
        "min_area": 500,
        "margin_x_ratio": 0.05,
        "margin_y_ratio": 0.05,
        "measure_height_mm": 100.0,
    }
)
```

| Parameter | Meaning |
|---|---|
| `mode` | Thresholding method, 0–3 |
| `manual_threshold` | Manual threshold, 0–255 |
| `blur` | Gaussian blur kernel size |
| `open_kernel` | Morphological opening kernel size |
| `close_kernel` | Morphological closing kernel size |
| `row_ratio_threshold` | Minimum fraction of a row covered by powder |
| `stable_rows` | Number of consecutive rows required |
| `min_area` | Minimum mask area |
| `margin_x_ratio` | Fraction excluded at the left and right edges |
| `margin_y_ratio` | Fraction excluded at the top and bottom edges |
| `measure_height_mm` | Physical height in mm of the full rectified image |

The detector rounds even values of `blur`, `open_kernel` and `close_kernel`
up to the next odd integer. Perspective correction alone cannot determine
the physical scale. Set `measure_height_mm` and verify detections and line
endpoints against the camera image.

## 13. Capture a frame locally

Use `ImageStream` directly to read the first available frame without gRPC.

```python
import time

from powder_level_monitor.image_stream import ImageStream


image_stream = ImageStream(
    camera_id=0,
)

if not image_stream.connect():
    raise RuntimeError(str(image_stream.get_status()))

try:
    while True:
        frame = image_stream.get_latest_frame()

        if frame is not None:
            print(frame.shape)
            break

        time.sleep(0.01)
finally:
    image_stream.disconnect()
```

## 14. Measure locally

Pass `ImageStream` to `PowderControlDeviceClass` in the same process.
No `PowderLevelGrpcService`, `PowderLevelGrpcClient` or EventBus is required.

```python
from powder_level_monitor.image_stream import ImageStream
from powder_level_monitor.powder_monitor_ctrl import PowderControlDeviceClass


image_stream = ImageStream(
    camera_id=0,
)

monitor = PowderControlDeviceClass(
    image_source=image_stream,
    measurement_interval_sec=0.1,
)

if not monitor.connect():
    raise RuntimeError(str(monitor.get_status()))

try:
    monitor.set_roi_points(
        [
            [100, 80],
            [540, 80],
            [540, 430],
            [100, 430],
        ]
    )

    if not monitor.set_baseline():
        raise RuntimeError(
            str(monitor.get_measurement().get("last_error"))
        )

    if not monitor.start_measurement():
        raise RuntimeError(
            str(monitor.get_status().get("last_error"))
        )

    measurement = monitor.get_measurement()
    print(measurement)
finally:
    monitor.disconnect()
```

For single-frame processing, use `process_once()`. The `powder_monitor_ctrl.py`
module also contains an interactive OpenCV example.

## 15. Recommended sequence

1. Start the server.
2. Check its status.
3. Set the ROI.
4. Verify the registered points.
5. Set the baseline.
6. Check the reference level.
7. Start measurement.
8. Read the results.
9. Stop measurement.

The GUI provides the controls for setting the ROI and baseline and starting
measurement in one window.

## 16. Recognition in 0.1.x

In 0.0.x, `PowderControlDeviceClass` handled recognition. In 0.1.x,
`PowderDetector` handles it separately from the camera connection, baseline
management and gRPC service. Both a local webcam session and a remote session
through `PowderLevelGrpcClient` and `PowderLevelGrpcService` use the same
detector. The remote client can coordinate measurement with other devices.

When changing thresholding or line fitting, preserve the inputs to
`PowderDetector.detect()`, the coordinate system, the meaning of each result
and the way failed detections are reported.

---
## Author

- Kengo NAKADA
