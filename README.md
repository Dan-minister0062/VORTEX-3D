# ⚡ VORTEX 3D — Universal File & Hash Auditor

![VORTEX 3D Dashboard](screenshots/idle.png)

## 📖 Overview
**VORTEX 3D** is a professional, high-performance password auditing tool. It combines the raw power of **Hashcat** (for standard hashes) and **John the Ripper** (for complex file hashes) with a stunning real-time 3D web interface.

It is designed for penetration testers and security auditors who need to test password strength on files or raw hashes quickly.

## 🚀 Key Features
- **Universal File Cracker:** Drag and drop locked `.pdf`, `.zip`, `.rar`, `.docx`, `.xlsx`, or `.pptx` files. VORTEX 3D automatically extracts the hash using `pdf2john`, `zip2john`, `office2john`, etc.
- **Hashcat Integration:** Cracks MD5, SHA1, and SHA256 hashes using the GPU-accelerated Hashcat engine.
- **John the Ripper Integration:** Automatically switches to John for complex file hashes (PDF/ZIP/Office).
- **Wordlist Manager:** Automatically loads wordlists from `~/Wordlists/` (including `rockyou.txt`) without needing to re-upload them.
- **Real-Time 3D Web:** A Three.js cyber-network background that turns **Red** and spins fast during cracking, and snaps to **Neon Green** on success.
- **One-Click Copy:** When a password is found, a "Copy Password" button lets you copy the exact, raw password to unlock your file.

## 🏗️ Architecture
1.  **Frontend:** HTML/CSS/JS with Three.js and Socket.IO.
2.  **Backend:** Python (Flask) that manages uploads, extracts hashes, and spawns Hashcat/John processes.
3.  **Wordlist Manager:** Reads directly from `~/Wordlists/` on Kali Linux.

## 📄 Project Report
For full technical details, architecture diagrams, and implementation notes, you can read the complete project report:
👉 [**Download VORTEX_3D_Project_Report.pdf**](VORTEX_3D_Project_Report.pdf)

## 🛠️ Installation (Kali Linux)

### 1. Prerequisites
```bash
sudo apt update
sudo apt install hashcat john qpdf enscript ghostscript -y
