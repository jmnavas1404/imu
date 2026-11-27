# IMU — JupyterLite browser dashboard

This repository publishes a static JupyterLite site on GitHub Pages. The workflow builds on pushes to `main` and sets the Pages base URL from the repository name.

## Current content

`content/imu_dashboard.html` is the browser version of the sensor interface. On a browser with Web Bluetooth, open it at:

**https://jmnavas1404.github.io/imu/files/imu_dashboard.html**

It draws live gyroscope, accelerometer, and magnetometer charts and downloads recorded samples as CSV. The direct browser connection follows Capture2Go's BLE protocol. The original `content/session_3.py` remains as the desktop version; Tkinter itself cannot run in a browser.

Web Bluetooth is not available in every browser or system. Firefox and Safari do not expose it, and Linux browser support is limited. A static GitHub Pages site cannot add Bluetooth support to those browsers. For these computers, use the local bridge below: it runs the existing Capture2Go Python SDK on the computer with the sensor and serves the same interface to any browser over `localhost`.

## Use the local bridge (all desktop browsers)

Install Python 3.11 or newer on the computer that has the Bluetooth sensor. From a clone of this repository, create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell, use `py -3 -m venv .venv` and then `.venv\Scripts\Activate.ps1` instead. Then, on all systems, run:

```bash
python -m pip install -r local_bridge_requirements.txt
python local_bridge.py
```

Open **http://127.0.0.1:8765** in any browser on that computer, enter the sensor name (for example `IMU_3dbe7`), and select **Connect Bluetooth sensor**. Python handles the BLE connection; the browser only renders the page. Keep the terminal and browser tab open during measurement. This uses the same native Capture2Go SDK as the desktop program.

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

The dashboard is available at `http://localhost:8000/files/imu_dashboard.html` in a local JupyterLite build. For the cross-browser bridge, use the `local_bridge.py` server above. The JupyterLite workbench is at `http://localhost:8000/lab/`.
