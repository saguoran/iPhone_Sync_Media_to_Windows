[English] | [简体中文](README_CN.md)
# A Solution for Sync Media Files to PC(Windows) without iCloud
# iOS to PC High-Volume Media Sync

A lightweight, Python-based synchronization system designed to transfer large batches of photos and videos (1,000+ files) from an iPhone using **a-Shell** to a Windows PC. It utilizes a synchronous **Client-Server** model to ensure data integrity and automatic storage management.

## ⚙️ Architecture Overview

The system operates on a **Synchronous HTTP POST** protocol. Unlike asynchronous transfers that can overwhelm a home network, this project uses a "Lock-Step" mechanism:
1. **Request:** The iPhone sends a single binary file.
2. **Wait:** The iPhone thread blocks until the PC confirms the file is written to disk.
3. **Verification:** Upon receiving an `HTTP 200 OK`, the iPhone deletes the local copy to reclaim space.
4. **Iterate:** The loop moves to the next file in the 1,428-file queue.



## 🛠 Tech Stack

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Client** | Python 3.x (a-Shell iOS) | Scans local directory and pushes data. |
| **Server** | Flask + Waitress (Windows) | Production-grade WSGI server to receive files. |
| **Libraries** | `requests`, `tqdm`, `waitress` | Handles networking, progress bars, and serving. |

---

## 🚀 Setup Instructions

### 1. Windows Server (Receiver)
Install the dependencies and run the server script. **Waitress** is used instead of the default Flask development server to handle long-running TCP connections without timeouts.

#### PowerShell Administrator, The Firewall "Pass" Command, Without this, the Windows Firewall acts like a disconnected wire.
```PowerShell
New-NetFirewallRule -DisplayName "iPhone Sync Server" -Direction Inbound -LocalPort 5000 -Protocol TCP -Action Allow
```
#### Close it
```PowerShell
Remove-NetFirewallRule -DisplayName "iPhone Sync Server"
```
#### Start the server
```bash
pip install flask waitress
python pc_sync.py
```
![!\[text\](pc_sync.py)](server_screenshot.png)

* **Port:** 5000 (Ensure Windows Firewall allows inbound traffic on this port).
* **Storage:** Files are saved to the `iphone_sync/` directory.
* **Capacity:** Configured to handle individual files up to 10GB (for 4K/8K video).

### 2. iPhone Client (Sender)
Using the **a-Shell** app, navigate to your media folder and execute the sync.
1. Go to **Photos** app, 
2. Select all the photos or video you want to sync/send to PC.
3. Share all the selected media to **Save to Files**, then save the files to **On My iPhone/a-Shell** directory
Basically we copy the media files to **a-Shell** app, after the sync.py is finished, all the files will be copied to pc and deleted on that directory. If you want to save more space, you have to manually delete all these media on **Photos** app.
#### Create the sync.py on a-Shell
Copy the code on the iPhone clipboard, then go to **a-Shell** app
```
pbpaste > Documents\sync.py
```
Allow paste, then the sync.py file is created. doubt check the file and update the PC IP4 Address if needed.
```
cd Documents
vim sync.py
```

```bash
pip install requests tqdm
python sync.py
```
![!\[pc sync\](server_screenshot.png)](iPhone_screenshot.jpg)

---

## 📑 Technical Logic & Safety

### Atomic Deletion
To prevent data loss, the script follows a "Verify-then-Delete" logic. The `os.remove()` command is wrapped in a conditional block that only triggers if the server returns a successful status code. If a Wi-Fi dropout occurs, the file remains on the iPhone for the next sync attempt.

### Memory & Stream Handling
Files are opened in binary mode (`rb`). For high-volume transfers, this prevents memory exhaustion by streaming the file chunks over the network rather than loading the entire 1,428-file metadata into the RAM at once.

### Sequential Processing
By enforcing a single-threaded upload, we avoid **Disk I/O contention** on the Windows machine, ensuring that high-bitrate video files are written contiguously and without corruption.

---

## ⚠️ Requirements & Constraints
* **Network:** Both devices must be on the same local subnet (Wi-Fi).
* **iOS Sandbox:** Files must be moved/copied into the a-Shell `Documents` folder before the script can access them.
* **Power:** It is recommended to disable "Auto-Lock" on iOS during large transfers to prevent the OS from throttling the network interface.

---
