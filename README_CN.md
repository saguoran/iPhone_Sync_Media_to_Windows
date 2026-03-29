[English](README.md) | [简体中文]
# 无需 iCloud 的 PC (Windows) 媒体文件同步方案

# iOS 到 PC 大批量媒体同步工具

这是一个轻量级的 Python 同步系统，旨在通过 iPhone 上的 **a-Shell** 将大批量照片和视频（1,000+ 文件）传输到 Windows PC。它利用同步 **客户端-服务器 (Client-Server)** 模型来确保数据完整性和自动存储管理。

## ⚙️ 架构概览

系统运行在 **同步 HTTP POST** 协议上。与可能导致家庭网络过载的异步传输不同，本项目使用“锁步 (Lock-Step)”机制：

1.  **请求：** iPhone 发送单个二进制文件。
2.  **等待：** iPhone 线程阻塞，直到 PC 确认文件已写入磁盘。
3.  **验证：** 收到 `HTTP 200 OK` 后，iPhone 删除本地副本以回收空间。
4.  **迭代：** 循环移动到 1,428 个文件队列中的下一个文件。

## 🛠 技术栈

| 组件 | 技术 | 角色 |
| :--- | :--- | :--- |
| **客户端** | Python 3.x (a-Shell iOS) | 扫描本地目录并推送数据。 |
| **服务器** | Flask + Waitress (Windows) | 生产级 WSGI 服务器，用于接收文件。 |
| **库** | `requests`, `tqdm`, `waitress` | 处理网络、进度条和后端服务。 |

-----

## 🚀 设置说明

### 1\. Windows 服务器（接收端）

安装依赖并运行服务器脚本。使用 **Waitress** 代替默认的 Flask 开发服务器，以处理长连接 TCP 且不产生超时。

#### 以管理员身份运行 PowerShell，执行防火墙“通行”命令。如果没有此操作，Windows 防火墙就像一根断开的导线。

```powershell
New-NetFirewallRule -DisplayName "iPhone Sync Server" -Direction Inbound -LocalPort 5000 -Protocol TCP -Action Allow
```

#### 关闭规则

```powershell
Remove-NetFirewallRule -DisplayName "iPhone Sync Server"
```

#### 启动服务器

```bash
pip install flask waitress
python pc_sync.py
```
![!\[text\](pc_sync.py)](server_screenshot.png)

  * **端口：** 5000（确保 Windows 防火墙允许此端口的入站流量）。
  * **存储：** 文件保存在 `iphone_sync/` 目录下。
  * **容量：** 配置为支持单个最大 10GB 的文件（适用于 4K/8K 视频）。

### 2\. iPhone 客户端（发送端）

使用 **a-Shell** 应用程序，导航到媒体文件夹并执行同步。

1.  打开 **照片 (Photos)** App。
2.  选择所有你想要同步/发送到 PC 的照片或视频。
3.  将所有选中的媒体分享至 **存储到“文件” (Save to Files)**，然后将文件保存到 **我的 iPhone/a-Shell** 目录。

基本上我们将媒体文件拷贝到 **a-Shell** 应用中，当 `sync.py` 运行结束后，所有文件都会被拷贝到 PC 并从该目录删除。如果你想节省更多空间，需要手动删除 **照片 (Photos)** App 中的这些媒体原件。

#### 在 a-Shell 中创建 sync.py

拷贝 iPhone 剪贴板中的代码，然后进入 **a-Shell** 应用：

```
pbpaste > Documents\sync.py
```

允许粘贴，随后 `sync.py` 文件即创建成功。请务必检查该文件，并在必要时更新 PC 的 IPv4 地址。

```
cd Documents
vim sync.py
```

```bash
pip install requests tqdm
python sync.py
```
![!\[pc sync\](server_screenshot.png)](iPhone_screenshot.jpg)

-----

## 📑 技术逻辑与安全性

### 原子化删除

为防止数据丢失，脚本遵循“先验证后删除”的逻辑。`os.remove()` 命令被包裹在条件块中，仅在服务器返回成功状态码时触发。如果 Wi-Fi 中断，文件将保留在 iPhone 上以供下次同步。

### 内存与流处理

文件以二进制模式 (`rb`) 打开。对于大批量传输，这通过在网络上流式传输文件块来防止内存耗尽，而不是一次性将所有 1,428 个文件的元数据加载到 RAM 中。

### 顺序处理

通过强制执行单线程上传，我们避免了 Windows 机器上的 **磁盘 I/O 争用**，确保高比特率视频文件能够连续写入且不发生损坏。

-----

## ⚠️ 要求与限制

  * **网络：** 两台设备必须在同一个局域网（Wi-Fi）下。
  * **iOS 沙盒：** 文件必须先移动/拷贝到 a-Shell 的 `Documents` 文件夹中，脚本才能访问。
  * **电源：** 建议在大批量传输期间禁用 iOS 的“自动锁定”，以防止操作系统节流网络接口。

-----