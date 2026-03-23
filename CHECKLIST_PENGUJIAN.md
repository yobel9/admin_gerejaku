# Checklist Pengujian Website GerejaKu

## 1. Autentikasi & Keamanan

### Login
- [ ] Login dengan username yang benar ✅
- [ ] Login dengan password yang salah (harus gagal) ✅
- [ ] Login dengan username yang tidak terdaftar (harus gagal) ✅
- [ ] Logout berhasil ✅

### Password
- [ ] Ganti password berhasil ✅
- [ ] Konfirmasi password change berhasil ✅

---

## 2. Dashboard

- [ ] Dashboard menampilkan statistik dengan benar ✅ (buat limit data yang ditampilkan pada box jadwa ibadah jadi 5/10 baris sisanya di scroll)
- [ ] Dashboard menampilkan data terbaru ✅
- [ ] Semua menu sidebar terlihat dan dapat diakses ✅

---

## 3. Manajemen Jemaat

### Daftar Jemaat
- [ ] Halaman list jemaat menampilkan semua data ✅
- [ ] Pagination berfungsi dengan benar ✅
- [ ] Fitur search berfungsi ✅
- [ ] Filter berdasarkan status (aktif/nonaktif) berfungsi ✅
- [ ] Filter berdasarkan jenis kelamin berfungsi ✅

### Tambah Jemaat
- [ ] Form tambah jemaat dapat diakses ✅
- [ ] Validasi form berfungsi (field wajib terisi) ✅
- [ ] Penyimpanan data berhasil ✅
- [ ] Redirect ke list setelah berhasil ✅

### Edit Jemaat
- [ ] Form edit dapat diakses dengan parameter yang benar ✅
- [ ] Data existing terisi di form ✅
- [ ] Perubahan tersimpan dengan benar ✅

### Hapus Jemaat
- [ ] Konfirmasi hapus muncul ✅
- [ ] Data terhapus dari database ✅

### Import/Export
- [ ] Download template Excel berfungsi ✅
- [ ] Import data dari Excel berhasil ✅
- [ ] Export ke Excel berfungsi ✅
- [ ] Export ke PDF berfungsi ✅

---

## 4. Pengumuman

### Pengumuman Umum
- [ ] List pengumuman menampilkan semua data 
- [ ] Tambah pengumuman baru berhasil
- [ ] Edit pengumuman berhasil
- [ ] Hapus pengumuman berhasil
- [ ] Export Excel berfungsi
- [ ] Export PDF berfungsi

### Jadwal Ibadah
- [ ] List jadwal ibadah menampilkan semua data
- [ ] Tambah jadwal rutin berhasil
- [ ] Tambah jadwal khusus berhasil
- [ ] Detail jadwal terlihat
- [ ] Edit jadwal berhasil
- [ ] Hapus jadwal berhasil
- [ ] Export Excel berfungsi
- [ ] Export PDF berfungsi

### Event
- [ ] List event menampilkan semua data
- [ ] Tambah event baru berhasil
- [ ] Detail event dapat diakses
- [ ] Edit event berhasil
- [ ] Hapus event berhasil
- [ ] Export Excel berfungsi
- [ ] Export PDF berfungsi

### Pengumuman Gereja
- [ ] List pengumuman gereja menampilkan semua data
- [ ] Tambah pengumuman gereja berhasil
- [ ] Detail pengumuman gereja dapat diakses
- [ ] Edit pengumuman gereja berhasil
- [ ] Hapus pengumuman gereja berhasil
- [ ] Export Excel berfungsi
- [ ] Export PDF berfungsi

---

## 5. Inventaris

### Kategori Inventaris
- [ ] List kategori menampilkan semua data
- [ ] Tambah kategori berhasil
- [ ] Hapus kategori berhasil

### Inventaris
- [ ] List inventaris menampilkan semua data
- [ ] Filter berdasarkan kategori berfungsi
- [ ] Filter berdasarkan kondisi berfungsi
- [ ] Tambah inventaris baru berhasil
- [ ] Detail inventaris dapat diakses
- [ ] Edit inventaris berhasil
- [ ] Hapus inventaris berhasil
- [ ] Export Excel berfungsi
- [ ] Export PDF berfungsi

### Peminjaman
- [ ] Form peminjaman dapat diakses
- [ ] Penyimpanan data peminjaman berhasil

---

## 6. Keuangan

### Kategori Keuangan
- [ ] List kategori menampilkan semua data
- [ ] Filter berdasarkan jenis (pemasukan/pengeluaran) berfungsi
- [ ] Tambah kategori berhasil
- [ ] Hapus kategori berhasil

### Laporan Keuangan
- [ ] List laporan keuangan menampilkan semua data
- [ ] Filter berdasarkan tanggal berfungsi
- [ ] Filter berdasarkan jenis (pemasukan/pengeluaran) berfungsi
- [ ] Tambah transaksi pemasukan berhasil
- [ ] Tambah transaksi pengeluaran berhasil
- [ ] Edit transaksi berhasil
- [ ] Hapus transaksi berhasil
- [ ] Upload bukti transaksi berhasil
- [ ] Export Excel berfungsi
- [ ] Export PDF berfungsi

### Kas
- [ ] List kas menampilkan semua data
- [ ] Tambah kas berhasil
- [ ] Edit kas berhasil

---

## 7. Manajemen User

### User List
- [ ] Halaman list user menampilkan semua data
- [ ] Filter berdasarkan role berfungsi
- [ ] Tambah user baru berhasil
- [ ] Edit user berhasil
- [ ] Hapus user berhasil

### User Profile
- [ ] View profile user dapat diakses
- [ ] Edit profile berhasil

### Aktivitas User
- [ ] Log aktivitas user terlihat

---

## 8. Admin Panel

- [ ] Akses ke /admin/ berhasil
- [ ] Login sebagai superuser berhasil
- [ ] CRUD semua model di admin berfungsi

---

## 9. UI/UX

### Layout
- [ ] Navigasi sidebar berfungsi
- [ ] Breadcrumb navigation berfungsi
- [ ] Responsive design berfungsi (mobile/desktop)

### Tables
- [ ] DataTables berfungsi (sort, search, pagination)
- [ ] Buttons export berfungsi

### Forms
- [ ] Form validation message muncul
- [ ] Loading state terlihat saat submit

### Notifications
- [ ] Toast notifications muncul setelah action

---

## 10. Kinerja

- [ ] Halaman load dalam waktu < 3 detik
- [ ] Tidak ada error di console browser
- [ ] Static files (CSS/JS) load dengan benar

---

## Catatan Pengujian

| No | Fitur | Status | Catatan |
|----|-------|--------|---------|
|    |       |        |         |
|    |       |        |         |
|    |       |        |         |

---

## Akun Testing

| Username | Password | Role |
|----------|----------|------|
| admin    | admin123 | Superuser |
| operator | operator123 | Operator |

---

## URL Penting

- Login: http://127.0.0.1:8000/login/
- Dashboard: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/
- Jemaat: http://127.0.0.1:8000/jemaat/
- Pengumuman: http://127.0.0.1:8000/pengumuman/
- Jadwal Ibadah: http://127.0.0.1:8000/jadwal-ibadah/
- Event: http://127.0.0.1:8000/event/
- Pengumuman Gereja: http://127.0.0.1:8000/pengumuman-gereja/
- Inventaris: http://127.0.0.1:8000/inventaris/
- Keuangan: http://127.0.0.1:8000/keuangan/
- User Management: http://127.0.0.1:8000/user-management/
