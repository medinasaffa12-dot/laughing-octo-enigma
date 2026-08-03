# Contributing to Telegram Backup

Terima kasih atas minat Anda untuk berkontribusi! Berikut adalah panduan kontribusi.

## 📋 Code of Conduct

- Bersikap hormat dan inklusif
- Fokus pada perbaikan proyek
- Terima feedback dengan terbuka

## 🚀 Cara Berkontribusi

### 1. Fork & Clone

```bash
git clone https://github.com/yourusername/telegram-backup.git
cd telegram-backup
```

### 2. Buat Branch

```bash
git checkout -b feature/nama-fitur
# atau
git checkout -b fix/nama-bug
```

### 3. Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run aplikasi
python src/main.py

# Run tests
pytest tests/
```

### 4. Commit Changes

Gunakan commit message yang jelas:

```bash
git commit -m "feat: tambah fitur preview PDF"
git commit -m "fix: perbaiki bug upload file besar"
```

### 5. Push & Pull Request

```bash
git push origin feature/nama-fitur
```

Buat Pull Request di GitHub dengan deskripsi yang jelas.

## 📝 Style Guide

### Python

- Ikuti PEP 8
- Gunakan type hints
- Docstring untuk fungsi dan class
- Maximum line length: 100 karakter

### UI/UX

- Konsisten dengan tema dark/light
- Gunakan icon dari library yang sama
- Pastikan responsive

## 🧪 Testing

- Tulis unit test untuk fitur baru
- Pastikan semua test pass sebelum PR
- Coverage minimal 70%

## 📬 Issue Reporting

Saat melaporkan bug, sertakan:
- Deskripsi masalah
- Steps to reproduce
- Expected behavior
- Screenshots (jika perlu)
- Environment (OS, Python version)

## 💡 Feature Requests

Untuk request fitur baru:
- Jelaskan use case
- Benefit fitur tersebut
- Kemungkinan implementasi

## 🔍 Code Review

- Code akan direview oleh maintainer
- Perbaikan mungkin diminta sebelum merge
- Bersikap terbuka terhadap feedback

## 📞 Contact

Untuk pertanyaan, gunakan GitHub Discussions atau Issues.

Terima kasih telah berkontribusi! 🎉
