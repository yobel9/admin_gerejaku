# GerejaKu - Aplikasi Admin Gereja

## 1. Project Overview

### Project Name
GerejaKu - Sistem Manajemen Administrasi Gereja

### Project Type
Web Application (Django Backend + AdminLTE Frontend)

### Core Functionality
Aplikasi administrasi gereja berbasis web untuk mengelola data jemaat, pengumuman, inventaris, keuangan, dan user management dengan fitur CRUD lengkap serta export/import Excel dan Print/PDF.

### Target Users
- Administrator Gereja
- Bendahara
- Sekretaris
- Pengurus Gereja

---

## 2. Technology Stack

### Backend
- **Framework**: Django 4.2
- **Database**: SQLite3 (default)
- **Python**: 3.x

### Frontend
- **Template**: AdminLTE 3
- **CSS Framework**: Bootstrap 4
- **JavaScript**: jQuery, DataTables
- **Icons**: Font Awesome 5

### Libraries
- `openpyxl` - Export Excel
- `Pillow` - Image processing
- `django-crispy-forms` - Form rendering

---

## 3. Application Structure

### Project Directory
```
Django-GerejaKu/
├── gerejaku/              # Main Django project
│   ├── settings.py        # Project settings
│   ├── urls.py            # Main URL configuration
│   ├── wsgi.py
│   └── asgi.py
├── core/                  # Core app (Dashboard)
├── Jemaat/                # Jemaat/ Congregation management
├── Pengumuman/            # Announcements management
├── Inventaris/            # Inventory management
├── Keuangan/              # Finance management
├── User/                  # User management
├── templates/             # HTML templates
├── static/                # Static files
├── media/                 # Uploaded files
└── manage.py
```

---

## 4. Database Models

### 4.1 Jemaat (Congregation)
| Field | Type | Description |
|-------|------|-------------|
| id | AutoField | Primary Key |
| nama_lengkap | CharField(200) | Full name |
| jenis_kelamin | CharField(1) | L/P (Male/Female) |
| tanggal_lahir | DateField | Date of birth |
| tempat_lahir | CharField(100) | Place of birth |
| nik | CharField(16) | ID Number (Unique) |
| status_baptis | CharField(10) | Sudah/Belum |
| komisi | CharField(20) | Comissão |
| telepon | CharField(15) | Phone number |
| email | EmailField | Email address |
| alamat | TextField | Address |
| kota | CharField(100) | City |
| kode_pos | CharField(10) | Postal code |
| tanggal_bergabung | DateField | Join date |
| status | CharField(20) | Status (Aktif/Nonaktif/Meninggal/Pindah) |
| catatan | TextField | Notes |
| created_at | DateTimeField | Created timestamp |
| updated_at | DateTimeField | Updated timestamp |

**KOMISI_CHOICES:**
- semua (Semua)
- sekolah_minggu (Sekolah Minggu)
- pemuda_remaja (Pemuda Remaja)
- wanita (Wanita)
- pria (Pria)

### 4.2 Pengumuman (Announcements)

#### KategoriPengumuman
| Field | Type |
|-------|------|
| id | AutoField |
| nama | CharField(100) |
| slug | SlugField |
| deskripsi | TextField |
| warna | CharField(20) |

#### Pengumuman (Generic)
| Field | Type |
|-------|------|
| id | AutoField |
| judul | CharField(200) |
| slug | SlugField |
| jenis | CharField(20) |
| kategori | ForeignKey |
| deskripsi | TextField |
| tanggal_mulai | DateTimeField |
| tanggal_selesai | DateTimeField |
| lokasi | CharField(200) |
| status | CharField(20) |
| is_featured | BooleanField |
| file_lampiran | FileField |
| created_at | DateTimeField |

#### JadwalIbadah (Worship Schedule)
| Field | Type |
|-------|------|
| id | AutoField |
| jenis_ibadah | CharField(10) |
| nama_ibadah | CharField(100) |
| hari | CharField(10) |
| jam_mulai | TimeField |
| jam_selesai | TimeField |
| pemimpin | CharField(200) |
| jenis_khusus | CharField(20) |
| tanggal | DateField |
| tanggal_jam | DateTimeField |
| undang_oleh | CharField(200) |
| lokasi | CharField(200) |
| deskripsi | TextField |
| is_active | BooleanField |

#### Event
| Field | Type |
|-------|------|
| id | AutoField |
| nama_acara | CharField(200) |
| tanggal_acara | DateField |
| waktu_mulai | TimeField |
| lokasi | CharField(200) |
| deskripsi | TextField |
| prioritas | CharField(20) |
| status | CharField(30) |
| is_active | BooleanField |

#### PengumumanGereja (Church Announcement)
| Field | Type |
|-------|------|
| id | AutoField |
| judul | CharField(200) |
| deskripsi | TextField |
| tanggal_mulai | DateTimeField |
| tanggal_selesai | DateTimeField |
| prioritas | CharField(20) |
| status | CharField(20) |
| is_active | BooleanField |
| file_lampiran | FileField |

### 4.3 Inventaris (Inventory)

#### KategoriInventaris
| Field | Type |
|-------|------|
| id | AutoField |
| nama | CharField(100) |
| slug | SlugField |
| catatan | TextField |

#### Inventaris
| Field | Type |
|-------|------|
| id | AutoField |
| nama_barang | CharField(200) |
| kategori | ForeignKey |
| jumlah | PositiveIntegerField |
| satuan | CharField(20) |
| kondisi | CharField(20) |
| tanggal_perolehan | DateField |
| nilai | DecimalField |
| catatan | TextField |
| foto | ImageField |

#### PeminjamanInventaris
| Field | Type |
|-------|------|
| id | AutoField |
| inventaris | ForeignKey |
| peminjam | CharField(200) |
| tanggal_pinjam | DateTimeField |
| tanggal_kembali_rencana | DateField |
| tanggal_kembali_aktual | DateField |
| jumlah | PositiveIntegerField |
| tujuan | TextField |
| status | CharField(20) |

### 4.4 Keuangan (Finance)

#### KategoriKeuangan
| Field | Type |
|-------|------|
| id | AutoField |
| nama | CharField(100) |
| slug | SlugField |
| jenis | CharField(20) |
| deskripsi | TextField |

#### LaporanKeuangan
| Field | Type |
|-------|------|
| id | AutoField |
| kode_transaksi | CharField(50) |
| tanggal | DateField |
| jenis | CharField(20) |
| nama_pihak | CharField(200) |
| jumlah | DecimalField |
| kategori | CharField(20) |
| metode_pembayaran | CharField(20) |
| catatan | TextField |
| status | CharField(20) |
| file_bukti | FileField |
| recorded_by | ForeignKey(User) |

#### Kas
| Field | Type |
|-------|------|
| id | AutoField |
| nama | CharField(100) |
| jenis | CharField(20) |
| nama_bank | CharField(100) |
| nomor_rekening | CharField(50) |
| saldo_awal | DecimalField |
| saldo_sekarang | DecimalField |
| is_active | BooleanField |

#### Anggaran
| Field | Type |
|-------|------|
| id | AutoField |
| tahun | PositiveIntegerField |
| kategori | ForeignKey |
| jumlah_anggaran | DecimalField |
| deskripsi | TextField |
| is_active | BooleanField |

### 4.5 User

#### Profile
| Field | Type |
|-------|------|
| id | AutoField |
| user | OneToOneField(User) |
| role | CharField(20) |
| nip | CharField(20) |
| telepon | CharField(15) |
| alamat | TextField |
| foto | ImageField |
| is_active | BooleanField |

#### UserActivity
| Field | Type |
|-------|------|
| id | AutoField |
| user | ForeignKey(User) |
| activity | CharField(200) |
| description | TextField |
| ip_address | GenericIPAddressField |
| user_agent | TextField |

---

## 5. Menu Structure

### 5.1 Dashboard
- Quick Stats (Jemaat count, Pengumuman upcoming, etc.)
- Quick Action Buttons
- Upcoming Announcements
- Birthday Jemaat

### 5.2 Jemaat
- **List**: Data Jemaat with DataTables
- **Features**: 
  - CRUD Operations
  - Filter by komisi/status
  - Search
  - Import Excel
  - Export Excel/PDF
  - Print

### 5.3 Komisi
- Submenu:
  - Sekolah Minggu → Filter Jemaat by komisi
  - Pemuda Remaja → Filter Jemaat by komisi
  - Woman → Filter Jemaat by komisi
  - Pria → Filter Jemaat by komisi
- Redirects to Jemaat CRUD with filter

### 5.4 Pengumuman
- **Jadwal Ibadah**
  - CRUD Operations
  - Export Excel/PDF
  - Print
  
- **Event**
  - CRUD Operations
  - Filter by status/priority
  - Export Excel/PDF
  - Print
  
- **Pengumuman Gereja**
  - CRUD Operations
  - Filter by status/priority
  - Export Excel/PDF
  - Print

### 5.5 Inventaris
- List Inventaris
- CRUD Operations
- Filter by kategori/kondisi
- Export Excel/PDF
- Print

### 5.6 Laporan Keuangan
- List Laporan Keuangan
- CRUD Operations
- Summary Cards (Total Pemasukan/Pengeluaran/Saldo)
- Filter by jenis/tanggal/kategori
- Export Excel/PDF
- Print

### 5.7 Manajemen User
- List Users
- Create/Edit User
- Change Password
- User Profile Management

---

## 6. Features

### 6.1 CRUD Operations
- Create: Add new records with form validation
- Read: View list and detail pages
- Update: Edit existing records
- Delete: Remove records with confirmation (SweetAlert2)

### 6.2 DataTables
- Server-side processing
- Search functionality
- Sorting
- Pagination
- Column visibility

### 6.3 Export/Import

#### Excel Export
- All list pages support Excel export
- Uses openpyxl library
- Proper formatting with headers
- Filter-aware (respects current filters)

#### Excel Import
- Available in Jemaat module
- Download template first
- Validate data before import
- Show success/error feedback

#### PDF/Print
- Uses browser print functionality
- Print-optimized templates
- Church header/footer
- Date and page numbers

### 6.4 UI Features
- Toast notifications (SweetAlert2)
- Confirmation dialogs for delete
- Loading states
- Form validation
- Responsive design (AdminLTE)

---

## 7. Configuration

### Church Information (settings.py)
```python
CHURCH_NAME = 'Gereja Kebangunan Kalam Allah Indonesia'
CHURCH_LOCATION = 'Jemaat Dilang Puti'
CHURCH_ADDRESS = 'Kamp. Dilang Puti RT.001, Kec. Bentian Besar, Kab. Kutai Barat, Prov. Kalimantan Timur'
CHURCH_PHONE = '0812-3456-7890'
CHURCH_EMAIL = 'info@gerejaku.or.id'
```

### Database
- Default: SQLite3 (db.sqlite3)
- Can be changed to PostgreSQL/MySQL

### Media Files
- Storage: `media/` directory
- Organized by module (jemaat, inventaris, keuangan, etc.)

---

## 8. URL Routes

| URL | View | Description |
|-----|------|-------------|
| `/` | dashboard | Dashboard |
| `/jemaat/` | jemaat_list | Jemaat list |
| `/jemaat/create/` | jemaat_create | Add Jemaat |
| `/jemaat/<id>/edit/` | jemaat_edit | Edit Jemaat |
| `/jemaat/<id>/delete/` | jemaat_delete | Delete Jemaat |
| `/komisi/<slug>/` | komisi_list | List by commission |
| `/pengumuman/jadwal-ibadah/` | jadwal_ibadah_list | Jadwal Ibadah list |
| `/pengumuman/event/` | event_list | Event list |
| `/pengumuman/gereja/` | pengumuman_gereja_list | Pengumuman Gereja list |
| `/inventaris/` | inventaris_list | Inventaris list |
| `/keuangan/` | keuangan_list | Keuangan list |
| `/user/` | user_list | User management |
| `/user/profile/` | profile | User profile |

---

## 9. Authentication

- Login required for all pages
- Session-based authentication
- Role-based access (admin, bendahara, sekretaris, pengurus, user)
- Password change functionality

---

## 10. Running the Application

### Setup
```bash
# Install dependencies
pip install django openpyxl pillow django-crispy-forms

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run server
python manage.py runserver
```

### Access
- Admin Panel: `/admin/`
- Application: `http://localhost:8000/`

---

## 11. Project Status

✅ Completed Features:
- Dashboard with quick stats
- Jemaat CRUD with Import/Export Excel, PDF, Print
- Commission's submenu (filter-based)
- Pengumuman CRUD (Jadwal Ibadah, Event, Pengumuman Gereja)
- Inventaris CRUD
- Keuangan CRUD with summary cards
- User Management
- DataTables integration
- Toast notifications
- Responsive AdminLTE UI

---

## 12. License

Internal use only - Gereja Kebangunan Kalam Allah Indonesia
