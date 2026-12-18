# Pasang GitHub Profile — Brahmana01

Tema: The Blaugrana Developer. Semua aset visual dibuat lokal dengan SVG; tidak bergantung pada layanan statistik atau gambar pihak ketiga.

## 1. Siapkan repository

Buka https://github.com/new apabila repository profil belum ada.
- Repository name: **Brahmana01** (persis sama dengan username).
- Visibility: **Public**.
- Aktifkan Add README, lalu Create repository.

Jika repository `Brahmana01/Brahmana01` sudah dibuat, langsung lanjut.

## 2. Masukkan file ZIP

Buka PowerShell pada direktori kerja, lalu jalankan:

    git clone https://github.com/Brahmana01/Brahmana01.git
    cd Brahmana01

Ekstrak ZIP yang diunduh ke folder `Brahmana01` hasil clone tersebut.
Ganti README lama ketika diminta, dan pastikan tidak ada subfolder paket tambahan.
Isi repository setelah ekstrak harus mencakup:

    Brahmana01/
    ├── README.md
    ├── SETUP.md
    ├── assets/
    │   └── activity/
    ├── scripts/
    │   └── generate_activity.py
    └── .github/
        └── workflows/
            └── github-activity.yml

Folder `.github` harus ikut. Jangan hapus folder `.git`.

    git status
    git add README.md SETUP.md assets scripts .github
    git commit -m "feat: redesign GitHub profile with Blaugrana theme"
    git push

Buka https://github.com/Brahmana01 untuk melihat profil.

## 3. Aktifkan grafik statistik

1. Buka https://github.com/Brahmana01/Brahmana01/actions
2. Pilih **Refresh Blaugrana Activity**.
3. Pilih **Run workflow** pada branch default (biasanya main).
4. Tunggu sampai workflow selesai dan refresh halaman profile.
   Workflow juga dijadwalkan sekali sehari (02:21 UTC / 09:21 WIB; GitHub dapat menjadwalkannya sedikit lebih lambat).

Workflow memakai `GITHUB_TOKEN` otomatis, dengan izin minimal `contents: write`. Tidak perlu memasukkan personal access token, API key, atau password. Tidak ada langkah instalasi Python dependency.

Jika workflow tidak dapat menulis hasil:
- Pastikan GitHub Actions diizinkan pada repository profil. Periksa repository **Settings → Actions → General**.
- Buka log workflow untuk melihat pesan kesalahan. Jika branch protection/rules melarang push dari Actions, jangan nonaktifkan perlindungan tanpa memahami dampaknya; workflow perlu penyesuaian untuk aturan repository tersebut.
- Jika GitHub GraphQL tidak memberi akses ke data yang dibutuhkan atau workflow gagal, gambar placeholder/hasil terakhir tetap tampil.

Statistik hanya menggunakan data kalender kontribusi yang tersedia bagi token GitHub dan jumlah public repository milik akun. Gambar awal adalah placeholder, bukan angka karangan. Workflow belum dijalankan pada repository asli; hasil aktual perlu diperiksa setelah push pertama. Beberapa browser/proxy dapat menampilkan animasi SVG sebagai gambar statis.

## 4. Kustomisasi

- Teks, proyek, tautan: `README.md`.
- Banner: `assets/banner.svg`.
- Teknologi: `assets/starting-xi.svg`.
- Gambar hobi: `assets/beyond.svg`.
- Warna statistik dan animasi: `scripts/generate_activity.py`.
- LinkedIn belum ditambahkan karena URL belum dikonfirmasi. Tambahkan hanya jika sudah benar.
- Link Employee Attendance Management System belum ditambahkan karena URL belum dikonfirmasi.
- Ilustrasi anime, kaos nomor 10 dan kartu proyek adalah desain original, bukan artwork resmi anime/klub, screenshot proyek, atau logo resmi.
- Profil ini sengaja tidak mencantumkan nomor telepon, alamat, maupun ID pribadi. Repository publik bisa dilihat siapa saja.

## 5. Pin repository

Pada profil GitHub, gunakan **Customize your pins** untuk menampilkan repository TOBA, JAGA, jaga-web dan repo proyek lain yang relevan. Pilih repository proyek yang dapat dibagikan secara publik.

Dokumentasi GitHub: https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme
