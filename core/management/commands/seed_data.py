"""
Management command to seed the database with dummy data for testing.
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth.models import User
from datetime import datetime, timedelta
from decimal import Decimal
import random


class Command(BaseCommand):
    help = 'Seed the database with dummy data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database with dummy data...')
        
        # Create superuser if not exists
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@gerejaku.or.id', 'admin123')
            self.stdout.write(self.style.SUCCESS('Created admin user: admin / admin123'))
        
        # Create regular user if not exists
        if not User.objects.filter(username='operator').exists():
            User.objects.create_user('operator', 'operator@gerejaku.or.id', 'operator123')
            self.stdout.write(self.style.SUCCESS('Created operator user: operator / operator123'))
        
        # Seed Jemaat
        self.seed_jemaat()
        
        # Seed Pengumuman categories
        self.seed_kategori_pengumuman()
        
        # Seed Jadwal Ibadah
        self.seed_jadwal_ibadah()
        
        # Seed Events
        self.seed_events()
        
        # Seed Pengumuman Gereja
        self.seed_pengumuman_gereja()
        
        # Seed Inventaris categories
        self.seed_kategori_inventaris()
        
        # Seed Inventaris
        self.seed_inventaris()
        
        # Seed Keuangan categories
        self.seed_kategori_keuangan()
        
        # Seed Laporan Keuangan
        self.seed_laporan_keuangan()
        
        # Seed Kas
        self.seed_kas()
        
        self.stdout.write(self.style.SUCCESS('Database seeding completed!'))
    
    def seed_jemaat(self):
        from Jemaat.models import Jemaat
        
        if Jemaat.objects.exists():
            self.stdout.write('Jemaat data already exists, skipping...')
            return
        
        # Sample names
        first_names = ['Andi', 'Budi', 'Citra', 'Dewi', 'Eko', 'Fitri', 'Gunawan', 'Hadi', 'Indra', 'Joko',
                      'Kartika', 'Lina', 'Made', 'Nina', 'Putu', 'Rina', 'Siti', 'Tika', 'Wahyu', 'Yanti']
        last_names = ['Santoso', 'Wijaya', 'Kusuma', 'Pratama', 'Saputra', 'Wibowo', 'Susanto', 'Nugroho', 
                     'Utomo', 'Hidayat', 'Rahman', 'Fauzi', 'Irawan', 'Hermawan', 'Sulaiman']
        
        komisi_list = ['semua', 'sekolah_minggu', 'pemuda_remaja', 'wanita', 'pria']
        status_list = ['aktif', 'aktif', 'aktif', 'nonaktif']  # More actives
        baptis_list = ['sudah', 'belum']
        gender_list = ['L', 'P']
        
        for i in range(25):
            first = random.choice(first_names)
            last = random.choice(last_names)
            nama = f"{first} {last}"
            
            # Generate unique NIK
            nik = f"{random.randint(10, 99)}{random.randint(10, 99)}{random.randint(10, 99)}{random.randint(10, 99)}{random.randint(10, 99)}{random.randint(10, 99)}{random.randint(10, 99)}{random.randint(10, 99)}"
            
            # Random date of birth (between 1950 and 2015)
            start_date = datetime(1950, 1, 1)
            end_date = datetime(2015, 12, 31)
            random_date = start_date + timedelta(days=random.randint(0, (end_date - start_date).days))
            
            Jemaat.objects.create(
                nama_lengkap=nama,
                jenis_kelamin=random.choice(gender_list),
                tanggal_lahir=random_date.date(),
                tempat_lahir=random.choice(['Jakarta', 'Surabaya', 'Bandung', 'Medan', 'Makassar', 'Balikpapan', 'Samarinda', 'Pontianak']),
                nik=nik,
                status_baptis=random.choice(baptis_list),
                komisi=random.choice(komisi_list),
                telepon=f"08{random.randint(1, 9)}{random.randint(10000000, 99999999)}",
                email=f"{first.lower()}.{last.lower()}{i}@email.com",
                alamat=f"Jl. Example No. {random.randint(1, 100)}",
                kota=random.choice(['Jakarta', 'Surabaya', 'Bandung', 'Medan', 'Makassar', 'Balikpapan']),
                kode_pos=f"{random.randint(10000, 99999)}",
                tanggal_bergabung=datetime.now().date() - timedelta(days=random.randint(30, 3650)),
                status=random.choice(status_list),
                catatan=f"Catatan untuk {nama}"
            )
        
        self.stdout.write(self.style.SUCCESS('Created 25 Jemaat records'))
    
    def seed_kategori_pengumuman(self):
        from Pengumuman.models import KategoriPengumuman
        
        if KategoriPengumuman.objects.exists():
            self.stdout.write('KategoriPengumuman already exists, skipping...')
            return
        
        categories = [
            {'nama': 'Ibadah', 'slug': 'ibadah', 'deskripsi': 'Pengumuman terkait Ibadah', 'warna': 'primary'},
            {'nama': 'Event', 'slug': 'event', 'deskripsi': 'Pengumuman Event Gereja', 'warna': 'success'},
            {'nama': 'Sosial', 'slug': 'sosial', 'deskripsi': 'Pengumuman Kegiatan Sosial', 'warna': 'info'},
            {'nama': 'Umum', 'slug': 'umum', 'deskripsi': 'Pengumuman Umum', 'warna': 'secondary'},
            {'nama': 'Penting', 'slug': 'penting', 'deskripsi': 'Pengumuman Penting', 'warna': 'danger'},
        ]
        
        for cat in categories:
            KategoriPengumuman.objects.create(**cat)
        
        self.stdout.write(self.style.SUCCESS('Created %d Kategori Pengumuman' % len(categories)))
    
    def seed_jadwal_ibadah(self):
        from Pengumuman.models import JadwalIbadah
        
        if JadwalIbadah.objects.exists():
            self.stdout.write('Jadwal Ibadah already exists, skipping...')
            return
        
        # Ibadah Rutin
        rutin_schedules = [
            {'nama_ibadah': 'Ibadah Raya I', 'hari': 'minggu', 'jam_mulai': '07:00', 'jam_selesai': '09:00', 'pemimpin': 'Pdt. Johannes'},
            {'nama_ibadah': 'Ibadah Raya II', 'hari': 'minggu', 'jam_mulai': '10:00', 'jam_selesai': '12:00', 'pemimpin': 'Pdt. Markus'},
            {'nama_ibadah': 'Ibadah Raya III', 'hari': 'minggu', 'jam_mulai': '17:00', 'jam_selesai': '19:00', 'pemimpin': 'Pdt. Lukas'},
            {'nama_ibadah': 'Ibadah Pemuda', 'hari': 'sabtu', 'jam_mulai': '19:00', 'jam_selesai': '21:00', 'pemimpin': 'Pdm. Steven'},
            {'nama_ibadah': 'Ibadah Doa', 'hari': 'rabu', 'jam_mulai': '18:00', 'jam_selesai': '19:30', 'pemimpin': 'Pdt. Johannes'},
            {'nama_ibadah': 'Ibadah Kaum Wanita', 'hari': 'jumat', 'jam_mulai': '10:00', 'jam_selesai': '11:30', 'pemimpin': 'Ibu Maria'},
        ]
        
        for sched in rutin_schedules:
            JadwalIbadah.objects.create(
                jenis_ibadah='rutin',
                nama_ibadah=sched['nama_ibadah'],
                hari=sched['hari'],
                jam_mulai=datetime.strptime(sched['jam_mulai'], '%H:%M').time(),
                jam_selesai=datetime.strptime(sched['jam_selesai'], '%H:%M').time(),
                pemimpin=sched['pemimpin'],
                lokasi='Gedung Gereja Utama',
                deskripsi='Jadwal {} setiap {}'.format(sched['nama_ibadah'], sched['hari']),
                is_active=True
            )
        
        # Ibadah Khusus
        khusus_schedules = [
            {'jenis_khusus': 'ultah', 'tanggal_jam': datetime.now() + timedelta(days=7), 'undang_oleh': 'Jemaat'},
            {'jenis_khusus': 'syukuran', 'tanggal_jam': datetime.now() + timedelta(days=14), 'undang_oleh': 'Keluarga Santos'},
            {'jenis_khusus': 'pernikahan', 'tanggal_jam': datetime.now() + timedelta(days=21), 'undang_oleh': 'Budi & Ani'},
        ]
        
        for sched in khusus_schedules:
            JadwalIbadah.objects.create(
                jenis_ibadah='khusus',
                jenis_khusus=sched['jenis_khusus'],
                tanggal_jam=sched['tanggal_jam'],
                undang_oleh=sched['undang_oleh'],
                lokasi='Gedung Gereja Utama',
                deskripsi='Ibadah {}'.format(sched['jenis_khusus'].replace('_', ' ').title()),
                is_active=True
            )
        
        self.stdout.write(self.style.SUCCESS('Created %d Jadwal Ibadah' % (len(rutin_schedules) + len(khusus_schedules))))
    
    def seed_events(self):
        from Pengumuman.models import Event
        
        if Event.objects.exists():
            self.stdout.write('Event already exists, skipping...')
            return
        
        events = [
            {'nama_acara': 'Youth Camp 2024', 'tanggal_acara': datetime.now().date() + timedelta(days=30), 
             'waktu_mulai': '08:00', 'lokasi': 'Camp Ground', 'deskripsi': 'Kemah Pemuda se-Kabupaten',
             'prioritas': 'tinggi', 'status': 'akan_datang'},
            {'nama_acara': 'Bakti Sosial', 'tanggal_acara': datetime.now().date() + timedelta(days=15),
             'waktu_mulai': '07:00', 'lokasi': 'Desa Tertinggal', 'deskripsi': 'Bakti sosial ke desa tetangga',
             'prioritas': 'normal', 'status': 'akan_datang'},
            {'nama_acara': 'Natal Bersama', 'tanggal_acara': datetime(2024, 12, 25).date(),
             'waktu_mulai': '19:00', 'lokasi': 'Gedung Gereja', 'deskripsi': 'Perayaan Natal Bersama',
             'prioritas': 'tinggi', 'status': 'akan_datang'},
            {'nama_acara': 'Seminar Parenting', 'tanggal_acara': datetime.now().date() + timedelta(days=45),
             'waktu_mulai': '09:00', 'lokasi': 'Aula Gereja', 'deskripsi': 'Seminar untuk orang tua',
             'prioritas': 'normal', 'status': 'akan_datang'},
            {'nama_acara': 'Pasar Minggu', 'tanggal_acara': datetime.now().date() + timedelta(days=7),
             'waktu_mulai': '06:00', 'lokasi': 'Halaman Gereja', 'deskripsi': 'Pasar Minggu kreativitas jemaat',
             'prioritas': 'rendah', 'status': 'akan_datang'},
        ]
        
        for event in events:
            Event.objects.create(
                nama_acara=event['nama_acara'],
                tanggal_acara=event['tanggal_acara'],
                waktu_mulai=datetime.strptime(event['waktu_mulai'], '%H:%M').time(),
                lokasi=event['lokasi'],
                deskripsi=event['deskripsi'],
                prioritas=event['prioritas'],
                status=event['status'],
                is_active=True
            )
        
        self.stdout.write(self.style.SUCCESS('Created %d Events' % len(events)))
    
    def seed_pengumuman_gereja(self):
        from Pengumuman.models import PengumumanGereja
        
        if PengumumanGereja.objects.exists():
            self.stdout.write('PengumumanGereja already exists, skipping...')
            return
        
        pengumumans = [
            {'judul': 'Jadwal Utama Ibadah Bulan Ini', 'deskripsi': ' Berikut jadwal lengkap ibadah bulan ini. Mohon dipahami dan hadir tepat waktu.',
             'tanggal_mulai': datetime.now(), 'tanggal_selesai': datetime.now() + timedelta(days=30),
             'prioritas': 'tinggi', 'status': 'published'},
            {'judul': 'Pemberitahuan Pemeliharaan Gedung', 'deskripsi': 'Gedung gereja akan undergoing pemeliharaan tanggal 15-20. Ibadah dialihkan ke aula.',
             'tanggal_mulai': datetime.now() + timedelta(days=5), 'tanggal_selesai': datetime.now() + timedelta(days=10),
             'prioritas': 'normal', 'status': 'published'},
            {'judul': 'Lowongan Volunteer', 'deskripsi': 'Gereja membuka lowongan volunteer untuk tim teknis dan multimedia. Daftar di kantor gereja.',
             'tanggal_mulai': datetime.now() - timedelta(days=3), 'tanggal_selesai': datetime.now() + timedelta(days=25),
             'prioritas': 'normal', 'status': 'published'},
            {'judul': 'Pengumpulan Zakat Fitrah', 'deskripsi': 'Zakat fitrah dapat menyerahkan ke bendahara atau lewat transfer.',
             'tanggal_mulai': datetime.now() + timedelta(days=10), 'tanggal_selesai': datetime.now() + timedelta(days=15),
             'prioritas': 'tinggi', 'status': 'draft'},
        ]
        
        for p in pengumumans:
            PengumumanGereja.objects.create(**p)
        
        self.stdout.write(self.style.SUCCESS('Created %d Pengumuman Gereja' % len(pengumumans)))
    
    def seed_kategori_inventaris(self):
        from Inventaris.models import KategoriInventaris
        
        if KategoriInventaris.objects.exists():
            self.stdout.write('KategoriInventaris already exists, skipping...')
            return
        
        categories = [
            {'nama': 'Alat Musik', 'slug': 'alat-musik', 'catatan': 'Alat musik gereja'},
            {'nama': 'Furniture', 'slug': 'furniture', 'catatan': 'Meja, kursi, lemari'},
            {'nama': 'Electronics', 'slug': 'electronics', 'catatan': 'TV, Sound System, Proyektor'},
            {'nama': 'Alat Kebersihan', 'slug': 'alat-kebersihan', 'catatan': 'Alat kebersihan gedung'},
            {'nama': 'Perlengkapan Ibadah', 'slug': 'perlengkapan-ibadah', 'catatan': 'Alat tulis, buku panduan'},
            {'nama': 'Transportasi', 'slug': 'transportasi', 'catatan': 'Kendaraan gereja'},
        ]
        
        for cat in categories:
            KategoriInventaris.objects.create(**cat)
        
        self.stdout.write(self.style.SUCCESS('Created %d Kategori Inventaris' % len(categories)))
    
    def seed_inventaris(self):
        from Inventaris.models import Inventaris, KategoriInventaris
        
        if Inventaris.objects.exists():
            self.stdout.write('Inventaris already exists, skipping...')
            return
        
        items = [
            {'nama_barang': 'Gitar Listrik', 'kategori': 'alat-musik', 'jumlah': 2, 'satuan': 'unit', 'kondisi': 'baik', 
             'nilai': Decimal('2500000'), 'catatan': 'Digunakan untuk worship band'},
            {'nama_barang': 'Keyboard Yamaha', 'kategori': 'alat-musik', 'jumlah': 1, 'satuan': 'unit', 'kondisi': 'baik',
             'nilai': Decimal('5000000'), 'catatan': 'Keyboard profesional'},
            {'nama_barang': 'Sound System', 'kategori': 'electronics', 'jumlah': 1, 'satuan': 'set', 'kondisi': 'baik',
             'nilai': Decimal('15000000'), 'catatan': 'Sistem audio lengkap'},
            {'nama_barang': 'Proyektor', 'kategori': 'electronics', 'jumlah': 2, 'satuan': 'unit', 'kondisi': 'baik',
             'nilai': Decimal('8000000'), 'catatan': 'Untuk presentasi'},
            {'nama_barang': 'Meja Ibadah', 'kategori': 'furniture', 'jumlah': 10, 'satuan': 'unit', 'kondisi': 'baik',
             'nilai': Decimal('500000'), 'catatan': 'Meja kayu jati'},
            {'nama_barang': 'Kursi Tamu', 'kategori': 'furniture', 'jumlah': 50, 'satuan': 'unit', 'kondisi': 'baik',
             'nilai': Decimal('250000'), 'catatan': 'Kursi untuk auditorium'},
            {'nama_barang': 'TV LED 50 inch', 'kategori': 'electronics', 'jumlah': 1, 'satuan': 'unit', 'kondisi': 'baik',
             'nilai': Decimal('6000000'), 'catatan': 'Untuk display informasi'},
            {'nama_barang': 'Vacuum Cleaner', 'kategori': 'alat-kebersihan', 'jumlah': 2, 'satuan': 'unit', 'kondisi': 'baik',
             'nilai': Decimal('1500000'), 'catatan': 'Alat kebersihan'},
            {'nama_barang': 'Alkitab', 'kategori': 'perlengkapan-ibadah', 'jumlah': 100, 'satuan': 'buah', 'kondisi': 'baik',
             'nilai': Decimal('75000'), 'catatan': 'Alkitab untuk jemaat'},
            {'nama_barang': 'LCD Proyektor', 'kategori': 'electronics', 'jumlah': 1, 'satuan': 'unit', 'kondisi': 'rusak_ringan',
             'nilai': Decimal('7000000'), 'catatan': 'Butuh perbaikan'},
        ]
        
        for item in items:
            kategori = KategoriInventaris.objects.get(slug=item.pop('kategori'))
            item['kategori'] = kategori
            Inventaris.objects.create(**item)
        
        self.stdout.write(self.style.SUCCESS('Created %d Inventaris items' % len(items)))
    
    def seed_kategori_keuangan(self):
        from Keuangan.models import KategoriKeuangan
        
        if KategoriKeuangan.objects.exists():
            self.stdout.write('KategoriKeuangan already exists, skipping...')
            return
        
        categories = [
            {'nama': 'Persepuluhan', 'slug': 'persepuluhan', 'jenis': 'pemasukan', 'deskripsi': 'Persepuluhan dari jemaat'},
            {'nama': 'Kolekte', 'slug': 'kolekte', 'jenis': 'pemasukan', 'deskripsi': 'Kolekte ibadah minggu'},
            {'nama': 'Donasi', 'slug': 'donasi', 'jenis': 'pemasukan', 'deskripsi': 'Donasi dari donatur'},
            {'nama': 'Bantuan Pemerintah', 'slug': 'bantuan-pemerintah', 'jenis': 'pemasukan', 'deskripsi': 'Bantuan dari pemerintah'},
            {'nama': 'Gaji Pendeta', 'slug': 'gaji-pendeta', 'jenis': 'pengeluaran', 'deskripsi': 'Pembayaran gaji pendeta'},
            {'nama': 'Pemeliharaan Gedung', 'slug': 'pemeliharaan-gedung', 'jenis': 'pengeluaran', 'deskripsi': 'Perawatan dan pemeliharaan'},
            {'nama': 'Listrik dan Air', 'slug': 'listrik-air', 'jenis': 'pengeluaran', 'deskripsi': 'Pembayaran utilitas'},
            {'nama': 'Operasional', 'slug': 'operasional', 'jenis': 'pengeluaran', 'deskripsi': 'Biaya operasional gereja'},
            {'nama': 'Diakonia', 'slug': 'diakonia', 'jenis': 'pengeluaran', 'deskripsi': 'Bantuan sosial'},
        ]
        
        for cat in categories:
            KategoriKeuangan.objects.create(**cat)
        
        self.stdout.write(self.style.SUCCESS('Created %d Kategori Keuangan' % len(categories)))
    
    def seed_laporan_keuangan(self):
        from Keuangan.models import LaporanKeuangan
        
        if LaporanKeuangan.objects.exists():
            self.stdout.write('LaporanKeuangan already exists, skipping...')
            return
        
        # Generate random transactions
        for i in range(30):
            # Random date in last 6 months
            days_ago = random.randint(0, 180)
            tanggal = datetime.now().date() - timedelta(days=days_ago)
            
            # 60% chance of income, 40% chance of expense
            is_income = random.random() < 0.6
            
            if is_income:
                jenis = 'pemasukan'
                kategori = random.choice(['persepuluhan', 'kolekte', 'donasi'])
                jumlah = Decimal(random.randint(100000, 5000000))
            else:
                jenis = 'pengeluaran'
                kategori = random.choice(['gaji_pendeta', 'pemeliharaan_gedung', 'listrik_air', 'operasional', 'diakonia'])
                jumlah = Decimal(random.randint(50000, 3000000))
            
            metode = random.choice(['tunai', 'transfer', 'qris'])
            
            LaporanKeuangan.objects.create(
                kode_transaksi='TRX-{}-{:04d}'.format(datetime.now().strftime('%Y%m%d'), i+1),
                tanggal=tanggal,
                jenis=jenis,
                nama_pihak='Pihak {}'.format(random.randint(1, 100)),
                jumlah=jumlah,
                kategori=kategori,
                metode_pembayaran=metode,
                catatan='Transaksi #{}'.format(i+1),
                status='confirmed'
            )
        
        self.stdout.write(self.style.SUCCESS('Created 30 Laporan Keuangan'))
    
    def seed_kas(self):
        from Keuangan.models import Kas
        
        if Kas.objects.exists():
            self.stdout.write('Kas already exists, skipping...')
            return
        
        kas_entries = [
            {'nama': 'Kas Utama', 'jenis': 'tunai', 'saldo_awal': Decimal('10000000'), 'saldo_sekarang': Decimal('15000000'),
             'deskripsi': 'Kas utama untuk operasional gereja'},
            {'nama': 'Bank BCA', 'jenis': 'bank', 'nama_bank': 'BCA', 'nomor_rekening': '1234567890',
             'saldo_awal': Decimal('50000000'), 'saldo_sekarang': Decimal('75000000'),
             'deskripsi': 'Rekening utama gereja'},
            {'nama': 'Bank Mandiri', 'jenis': 'bank', 'nama_bank': 'Mandiri', 'nomor_rekening': '0987654321',
             'saldo_awal': Decimal('25000000'), 'saldo_sekarang': Decimal('25000000'),
             'deskripsi': 'Rekening secondary'},
        ]
        
        for kas in kas_entries:
            Kas.objects.create(**kas)
        
        self.stdout.write(self.style.SUCCESS('Created %d Kas accounts' % len(kas_entries)))
