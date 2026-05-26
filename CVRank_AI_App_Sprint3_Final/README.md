# CVRank AI - Aplikasi Desktop Sprint 3 Final

CVRank AI Sprint 3 adalah versi final aplikasi desktop untuk menganalisis kesesuaian CV mahasiswa dengan deskripsi lowongan magang.

## Fitur Final

1. Upload CV PDF.
2. Input deskripsi lowongan magang.
3. Validasi file dan input lowongan.
4. Ekstraksi teks dari CV PDF.
5. Skor akhir gabungan dari similarity teks dan kecocokan skill.
6. Kategori hasil: Sangat Sesuai, Cukup Sesuai, Perlu Ditingkatkan, Kurang Sesuai.
7. Skill yang cocok.
8. Skill gap.
9. Rekomendasi perbaikan CV.
10. Riwayat analisis otomatis ke `history.csv`.
11. Tab riwayat analisis.
12. Export hasil analisis ke `.txt`.
13. Export riwayat ke `.csv`.
14. Reset input.
15. Panduan penggunaan dan skenario UAT di dalam aplikasi.

## Cara Menjalankan di Windows PowerShell

```powershell
cd CVRank_AI_App_Sprint3_Final
python -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python app.py
```

## Cara Membuat File EXE

```powershell
python -m pip install pyinstaller
python -m PyInstaller --onefile --windowed --name CVRankAI_Final app.py
```

Atau jalankan file:

```text
build_exe.bat
```

Hasil file aplikasi ada di:

```text
dist/CVRankAI_Final.exe
```

## Catatan

- Gunakan PDF yang teksnya bisa diseleksi.
- PDF hasil scan/foto belum didukung karena aplikasi belum menggunakan OCR.
- Hasil analisis adalah rekomendasi awal.
