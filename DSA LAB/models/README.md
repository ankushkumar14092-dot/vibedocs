# Model weights (gitignored)

Place versioned YOLO / fire-smoke weights here (e.g. `yolo11n.pt`).

- Do **not** commit `.pt` / `.onnx` / `.engine` files.
- Log model path + checksum at load (M3+).
- Fetch instructions will be finalized in M8 Deployment / Developer guides.

MVP mounts this directory into the edge worker via Docker Compose volume `models`.
