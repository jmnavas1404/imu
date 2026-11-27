# IMU — JupyterLite browser dashboard

This repository publishes a static JupyterLite site on GitHub Pages. The workflow builds on pushes to `main` and sets the Pages base URL from the repository name.

## Current content

`content/imu_dashboard.html` is the browser version of the sensor interface. Open it at:

**https://jmnavas1404.github.io/imu/files/imu_dashboard.html**

It uses the browser's Web Bluetooth API, draws live gyroscope, accelerometer, and magnetometer charts, and downloads recorded samples as CSV. The connection implementation follows the published Capture2Go BLE service/characteristic UUIDs and serial protocol. The original `content/session_3.py` remains as the desktop version; Tkinter itself cannot run in a browser.

Bluetooth requires a secure HTTPS page and a browser that implements Web Bluetooth (use recent Chrome or Edge). Connect from the dashboard's button so the browser can show its device chooser. The browser may ask the user to grant sensor access again. JupyterLite does not need to install `capture2go` for this page.

## Publish on GitHub Pages

1. In the repository, open **Settings → Pages** and set the source to **GitHub Actions**.
2. Push the changes to `main`. The **Build and deploy JupyterLite** workflow builds the site and publishes it; its deployment summary shows the site URL.

## Build locally

Use Python 3.11, matching the deployment workflow:

```bash
python -m pip install -r requirements.txt
jupyter lite build --contents content --output-dir dist
python -m http.server -d dist 8000
```

Open `http://localhost:8000/files/imu_dashboard.html` to preview the dashboard. Browsers block Web Bluetooth on plain local HTTP; use the deployed HTTPS URL for a real sensor connection. The JupyterLite workbench is at `http://localhost:8000/lab/`.
