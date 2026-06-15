# Warehouse WMS — Setup Guide

## What you need
- One computer to act as the **server** (stays on while warehouse is operating)
- Other devices (phones, tablets, PCs) access it via browser — nothing to install on them

---

## Step 1 — Install Python

Go to https://www.python.org/downloads/ and download Python 3.11 or newer.

**Windows:** During install, check ✅ "Add Python to PATH" before clicking Install.

**Mac:** Python may already be installed. Open Terminal and type `python3 --version` to check.

---

## Step 2 — Start the server

**Windows:**
1. Double-click `start.bat`
2. A black window will open — keep it running

**Mac / Linux:**
1. Open Terminal in this folder
2. Run: `chmod +x start.sh && ./start.sh`

You will see something like:

```
==================================================
  ✅  Warehouse WMS is running!
  This computer : http://localhost:8000
  Other devices : http://192.168.1.45:8000
==================================================
```

---

## Step 3 — Open in browser

- **On the server computer:** open http://localhost:8000
- **On other devices (same Wi-Fi/LAN):** open the IP address shown, e.g. http://192.168.1.45:8000

---

## How to use

### Inbound
1. Go to the **Inbound** tab
2. Scan or type the barcode → press Enter
3. Enter quantity and bin location → Confirm
4. If the barcode is new, it's created automatically

### Outbound
1. Go to the **Outbound** tab
2. Scan or type the barcode → press Enter
3. Enter quantity → Confirm

### Inventory
- View all items with current stock and bin location
- Search by barcode or bin location

### History
- Full log of all inbound and outbound operations

---

## Where is my data?

Your data is stored in `warehouse.db` — a single file in this folder.
Back it up by copying that file. That's all.

---

## Stop the server

Press `Ctrl + C` in the terminal / command window.

---

## Troubleshooting

**"pip is not recognized"** → Reinstall Python and check "Add to PATH"

**Other devices can't connect** →
- Make sure all devices are on the same Wi-Fi network
- Check Windows Firewall: allow Python through the firewall
- Try turning off the firewall temporarily to test

**Port already in use** → Change `port=8000` in `main.py` to another number like `8080`
