# Powder Level Monitor

[![English](https://img.shields.io/badge/lang-en-red)](README.md) [![日本語](https://img.shields.io/badge/lang-ja-yellow)](README.ja.md)

[![GitHub](https://img.shields.io/badge/GitHub-repository-black)](https://github.com/ohara-lab-su/powder_level_monitor) [![GitHub Pages](https://img.shields.io/badge/GitHub-Pages-blue)](https://ohara-lab-su.github.io/powder_level_monitor/en/) [![Ohara Lab](https://img.shields.io/badge/Ohara-Lab-green)](https://ohara-lab-su.github.io/en/)

Measure how far the powder surface in a container moves from a reference
level using a webcam.

## Measure with the local GUI

Starting with v0.1.1, you can run the GUI on the camera computer without a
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

[Setup, detection and limitations](https://ohara-lab-su.github.io/powder_level_monitor/en/) · [Tutorials](https://ohara-lab-su.github.io/powder_level_monitor/en/tutorials.html) · [Changelog](CHANGELOG.md)

## Author

K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp)

K.OHARA (ohara@mat.shimane-u.ac.jp)
