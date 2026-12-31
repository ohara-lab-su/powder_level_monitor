# Changelog

[![English](https://img.shields.io/badge/lang-en-red)](CHANGELOG.md) [![日本語](https://img.shields.io/badge/lang-ja-yellow)](CHANGELOG.ja.md)

[![GitHub](https://img.shields.io/badge/GitHub-repository-black)](https://github.com/ohara-lab-su/powder_level_monitor) [![GitHub Pages](https://img.shields.io/badge/GitHub-Pages-blue)](https://ohara-lab-su.github.io/powder_level_monitor/en/) [![Ohara Lab](https://img.shields.io/badge/Ohara-Lab-green)](https://ohara-lab-su.github.io/en/)

## v0.1.6 (2026-12-31)

- Because numerous critical bugs were found in the changes made over the preceding
  24 hours, this release reverts
  the v0.1.5 changes to copying detection region points and
  converting line parameters. The detector and both GUI examples now use
  the v0.1.4 implementation.
  The only differences between `main` just before the [v0.1.5](https://github.com/ohara-lab-su/powder_level_monitor/pull/26)
  update and the [v0.1.6 rollback](https://github.com/ohara-lab-su/powder_level_monitor/pull/27) are the version
  in `pyproject.toml` and the changelogs. The v0.1.5 tag remains in place.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.1.5 (2026-12-31)

- Copy the selected region points and convert the detected line values in their
  original order using explicit loops.
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.1.4 (2026-12-24)

- bugfix
  <!-- modified by K.NAKADA (kengo.nakada@gmail.com,kengo.nakada@mat.shimane-u.ac.jp) -->

## v0.1.3 (2026-12-22)

- Use the Python selected by `python` when running Python files directly.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.1.2 (2026-12-22)

- Exposed the installed distribution version through the package
  `__version__` and `version.py`'s `version()`. Manage the version in
  pyproject.toml.
  DeviceProxy Factory is installed as a declared dependency.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

- Registered synchronous and asynchronous gRPC clients for
  `PowderControlDeviceClass`. Select the device by name via the shared DeviceProxy
  and update its type hints with `install-pyi.py`.
  <!-- modified by Kengo NAKADA (kengo.nakada@gmail.com) -->

## v0.1.1

- Run `python examples/monitor_gui_local.py` on the webcam computer to register
  a region, set a baseline and track changes without starting a gRPC server.
  The existing remote GUI and measurement API require no migration.
- Removed unnecessary postponed annotation evaluation from the stub generator.
  Python 3.10 or later is still required. The uv lock retains the dependency versions.

## v0.1.0

- Separated recognition into `PowderDetector.detect()`. The controller still
  manages the baseline, measurement state and conversion to physical units.
  The detector preserves the rectified coordinates and original image endpoints.
- Documented perspective correction, CLAHE, blur, thresholding, morphology,
  column sampling, MAD filtering and line fitting. Otsu can still give false
  positives on black images. This refactoring made no accuracy guarantees.
- Renamed the camera component to `ImageStream`. One gRPC service shares the
  same controller and camera. Detector settings use `_make_control_values()`
  for validation. The framework and public measurement methods are unchanged.
- Standardized imports under `powder_level_monitor`, added package metadata,
  server and client examples and bilingual Sphinx documentation on Pages.
  Supply your own `examples/roi.json` for the ROI client.
- Controller and service delegation checks did not establish live camera,
  GUI, network or integrated hardware operation.

## v0.0.2

- Cumulative fixes.

## v0.0.1

- Updated manuals and comments.

## v0.0.0

- Initial local and gRPC support with OpenCV capture, perspective correction,
  ROI editing, baseline controls, measurement start and stop, displacement in
  pixels and millimetres, relative change, EventBus streaming and a PySide6 GUI.
