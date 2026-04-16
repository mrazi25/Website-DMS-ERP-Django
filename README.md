# 📄 DMS Dashboard — Quotation & Invoice Management System

Web-based system untuk mengelola **Quotation** dan **Invoice** dengan integrasi otomatis ke **Google Docs & Google Drive**.

---

## 🚀 Features

### 📌 Quotation Management

* Create quotation berdasarkan beberapa tipe:

  * Aneka Perbaikan
  * Rebranding (Pole / Neon / dll)
* Auto generate:

  * `quotation_no`
  * `slug` (SEO-friendly URL)
* Status workflow:

  * Draft → Sent → Approved → Rejected
* Export ke PDF via Google Docs Template
* Kirim ke client via WhatsApp

---

### 🧾 Invoice System (Advanced)

* 1 Quotation ➝ **Multiple Invoice**
* Bisa split berdasarkan item / toko (partial billing)
* Hanya item yang belum di-invoice yang bisa dipilih
* Mendukung:

  * Adjustment (penyesuaian harga)
  * Final amount calculation

---

### 🏗 Component-Based System (Aneka Perbaikan)

* Setiap quotation memiliki banyak component:

  * Nama toko
  * Deskripsi pekerjaan
  * Gambar (opsional)
  * Harga & kuantitas
* Bisa dipecah ke beberapa invoice

---

### ☁️ Google Integration

* Generate dokumen via **Google Apps Script**
* Output:

  * Google Docs (editable)
  * PDF (public link)
* Auto upload:

  * Quotation PDF
  * Invoice PDF
  * Accepted Document (ACC)

---

### 📂 File Management

* Upload accepted quotation (PDF)
* Delete file (Drive + DB)
* Multiple file type:

  * Quotation
  * Invoice
  * Accepted Document

---

### 📲 WhatsApp Integration

* Kirim quotation langsung ke client
* Auto format nomor Indonesia (08 → 62)
* Include link PDF

---

## 🧱 Tech Stack

* **Backend**: Django 4.x
* **Frontend**: Bootstrap 5 + Vanilla JS
* **Database**: SQLite (default, bisa PostgreSQL)
* **Storage**: Google Drive
* **Document Engine**: Google Docs API (Apps Script)

---

## 📁 Project Structure (Simplified)

```id="qs6y1m"
billing/
    models.py
    views.py
    urls.py
    forms.py

clients/
masters/

templates/
    billing/
        quotation/
        invoice/

media/
```

---

## ⚙️ Installation

### 1. Clone Repo

```bash id="4s4vqq"
git clone https://github.com/USERNAME/REPO.git
cd REPO
```

---

### 2. Create Virtual Environment

```bash id="0m6e2h"
python -m venv venv
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows
```

---

### 3. Install Dependencies

```bash id="mjotmk"
pip install -r requirements.txt
```

---

### 4. Environment Setup

Buat file `.env`:

```env id="9kprg5"
SCRIPT_URL=https://script.google.com/macros/s/YOUR_SCRIPT_ID/exec
```

---

### 5. Run Migration

```bash id="l2iq6k"
python manage.py migrate
```

---

### 6. Run Server

```bash id="mrr0gy"
python manage.py runserver
```

---

## 🔑 Core Concepts

### 1. Quotation

* Parent object
* Menyimpan semua data utama
* Memiliki banyak:

  * Components (Aneka Perbaikan)
  * Files
  * Invoices

---

### 2. Invoice

* Turunan dari quotation
* Bisa lebih dari satu per quotation
* Berisi subset dari component

---

### 3. Component

* Unit pekerjaan (per toko)
* Bisa:

  * Masuk ke invoice tertentu
  * Atau belum ditagihkan

---

## 🔄 Workflow

```id="9sdc9o"
Create Quotation
    ↓
Add Components
    ↓
Generate PDF
    ↓
Send to Client
    ↓
Upload Accepted Document
    ↓
Create Invoice (Partial / Full)
    ↓
Generate Invoice PDF
```

---

## 📄 Google Apps Script

System menggunakan endpoint:

```id="bxp1hp"
POST SCRIPT_URL
```

### Actions:

* `generateQuotation`
* `generateInvoice`
* `uploadAcceptedQuotation`
* `deleteFile`

---

## ⚠️ Security Notes

* Jangan commit:

  * `.env`
  * API keys
* Gunakan environment variable untuk:

  * Google Script URL
* Batasi akses Google Drive file (jika perlu)

---

## 📌 Future Improvements

* Payment tracking (Paid / Unpaid)
* Invoice due date
* Reminder otomatis (WhatsApp / Email)
* Dashboard analytics
* Multi-user role system

---

## 👨‍💻 Author

Developed for internal business workflow automation.

---

## 📜 License

Private / Internal Use (adjust sesuai kebutuhan)

---