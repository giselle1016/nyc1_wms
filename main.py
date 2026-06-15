"""
Warehouse WMS - Backend Server
Run this file to start the system.
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import sqlite3
import time
import uuid
import socket
import os

# ── App setup
app = FastAPI()
DB_PATH = "warehouse.db"


# ══════════════════════════════════════════
#  DATABASE
# ══════════════════════════════════════════

def get_db():
    """Open a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   # lets us access columns by name
    return conn


def init_db():
    """Create tables if they don't exist yet."""
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS products (
            barcode      TEXT    PRIMARY KEY,
            quantity     INTEGER NOT NULL DEFAULT 0,
            location     TEXT    NOT NULL DEFAULT '',
            last_updated INTEGER NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id         TEXT    PRIMARY KEY,
            barcode    TEXT    NOT NULL,
            type       TEXT    NOT NULL,   -- 'in' or 'out'
            quantity   INTEGER NOT NULL,
            location   TEXT    NOT NULL DEFAULT '',
            date       INTEGER NOT NULL,
            before_qty INTEGER NOT NULL,
            after_qty  INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()


init_db()   # runs once when the server starts


# ══════════════════════════════════════════
#  REQUEST MODELS
# ══════════════════════════════════════════

class InboundRequest(BaseModel):
    barcode:  str
    quantity: int
    location: str

class OutboundRequest(BaseModel):
    barcode:  str
    quantity: int


# ══════════════════════════════════════════
#  API ROUTES
# ══════════════════════════════════════════

@app.get("/api/products")
def get_products():
    """Return all products, newest first."""
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM products ORDER BY last_updated DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.post("/api/inbound")
def inbound(req: InboundRequest):
    """
    Receive stock for a barcode.
    - If the barcode is new, create it automatically.
    - If it already exists, add to its quantity and update the bin location.
    """
    if req.quantity <= 0:
        raise HTTPException(status_code=400, detail="Quantity must be greater than 0")
    if not req.location.strip():
        raise HTTPException(status_code=400, detail="Bin location is required")

    conn  = get_db()
    now   = int(time.time() * 1000)   # milliseconds timestamp
    row   = conn.execute(
        "SELECT * FROM products WHERE barcode = ?", (req.barcode,)
    ).fetchone()

    before = row["quantity"] if row else 0
    after  = before + req.quantity

    if row:
        conn.execute(
            "UPDATE products SET quantity = ?, location = ?, last_updated = ? WHERE barcode = ?",
            (after, req.location.upper(), now, req.barcode)
        )
    else:
        conn.execute(
            "INSERT INTO products (barcode, quantity, location, last_updated) VALUES (?, ?, ?, ?)",
            (req.barcode, after, req.location.upper(), now)
        )

    tx_id = "T" + uuid.uuid4().hex[:10].upper()
    conn.execute(
        "INSERT INTO transactions VALUES (?, ?, 'in', ?, ?, ?, ?, ?)",
        (tx_id, req.barcode, req.quantity, req.location.upper(), now, before, after)
    )
    conn.commit()
    conn.close()

    return {"ok": True, "barcode": req.barcode, "before": before, "after": after}


@app.post("/api/outbound")
def outbound(req: OutboundRequest):
    """
    Dispatch stock for a barcode.
    - Barcode must already exist.
    - Cannot dispatch more than current stock.
    """
    if req.quantity <= 0:
        raise HTTPException(status_code=400, detail="Quantity must be greater than 0")

    conn = get_db()
    row  = conn.execute(
        "SELECT * FROM products WHERE barcode = ?", (req.barcode,)
    ).fetchone()

    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Barcode not found")
    if row["quantity"] < req.quantity:
        conn.close()
        raise HTTPException(status_code=400, detail=f"Only {row['quantity']} in stock")

    now    = int(time.time() * 1000)
    before = row["quantity"]
    after  = before - req.quantity

    conn.execute(
        "UPDATE products SET quantity = ?, last_updated = ? WHERE barcode = ?",
        (after, now, req.barcode)
    )

    tx_id = "T" + uuid.uuid4().hex[:10].upper()
    conn.execute(
        "INSERT INTO transactions VALUES (?, ?, 'out', ?, ?, ?, ?, ?)",
        (tx_id, req.barcode, req.quantity, row["location"], now, before, after)
    )
    conn.commit()
    conn.close()

    return {"ok": True, "barcode": req.barcode, "before": before, "after": after}


@app.get("/api/transactions")
def get_transactions():
    """Return the last 500 transactions, newest first."""
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM transactions ORDER BY date DESC LIMIT 500"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.delete("/api/products/{barcode}")
def delete_product(barcode: str):
    """Remove a product from inventory (transaction history is kept)."""
    conn = get_db()
    conn.execute("DELETE FROM products WHERE barcode = ?", (barcode,))
    conn.commit()
    conn.close()
    return {"ok": True}


# ── Serve the frontend
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def serve_frontend():
    return FileResponse("static/index.html")


# ══════════════════════════════════════════
#  START
# ══════════════════════════════════════════

if __name__ == "__main__":
    import uvicorn

    # Detect local IP so other devices know the address
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
    except Exception:
        local_ip = "127.0.0.1"

    print("\n" + "=" * 52)
    print("  ✅  Warehouse WMS is running!")
    print(f"  This computer : http://localhost:8000")
    print(f"  Other devices : http://{local_ip}:8000")
    print("  Press Ctrl+C to stop.")
    print("=" * 52 + "\n")

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
