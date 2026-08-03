# Telegram Backup - Desktop Application

Aplikasi desktop open-source untuk backup dan manajemen file via Telegram menggunakan Telegram Client API (Telethon).

## 🚀 Fitur Utama

- **Login Telegram**: Login dengan nomor HP, OTP, dan dukungan 2FA
- **File Manager**: Tampilan table view seperti Windows Explorer
- **Upload/Download**: Queue system dengan progress bar, pause/resume/cancel
- **Virtual Folder**: Sistem folder virtual menggunakan SQLite
- **Sync**: Sinkronisasi otomatis dengan Saved Messages Telegram
- **Preview**: Image, Video, PDF, Text viewer tanpa download
- **Search**: Realtime search dengan filter
- **Drag & Drop**: Drag file dari/ke Windows Explorer
- **Activity Log**: Log realtime semua aktivitas
- **Toast Notification**: Notifikasi popup untuk event penting
- **Auto Reconnect**: Reconnect otomatis jika koneksi terputus
- **Dark/Light Theme**: Toggle tema gelap/terang
- **Portable**: Single EXE file, tidak perlu install

## 📋 Prerequisites

- Python 3.11+
- Telegram API ID dan Hash (dari my.telegram.org)

## 🛠️ Instalasi

### Development

```bash
# Clone repository
git clone https://github.com/yourusername/telegram-backup.git
cd telegram-backup

# Install dependencies
pip install -r requirements.txt

# Run aplikasi
python src/main.py
```

### Build Portable EXE

```bash
# Install PyInstaller
pip install pyinstaller

# Build EXE
pyinstaller build.spec
```

File EXE akan dihasilkan di folder `dist/`.

## 📖 Cara Menggunakan

1. **Pertama kali menjalankan**: Masukkan API ID dan API Hash dari my.telegram.org
2. **Login**: Masukkan nomor HP Telegram Anda, verifikasi OTP
3. **Upload**: Drag & drop file atau klik tombol upload
4. **Download**: Klik kanan pada file → Download
5. **Virtual Folder**: Buat folder virtual untuk organize file
6. **Settings**: Atur download folder, theme, dan preferensi lainnya

## 🏗️ Struktur Project

```
telegram-backup/
├── src/
│   ├── main.py              # Entry point aplikasi
│   ├── ui/                  # UI components
│   │   ├── main_window.py   # Main window
│   │   ├── login_dialog.py  # Login dialog
│   │   ├── file_manager.py  # File manager table
│   │   ├── preview_panel.py # Preview panel
│   │   ├── settings_dialog.py # Settings dialog
│   │   └── activity_log.py  # Activity log panel
│   ├── core/                # Core logic
│   │   ├── telegram_client.py # Telegram client wrapper
│   │   ├── upload_manager.py  # Upload queue manager
│   │   ├── download_manager.py # Download queue manager
│   │   ├── sync_manager.py    # Sync manager
│   │   └── reconnect_handler.py # Auto reconnect handler
│   ├── database/            # Database models & operations
│   │   ├── models.py        # SQLAlchemy models
│   │   ├── virtual_folder.py # Virtual folder operations
│   │   └── activity_log_db.py # Activity log database
│   ├── utils/               # Utility functions
│   │   ├── file_utils.py    # File utilities
│   │   ├── config.py        # Configuration management
│   │   └── notifications.py # Toast notifications
│   └── assets/              # Assets (icons, themes)
│       ├── icons/
│       └── themes/
├── tests/                   # Unit tests
├── requirements.txt         # Python dependencies
├── build.spec               # PyInstaller spec file
├── README.md
├── CONTRIBUTING.md
└── LICENSE
```

## 🔧 Konfigurasi

File konfigurasi disimpan di `config.json` (di folder yang sama dengan EXE untuk portable mode).

```json
{
  "api_id": "",
  "api_hash": "",
  "theme": "dark",
  "language": "id",
  "download_folder": "",
  "auto_login": true,
  "max_retry": 10,
  "chunk_size": 524288
}
```

## 📝 License

MIT License - lihat [LICENSE](LICENSE) untuk detail.

## 🤝 Contributing

Silakan baca [CONTRIBUTING.md](CONTRIBUTING.md) untuk panduan kontribusi.

## ⚠️ Disclaimer

Aplikasi ini menggunakan Telegram Client API. Pastikan Anda:
- Mematuhi Terms of Service Telegram
- Tidak menyalahgunakan aplikasi untuk spam atau aktivitas ilegal
- Bertanggung jawab atas file yang Anda upload/download

## 📞 Support

Untuk bug report atau feature request, silakan buat issue di GitHub repository.
