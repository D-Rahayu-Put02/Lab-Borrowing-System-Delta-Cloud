# 🧪 DeltaCloud — Lab Borrowing System (`LABPINJAM`)

Aplikasi web peminjaman alat laboratorium berbasis **Python Flask** (REST API & static server) dan **HTML/CSS/JavaScript** (`fetch()`) dengan penyimpanan data *in-memory*, dirancang untuk memenuhi spesifikasi sistem peminjaman lab **DeltaCloud** (Kelas **IF-12-02**).

---

## ✨ Fitur Utama

* **Autentikasi Pengguna (`User`):** Halaman **Login** dan **Register** untuk masuk ke sistem serta menampilkan identitas & peran pengguna aktif.
* **Dashboard Ringkasan:**
  * Kartu KPI **Total Equipment**, **Active Loans**, dan **Overdue Items**.
  * Grafik **Monthly Borrowing Trends** dan tabel **Recent Loans**.
  * Pencarian cepat lintas data (*equipment, members, loans*).
* **Manajemen Peralatan (`Equipment`):** Tambah alat, filter berdasarkan nama/kategori atau ketersediaan stok (`stock > 0`), perbarui stok, dan hapus data alat.
* **Manajemen Anggota (`Members`):** Tambah dan kelola data anggota lab (`name`, `nim`, `email`, `phone`) serta lihat riwayat peminjaman per anggota (`/members/<id>/history`).
* **Manajemen Peminjaman & Pengembalian (`Loans`):**
  * Catat transaksi peminjaman baru (`POST /loans`) dengan validasi stok dan pengurangan stok otomatis.
  * Proses pengembalian alat (`PUT /loans/<id>/return`) yang mengisi tanggal kembali, memperbarui status (`Active`, `Overdue`, `Returned`), dan mengembalikan stok.
  * Laporan item terlambat (`GET /reports/overdue`).

---

## 🛠️ Tech Stack

* **Back-End:** Python, Flask (`app.py`)
* **Front-End:** HTML5, CSS3, Vanilla JavaScript (`index.html`)
* **Data Storage:** *In-memory* Python collections (tanpa *database* eksternal)

---

## 📁 Struktur Proyek

```text
Lab-Borrowing-System-Delta-Cloud/
├── app.py          # REST API endpoints & static file server
├── index.html      # Antarmuka web (Auth, Dashboard, Equipment, Members, Loans)
└── README.md       # Dokumentasi proyek
