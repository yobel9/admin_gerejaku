from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
import os

from core.views import dashboard, login_view, logout_view, pengaturan_gereja, backup_database, restore_database, download_backup, delete_backup, download_backup_and_refresh, backup_download_page
from Majelis.views import (
    struktur_list, struktur_create, struktur_edit, struktur_delete, struktur_detail,
    anggota_create, anggota_edit, anggota_delete, anggota_nonaktif, export_jabatan_pdf
)
from Jemaat.views import (
    jemaat_list, jemaat_create, jemaat_edit, jemaat_delete,
    export_excel as export_jemaat_excel, export_pdf as export_jemaat_pdf,
    import_excel, download_template
)
from Pengumuman.views import (
    pengumuman_list, pengumuman_create, pengumuman_edit, pengumuman_delete,
    jadwal_ibadah_list, jadwal_ibadah_create, jadwal_ibadah_edit, jadwal_ibadah_delete,
    jadwal_ibadah_detail,
    export_pengumuman_excel, export_pengumuman_pdf, export_jadwal_excel, export_jadwal_pdf,
    event_list, event_create, event_edit, event_delete, event_detail, export_event_excel, export_event_pdf, event_json,
    pengumuman_gereja_list, pengumuman_gereja_create, pengumuman_gereja_edit, pengumuman_gereja_delete,
    pengumuman_gereja_detail, export_pengumuman_gereja_excel, export_pengumuman_gereja_pdf, pengumuman_gereja_json
)
from Inventaris.views import (
    inventaris_list, inventaris_create, inventaris_edit, inventaris_delete,
    inventaris_detail, export_inventaris_excel, export_inventaris_pdf,
    kategori_inventaris_list, kategori_inventaris_create, kategori_inventaris_delete
)
from Keuangan.views import (
    keuangan_list, keuangan_create, keuangan_edit, keuangan_delete, keuangan_detail,
    export_keuangan_excel, export_keuangan_pdf
)
from User.views import (
    user_management, user_create, user_edit, user_delete,
    user_profile, change_password, user_activities
)

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # Authentication
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('password_change/', auth_views.PasswordChangeView.as_view(template_name='registration/password_change.html'), name='password_change'),
    path('password_change/done/', auth_views.PasswordChangeDoneView.as_view(template_name='registration/password_change_done.html'), name='password_change_done'),
    
    # Dashboard
    path('', dashboard, name='dashboard'),

    # Pengaturan Gereja
    path('pengaturan/', pengaturan_gereja, name='pengaturan_gereja'),
    path('pengaturan/backup/', backup_database, name='backup_database'),
    path('pengaturan/backup/download-page/<str:filename>/', backup_download_page, name='backup_download_page'),
    path('pengaturan/backup/download/<str:filename>/', download_backup_and_refresh, name='download_backup_and_refresh'),
    path('pengaturan/backup/list/<str:filename>/', download_backup, name='download_backup'),
    path('pengaturan/backup/delete/<str:filename>/', delete_backup, name='delete_backup'),
    path('pengaturan/restore/', restore_database, name='restore_database'),

    # Jemaat
    path('jemaat/', jemaat_list, name='jemaat_list'),
    path('jemaat/create/', jemaat_create, name='jemaat_create'),
    path('jemaat/edit/<int:pk>/', jemaat_edit, name='jemaat_edit'),
    path('jemaat/delete/<int:pk>/', jemaat_delete, name='jemaat_delete'),
    path('jemaat/export/excel/', export_jemaat_excel, name='export_jemaat_excel'),
    path('jemaat/export/pdf/', export_jemaat_pdf, name='export_jemaat_pdf'),
    path('jemaat/import/', import_excel, name='import_jemaat_excel'),
    path('jemaat/template/', download_template, name='download_jemaat_template'),
    
    # Pengumuman
    path('pengumuman/', pengumuman_list, name='pengumuman_list'),
    path('pengumuman/create/', pengumuman_create, name='pengumuman_create'),
    path('pengumuman/edit/<int:pk>/', pengumuman_edit, name='pengumuman_edit'),
    path('pengumuman/delete/<int:pk>/', pengumuman_delete, name='pengumuman_delete'),
    path('pengumuman/export/excel/', export_pengumuman_excel, name='export_pengumuman_excel'),
    path('pengumuman/export/pdf/', export_pengumuman_pdf, name='export_pengumuman_pdf'),
    
    # Jadwal Ibadah
    path('jadwal-ibadah/', jadwal_ibadah_list, name='jadwal_ibadah_list'),
    path('jadwal-ibadah/create/', jadwal_ibadah_create, name='jadwal_ibadah_create'),
    path('jadwal-ibadah/detail/<int:pk>/', jadwal_ibadah_detail, name='jadwal_ibadah_detail'),
    path('jadwal-ibadah/edit/<int:pk>/', jadwal_ibadah_edit, name='jadwal_ibadah_edit'),
    path('jadwal-ibadah/delete/<int:pk>/', jadwal_ibadah_delete, name='jadwal_ibadah_delete'),
    path('jadwal-ibadah/export/excel/', export_jadwal_excel, name='export_jadwal_excel'),
    path('jadwal-ibadah/export/pdf/', export_jadwal_pdf, name='export_jadwal_pdf'),
    
    # Event
    path('event/', event_list, name='event_list'),
    path('event/create/', event_create, name='event_create'),
    path('event/detail/<int:pk>/', event_detail, name='event_detail'),
    path('event/edit/<int:pk>/', event_edit, name='event_edit'),
    path('event/delete/<int:pk>/', event_delete, name='event_delete'),
    path('event/export/excel/', export_event_excel, name='export_event_excel'),
    path('event/export/pdf/', export_event_pdf, name='export_event_pdf'),
    path('event/json/<int:pk>/', event_json, name='event_json'),
    
    # Pengumuman Gereja
    path('pengumuman-gereja/', pengumuman_gereja_list, name='pengumuman_gereja_list'),
    path('pengumuman-gereja/create/', pengumuman_gereja_create, name='pengumuman_gereja_create'),
    path('pengumuman-gereja/detail/<int:pk>/', pengumuman_gereja_detail, name='pengumuman_gereja_detail'),
    path('pengumuman-gereja/edit/<int:pk>/', pengumuman_gereja_edit, name='pengumuman_gereja_edit'),
    path('pengumuman-gereja/delete/<int:pk>/', pengumuman_gereja_delete, name='pengumuman_gereja_delete'),
    path('pengumuman-gereja/export/excel/', export_pengumuman_gereja_excel, name='export_pengumuman_gereja_excel'),
    path('pengumuman-gereja/export/pdf/', export_pengumuman_gereja_pdf, name='export_pengumuman_gereja_pdf'),
    path('pengumuman-gereja/json/<int:pk>/', pengumuman_gereja_json, name='pengumuman_gereja_json'),
    
    # Inventaris
    path('inventaris/', inventaris_list, name='inventaris_list'),
    path('inventaris/create/', inventaris_create, name='inventaris_create'),
    path('inventaris/detail/<int:pk>/', inventaris_detail, name='inventaris_detail'),
    path('inventaris/edit/<int:pk>/', inventaris_edit, name='inventaris_edit'),
    path('inventaris/delete/<int:pk>/', inventaris_delete, name='inventaris_delete'),
    path('inventaris/export/excel/', export_inventaris_excel, name='export_inventaris_excel'),
    path('inventaris/export/pdf/', export_inventaris_pdf, name='export_inventaris_pdf'),
    
    # Kategori Inventaris
    path('kategori-inventaris/', kategori_inventaris_list, name='kategori_inventaris_list'),
    path('kategori-inventaris/create/', kategori_inventaris_create, name='kategori_inventaris_create'),
    path('kategori-inventaris/delete/<int:pk>/', kategori_inventaris_delete, name='kategori_inventaris_delete'),
    
    # Keuangan
    path('keuangan/', keuangan_list, name='keuangan_list'),
    path('keuangan/create/', keuangan_create, name='keuangan_create'),
    path('keuangan/detail/<int:pk>/', keuangan_detail, name='keuangan_detail'),
    path('keuangan/edit/<int:pk>/', keuangan_edit, name='keuangan_edit'),
    path('keuangan/delete/<int:pk>/', keuangan_delete, name='keuangan_delete'),
    path('keuangan/export/excel/', export_keuangan_excel, name='export_keuangan_excel'),
    path('keuangan/export/pdf/', export_keuangan_pdf, name='export_keuangan_pdf'),
    
    # User Management
    path('user-management/', user_management, name='user_management'),
    path('user-management/create/', user_create, name='user_create'),
    path('user-management/edit/<int:pk>/', user_edit, name='user_edit'),
    path('user-management/delete/<int:pk>/', user_delete, name='user_delete'),
    path('user-profile/', user_profile, name='user_profile'),
    path('change-password/', change_password, name='change_password'),
    path('user-activities/', user_activities, name='user_activities'),

    # Majelis / Struktur Gereja
    path('struktur/', struktur_list, name='struktur_list'),
    path('struktur/create/', struktur_create, name='struktur_create'),
    path('struktur/edit/<int:pk>/', struktur_edit, name='struktur_edit'),
    path('struktur/delete/<int:pk>/', struktur_delete, name='struktur_delete'),
    path('struktur/detail/<int:pk>/', struktur_detail, name='struktur_detail'),
    path('struktur/export/pdf/<int:pk>/', export_jabatan_pdf, name='export_jabatan_pdf'),
    path('struktur/<int:jabatan_pk>/anggota/create/', anggota_create, name='anggota_create'),
    path('anggota/edit/<int:pk>/', anggota_edit, name='anggota_edit'),
    path('anggota/delete/<int:pk>/', anggota_delete, name='anggota_delete'),
    path('anggota/nonaktif/<int:pk>/', anggota_nonaktif, name='anggota_nonaktif'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    
    # Serve backup files
    from django.urls import re_path
    from django.views.static import serve
    urlpatterns += [
        re_path(r'^backups/(?P<path>.*)$', serve, {
            'document_root': os.path.join(settings.BASE_DIR, 'backups'),
        }),
    ]
