# 🎯 GFL2 Tactical Doll Roster API & Web App

Aplikasi **REST API & Web Tracker** berbasis **Python (Flask)**, **MariaDB**, dan **JWT Authentication** untuk mengelola data roster T-Doll *Girls' Frontline 2* secara terstruktur dan aman.

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-REST_API-black?logo=flask&logoColor=white)
![MariaDB](https://img.shields.io/badge/MariaDB-Database-003545?logo=mariadb&logoColor=white)
![JWT](https://img.shields.io/badge/Auth-JWT_Bearer_Token-orange?logo=jsonwebtokens&logoColor=white)

---

## 📖 Deskripsi Program

**GFL2 Tactical Doll Roster API & Web App** memisahkan hak akses antara **mode baca publik** dan **mode kelola terproteksi**:

- **Publik (Tanpa Login):** Siapa pun dapat melihat seluruh daftar roster T-Doll beserta detail masing-masing doll.
- **Terproteksi (Wajib JWT):** Hanya *Commander* yang sudah melakukan registrasi dan login yang mendapatkan token JWT untuk menambah, memperbarui *fortification* / status *attachment*, serta menghapus data T-Doll.

Menggunakan **JWT (JSON Web Token)** membuat API bersifat *stateless*—server tidak perlu menyimpan sesi login di memori, cukup memvalidasi tanda tangan token menggunakan `JWT_SECRET_KEY` yang tersimpan di file `.env`.

---

## ✨ Fitur Utama

- **Autentikasi Stateless dengan JWT:** Mendukung registrasi akun Commander (`POST /register`) dan login (`POST /login`) yang mengembalikan token JWT.
- **CRUD Roster T-Doll Lengkap:** Tambah, tampilkan semua, lihat detail per ID, update progres *fortification* & *attachment*, serta hapus data.
- **Keamanan Berlapis:**
  - Endpoint modifikasi data (`POST`, `PUT`, `DELETE`) dilindungi validasi token JWT.
  - Kredensial database dan `JWT_SECRET_KEY` dipisahkan ke dalam file `.env` dan diabaikan oleh `.gitignore`.
- **Antarmuka Web Terintegrasi:** Dilengkapi halaman HTML (`index.html`, `login.html`) dan styling CSS (`style.css`).

---

## 🗂️ Struktur Folder

```text
gfl2-api/
├── .venv/              # Virtual environment Python
├── static/
│   └── style.css       # Styling antarmuka web
├── templates/
│   ├── index.html      # Halaman utama roster T-Doll
│   └── login.html      # Halaman login Commander
├── .env                # Konfigurasi rahasia (DB & JWT_SECRET_KEY)
├── .gitignore          # Mencegah file sensitif ikut ter-commit
├── app.py              # Routing web & 7 endpoint REST API + JWT
├── README.md           # Dokumentasi proyek
├── requirements.txt    # Daftar dependensi Python
└── schema.sql          # Skema database db_gfl2_roster (users, dolls)
```

---

## 🔌 Daftar Endpoint API

| No | Method | Endpoint | Deskripsi | Akses |
|---:|:---:|---|---|---|
| 1 | `POST` | `/register` | Registrasi akun Commander baru | Publik |
| 2 | `POST` | `/login` | Autentikasi akun & pembuatan token JWT | Publik |
| 3 | `GET` | `/dolls` | Mengambil seluruh data roster T-Doll | Publik |
| 4 | `GET` | `/dolls/<id>` | Mengambil detail 1 T-Doll berdasarkan ID | Publik |
| 5 | `POST` | `/dolls` | Menambahkan T-Doll baru ke roster | **Wajib JWT** |
| 6 | `PUT` | `/dolls/<id>` | Memperbarui *fortification* & status *attachment* | **Wajib JWT** |
| 7 | `DELETE` | `/dolls/<id>` | Menghapus T-Doll dari roster | **Wajib JWT** |

---

## 🗄️ Database (`db_gfl2_roster`)

Struktur database tersedia pada file `schema.sql` dengan dua tabel utama:
- **`users`** — Menyimpan data akun Commander untuk proses autentikasi.
- **`dolls`** — Menyimpan data roster T-Doll beserta progres *fortification* dan status *attachment*.

### Perintah Cek Database via Terminal
```bash
# Pastikan layanan MariaDB aktif
sudo systemctl start mariadb

# Lihat daftar tabel
sudo mariadb -D db_gfl2_roster -e "SHOW TABLES;"

# Lihat struktur & isi tabel users
sudo mariadb -D db_gfl2_roster -e "DESCRIBE users; SELECT * FROM users;"

# Lihat struktur & isi tabel dolls
sudo mariadb -D db_gfl2_roster -e "DESCRIBE dolls; SELECT * FROM dolls;"
```

---

## 🚀 Cara Menjalankan Program dari Terminal

### 1. Masuk ke Folder Proyek
```bash
cd /home/fafaalhasny/Documents/belajar-flask/gfl2-api
```

### 2. Nyalakan Layanan MariaDB
```bash
sudo systemctl start mariadb
```

### 3. Import Skema Database (Hanya jika database belum ada)
```bash
sudo mariadb < schema.sql
```

### 4. Pastikan File `.env` Sudah Siap
Pastikan file `.env` sudah berisi kredensial database dan `JWT_SECRET_KEY`.

### 5. Jalankan Aplikasi Flask
```bash
./.venv/bin/python app.py
```

### 6. Akses Aplikasi
- **Web Browser:** Buka `http://127.0.0.1:5000`
- **Uji Endpoint API:** Gunakan Postman / Thunder Client atau `curl` pada alamat `http://127.0.0.1:5000`

*(Tekan `Ctrl + C` di terminal untuk menghentikan server).*

---

## 🧪 Contoh Pengujian API (Terminal / `curl`)

### 1. Login untuk Mendapatkan Token JWT
```bash
curl -X POST [http://127.0.0.1:5000/login](http://127.0.0.1:5000/login) \
  -H "Content-Type: application/json" \
  -d '{"username":"nama_commander","password":"password_kamu"}'
```

### 2. Mengakses Endpoint Terproteksi (Contoh: Tambah T-Doll)
Ganti `<token_jwt>` dengan token yang didapat dari response `/login`:
```bash
curl -X POST [http://127.0.0.1:5000/dolls](http://127.0.0.1:5000/dolls) \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token_jwt>" \
  -d '{"name":"Groza","rarity":"SR","element":"Burn"}'
```

---

## 🔒 Catatan Keamanan

- Jangan pernah mengunggah file `.env` ke repositori publik.
- Sertakan token pada header request untuk endpoint terproteksi dengan format:
  ```http
  Authorization: Bearer <token_jwt>
  ```
