# -*- mode: python ; coding: utf-8 -*-
import os
import sys

block_cipher = None

# Get current directory
current_dir = os.getcwd()

a = Analysis(
    ['run_app.py'],
    pathex=[current_dir],
    binaries=[],
    datas=[
        ('gerejaku', 'gerejaku'),
        ('core', 'core'),
        ('User', 'User'),
        ('Jemaat', 'Jemaat'),
        ('Inventaris', 'Inventaris'),
        ('Keuangan', 'Keuangan'),
        ('Pengumuman', 'Pengumuman'),
        ('templates', 'templates'),
    ],
    hiddenimports=[
        'django',
        'django.contrib.auth',
        'django.contrib.contenttypes',
        'django.contrib.sessions',
        'django.contrib.messages',
        'django.contrib.admin',
        'django.contrib.staticfiles',
        'django.contrib.humanize',
        'django.core.management',
        'django.template',
        'django.db',
        'PIL',
        'reportlab',
        'xlsxwriter',
        'openpyxl',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tests', '.pytest_cache', '__pycache__'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='GerejaKuAdmin',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)
