# PROUSB - Local Network File Transfer System

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.0+-000000?style=flat-square&logo=flask&logoColor=white)](https://palletsprojects.com/p/flask/)
[![Tkinter](https://img.shields.io/badge/GUI-Tkinter-blue?style=flat-square)](https://docs.python.org/3/library/tkinter.html)
[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=flat-square&logo=windows&logoColor=white)](https://www.microsoft.com/windows)

---

## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Tech Stack and Dependencies](#tech-stack-and-dependencies)
- [Project Directory Structure](#project-directory-structure)
- [Prerequisites](#prerequisites)
- [Installation and Setup](#installation-and-setup)
- [Running the Application](#running-the-application)
- [Building the Executable](#building-the-executable)
- [How It Works](#how-it-works)
  - [Host Application Workflow](#host-application-workflow)
  - [Client Web Interface Workflow](#client-web-interface-workflow)
- [API and Route Specifications](#api-and-route-specifications)
- [Network and Firewall Configuration](#network-and-firewall-configuration)
- [Troubleshooting and Common Issues](#troubleshooting-and-common-issues)
- [Security Considerations](#security-considerations)

---

## Overview

**PROUSB** is a standalone, lightweight local network file sharing and management utility designed for Windows environments. It bridges the gap between desktop workstations and mobile or secondary devices without requiring physical USB cables, cloud storage accounts, internet connectivity, or third-party mobile applications.

By combining a native **Tkinter** desktop interface with a background **Flask** HTTP web server, PROUSB allows users to select any local directory on their computer and broadcast it across the local Wi-Fi or LAN. A dynamic QR code generated directly inside the desktop GUI enables instant one-scan access from mobile browsers, providing full upload, download, rename, and delete capabilities.

---

## Key Features

- **Zero Cloud Dependency**: Operates entirely over local area networks (LAN / Wi-Fi). No external internet traffic or subscription required.
- **Cross-Platform Client Compatibility**: Any device with a modern web browser (iOS, Android, macOS, Linux, Windows) can connect to the shared directory.
- **Real-Time QR Code Generation**: Automatically resolves the host machine's local IP address and displays a scannable QR code on the desktop GUI for immediate mobile connection.
- **Drag-and-Drop Web Uploads**: Web interface supports multi-file drag-and-drop as well as native file dialog selection.
- **File Management Operations**:
  - File list with automatic human-readable size conversions (Bytes up to Petabytes).
  - Single-click file downloads.
  - Asynchronous file deletion.
  - Asynchronous file renaming.
- **Non-Blocking Threaded Server**: Powered by a custom `ServerThread` wrapping Werkzeug's WSGI server, enabling instant startup and graceful shutdown without locking the GUI.
- **Windows Integration**: Configured with custom `AppUserModelID` for proper taskbar grouping and native `.ico` icon integration.
- **Single-Binary Distribution**: Fully pre-configured PyInstaller specification (`PROUSB.spec`) to package the entire project into a self-contained `.exe`.

---

## System Architecture

```
                         +-------------------------------------------------------------------------+
                         |                              HOST MACHINE                               |
                         |                                                                         |
                         |  +-------------------------------------------------------------------+  |
                         |  |                     Tkinter Desktop GUI                           |  |
                         |  |  - Folder Selector Dialog                                         |  |
                         |  |  - Server Control (Start / Stop)                                  |  |
                         |  |  - IP Resolver & QR Code Generator (qrcode + PIL)                 |  |
                         |  +---------------------------------+---------------------------------+  |
                         |                                    | Controls Thread                    |
                         |                                    v                                    |
                         |  +-------------------------------------------------------------------+  |
                         |  |                   Flask HTTP Server (Port 8080)                   |  |
                         |  |                   Managed via ServerThread (Werkzeug)             |  |
                         |  |  - Route: /                 -> List Files & Render UI             |  |
                         |  |  - Route: /download/<file>  -> Binary Stream Download             |  |
                         |  |  - Route: /upload           -> Multi-part Form Upload Handler     |  |
                         |  |  - Route: /delete/<file>    -> File System Removal                |  |
                         |  |  - Route: /rename           -> File System Rename                 |  |
                         |  +---------------------------------+---------------------------------+  |
                         |                                    | Direct Disk Access                 |
                         |                                    v                                    |
                         |  +-------------------------------------------------------------------+  |
                         |  |                     Selected Local Directory                      |  |
                         |  +-------------------------------------------------------------------+  |
                         +------------------------------------+------------------------------------+
                                                              |
                                                   Local Network (LAN / Wi-Fi)
                                                   Port 8080 HTTP Protocol
                                                              |
                         +------------------------------------+------------------------------------+
                         |                         CLIENT DEVICES                                  |
                         |         (Smartphones, Tablets, Laptops, Other Desktops)                 |
                         |                                                                         |
                         |  +-------------------------------------------------------------------+  |
                         |  |                         Web Browser                               |  |
                         |  |  - Scans QR code or navigates to http://<Host-IP>:8080            |  |
                         |  |  - Interacts with HTML5 / Vanilla JS Responsive Web Portal        |  |
                         |  |  - Performs Downloads, Uploads, Renames, Deletions via Fetch API  |  |
                         |  +-------------------------------------------------------------------+  |
                         +-------------------------------------------------------------------------+
```

---

## Tech Stack and Dependencies

### Core Technologies

| Layer                     | Technology                                   | Purpose                                                                   |
| :------------------------ | :------------------------------------------- | :------------------------------------------------------------------------ |
| **GUI Framework**         | `tkinter` (Python Standard Library)          | Native desktop user interface and controls                                |
| **Backend Framework**     | `Flask` + `Werkzeug`                         | Local HTTP API, template rendering, and file streaming                    |
| **Image & QR Processing** | `qrcode` + `Pillow (PIL)`                    | QR code generation and rendering inside Tkinter                           |
| **System & Networking**   | `socket`, `ctypes`, `threading`, `os`, `sys` | Local IP extraction, Windows process ID, thread management                |
| **Frontend Web Client**   | HTML5, CSS3, Vanilla JavaScript              | Client UI, drag-and-drop listeners, asynchronous fetch requests           |
| **Packaging**             | `PyInstaller`                                | Bundles Python runtime, assets, and dependencies into a single executable |

### Python Dependencies Summary

- `Flask`
- `Werkzeug`
- `qrcode`
- `Pillow`
- `pyinstaller` (for compiling builds)

---

## Project Directory Structure

```
PROUSB/
|-- app.py                  # Main entry point: Tkinter GUI and Flask server logic
|-- app.ico                 # Application icon for window and taskbar branding
|-- PROUSB.spec             # PyInstaller build specification file
|-- templates/
|   `-- index.html          # Web interface template rendered for client devices
|-- build/                  # Build artifacts generated during PyInstaller compilation
|-- dist/
|   `-- PROUSB.exe          # Compiled standalone Windows executable binary
`-- venv/                   # Python virtual environment directory
```

---

## Prerequisites

Before running from source or building the executable, ensure the following requirements are met:

1. **Operating System**: Windows 10 or Windows 11 (recommended).
2. **Python Version**: Python 3.8 to 3.12 (with `tcl/tk` support enabled during installation).
3. **Local Network**: Host machine and client devices must be connected to the same Local Area Network (Wi-Fi router, mobile hotspot, or Ethernet switch).

---

## Installation and Setup

### 1. Clone or Download Repository

Open your terminal or PowerShell and navigate to the project directory:

```powershell
cd d:\PROUSB
```

### 2. Set Up Virtual Environment

It is recommended to use a virtual environment to manage dependencies:

```powershell
# Create virtual environment (if not already created)
python -m venv venv

# Activate virtual environment in PowerShell
.\venv\Scripts\Activate.ps1

# (Alternative for Command Prompt)
# .\venv\Scripts\activate.bat
```

### 3. Install Required Packages

Install all necessary libraries into the activated environment:

```powershell
pip install Flask Werkzeug qrcode Pillow pyinstaller
```

---

## Running the Application

To launch the host desktop application from source:

```powershell
python app.py
```

### Launch Sequence

1. The **PROUSB** desktop window will appear.
2. Click **Select Folder** to choose the directory you want to share.
3. Click **Start Server**.
4. The application will bind to port `8080`, display your local network URL (e.g., `http://192.168.1.15:8080`), and generate a scannable QR code.
5. On your phone or secondary device, open the camera or browser and navigate to the displayed URL.
6. To terminate the server safely, click **Stop Server** or close the desktop application window.

---

## Building the Executable

PROUSB includes a pre-configured `PROUSB.spec` file that packages the entire application into a single `.exe` file without requiring an installed Python interpreter on target machines.

### Build Command

Run PyInstaller using the existing specification file:

```powershell
pyinstaller --noconsole --onefile --add-data "templates;templates" --name "PROUSB" app.py
```

### Specification Configuration Details

The `PROUSB.spec` file handles asset bundling and window settings:

```python
datas=[
    ('templates', 'templates'),  # Bundles web templates into runtime temp folder
    ('app.ico', '.')             # Bundles application icon
]
console=False                    # Suppresses command prompt window in GUI mode
icon=['app.ico']                 # Embeds icon into the Windows executable binary
```

The resulting standalone executable will be located in:

```
dist/PROUSB.exe
```

---

## How It Works

### Host Application Workflow

1. **Resource Resolution (`get_resource_path`)**:
   Checks whether the app is executing inside a PyInstaller frozen bundle (`sys._MEIPASS`) or standard Python runtime, ensuring templates and icons resolve properly.

2. **Network IP Resolution (`get_local_ip`)**:
   Opens a lightweight UDP socket descriptor against an external routing address (`8.8.8.8:80`) to accurately determine the active local network interface IP without sending actual outbound packets.

3. **Background Server Thread (`ServerThread`)**:
   Spawns a daemon thread hosting the `werkzeug.serving.make_server` WSGI instance. This isolates network request handling from the Tkinter main event loop, preventing UI freezing.

4. **Dynamic QR Generation**:
   Constructs a matrix QR code from the resolved URL using `qrcode.QRCode` and converts it into a `PhotoImage` via `Pillow` for display in the Tkinter label.

5. **Graceful Shutdown**:
   Intercepts window close events (`WM_DELETE_WINDOW`) and `Stop Server` button triggers to perform a synchronous socket closure and thread cleanup.

---

### Client Web Interface Workflow

1. **Dashboard Loading**:
   Client browser requests `GET /`. The server reads the host's selected directory with `os.listdir()`, computes file sizes, and renders `templates/index.html`.

2. **File Uploading**:
   - Files dragged into the designated drop zone or selected via the file picker trigger an asynchronous `multipart/form-data` POST request to `/upload`.
   - The UI shows an upload status indicator and automatically refreshes the directory listing upon completion.

3. **File Downloading**:
   Clicking the **Download** button triggers a direct attachment stream from `/download/<filename>` using Flask's `send_from_directory`.

4. **File Renaming**:
   Clicking the **Rename** button opens a prompt for the new name and dispatches a JSON payload (`old_name`, `new_name`) to `POST /rename`.

5. **File Deletion**:
   Clicking the **Delete** button prompts for confirmation and issues a `POST /delete/<filename>` request to remove the file or empty directory from the host disk.

---

## API and Route Specifications

| Method | Endpoint               | Description                            | Request Body / Parameters                   | Response                               |
| :----- | :--------------------- | :------------------------------------- | :------------------------------------------ | :------------------------------------- |
| `GET`  | `/`                    | Renders the web file manager dashboard | None                                        | HTML Webpage                           |
| `GET`  | `/download/<filename>` | Streams file to client as attachment   | URL parameter: `filename`                   | Binary File Stream                     |
| `POST` | `/upload`              | Receives and writes uploaded files     | `multipart/form-data` (`files[]`)           | `{"status": "success"}` or `400 Error` |
| `POST` | `/delete/<filename>`   | Deletes target file or empty folder    | URL parameter: `filename`                   | `{"status": "success"}`                |
| `POST` | `/rename`              | Renames an existing file or directory  | `application/json` (`{old_name, new_name}`) | `{"status": "success"}`                |

---

## Network and Firewall Configuration

If client devices cannot reach the host machine URL:

1. **Windows Defender Firewall**:
   - Ensure Python or `PROUSB.exe` is permitted to receive inbound connections on Private Networks.
   - You can create an inbound rule for TCP Port `8080` in **Windows Defender Firewall with Advanced Security**.

2. **Network Profile Type**:
   - Ensure your active Wi-Fi connection profile in Windows Settings is set to **Private Network** rather than **Public Network**. Public network mode enforces strict device isolation.

3. **Router AP Isolation**:
   - Some enterprise, guest, or public Wi-Fi networks enable **Access Point (AP) Isolation / Client Isolation**, which blocks direct communication between connected devices. Ensure devices are on a network where peer-to-peer traffic is permitted.

---

## Troubleshooting and Common Issues

### 1. Error: "Please select a folder first!"

- **Cause**: The server was started before choosing a valid host directory.
- **Solution**: Click **Select Folder**, pick any folder on your hard drive, and then click **Start Server**.

### 2. Mobile Device Cannot Load the Webpage

- **Check IP Address**: Verify both host and mobile device are connected to the same Wi-Fi SSID.
- **Test Host Loopback**: On the host machine, open `http://127.0.0.1:8080` in a browser. If it works locally, the issue is Windows Firewall or AP Isolation.
- **Port Conflict**: If port `8080` is in use by another service (e.g., development proxy, Tomcat), modify `PORT = 8080` in `app.py` to another port such as `8888` or `5000`.

### 3. Upload Fails on Large Files

- **Cause**: Browser timeout or system memory constraints.
- **Solution**: Flask streams file chunks directly to disk using `secure_filename`. Ensure sufficient free disk space exists on the host drive containing the selected directory.

---

## Security Considerations

- **Local Network Scope**: The web server binds to `0.0.0.0:8080` without authentication. Anyone connected to the same local network subnet who knows or scans the IP can view, upload, rename, or delete files within the selected folder.
- **Folder Isolation**: Never share critical system directories (e.g., `C:\Windows`, `C:\Program Files`, or user profile root `C:\Users\<username>`). Only select dedicated transfer directories.
- **Network Trust**: Only run PROUSB on trusted private home or office networks. Avoid running on open public Wi-Fi hotspots without host firewall restrictions.

---
