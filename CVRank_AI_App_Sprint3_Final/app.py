import csv, math, os, re, shutil
from collections import Counter
from datetime import datetime
from pathlib import Path
from tkinter import Tk, Frame, Label, Button, Text, END, filedialog, messagebox, Scrollbar, RIGHT, Y, LEFT, BOTH, X
from tkinter import ttk
from pypdf import PdfReader

APP_TITLE = "CVRank AI - Sprint 3 Final"
HISTORY_FILE = Path.cwd() / "history.csv"

SKILLS = [
    "python", "java", "javascript", "typescript", "php", "html", "css", "react", "vue", "angular",
    "laravel", "flask", "django", "node.js", "express", "bootstrap", "tailwind", "mysql", "postgresql",
    "mongodb", "sqlite", "sql", "database", "git", "github", "gitlab", "api", "rest api", "postman",
    "docker", "linux", "cloud", "aws", "azure", "gcp", "machine learning", "deep learning", "data analysis",
    "data analyst", "data visualization", "data cleaning", "pandas", "numpy", "scikit-learn", "tensorflow",
    "pytorch", "power bi", "tableau", "excel", "statistics", "business intelligence", "figma", "ui/ux",
    "communication", "teamwork", "problem solving", "leadership", "critical thinking", "time management",
    "public speaking", "analytical thinking", "networking", "cyber security", "security", "penetration testing",
    "wireshark", "nmap"
]

STOPWORDS = {"yang","dan","di","ke","dari","untuk","dengan","atau","pada","adalah","dalam","ini","itu",
             "sebagai","akan","kami","anda","kamu","saya","mampu","memiliki","mencari","dibutuhkan",
             "nilai","tambah","baik","kerja","tim","the","and","or","to","of","in","for","with","a",
             "an","is","are","be","as","we","you"}


def ensure_history():
    if not HISTORY_FILE.exists():
        with open(HISTORY_FILE, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(["Tanggal", "Nama File", "Skor Akhir", "Kategori", "Skor Teks", "Skor Skill", "Skill Cocok", "Skill Gap", "Rekomendasi"])


def extract_pdf(path):
    try:
        with open(path, "rb") as f:
            reader = PdfReader(f)
            text = ""
            for page in reader.pages:
                text += (page.extract_text() or "") + "\n"
            return text.strip()
    except Exception as e:
        messagebox.showerror("Error", f"Gagal membaca PDF:\n{e}")
        return ""


def clean(text):
    text = text.lower()
    text = re.sub(r"[^a-zA-Z0-9\s\+\#\./-]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def tokenize(text):
    return [w for w in clean(text).split() if w not in STOPWORDS and len(w) > 1]


def text_similarity(a, b):
    ca, cb = Counter(tokenize(a)), Counter(tokenize(b))
    words = set(ca) | set(cb)
    dot = sum(ca[w] * cb[w] for w in words)
    ma = math.sqrt(sum(v * v for v in ca.values()))
    mb = math.sqrt(sum(v * v for v in cb.values()))
    if ma == 0 or mb == 0:
        return 0.0
    return round((dot / (ma * mb)) * 100, 2)


def detect_skills(text):
    text = clean(text)
    found = []
    for skill in SKILLS:
        if re.search(r"\b" + re.escape(skill) + r"\b", text):
            found.append(skill)
    return sorted(set(found))


def skill_score(matched, job):
    return round((len(matched) / len(job)) * 100, 2) if job else 0.0


def final_score(text_score, skill_match_score):
    return round((0.4 * text_score) + (0.6 * skill_match_score), 2)


def category(score):
    if score >= 75: return "Sangat Sesuai"
    if score >= 50: return "Cukup Sesuai"
    if score >= 25: return "Perlu Ditingkatkan"
    return "Kurang Sesuai"


def recommendation(score, matched, missing):
    if score >= 75:
        start = "CV sudah sangat sesuai dengan lowongan. Skill utama sudah cukup banyak muncul pada CV."
    elif score >= 50:
        start = "CV sudah cukup sesuai. Namun, masih ada keyword penting yang perlu diperjelas."
    elif score >= 25:
        start = "CV masih perlu ditingkatkan. Beberapa skill lowongan belum terlihat jelas pada CV."
    else:
        start = "CV masih kurang sesuai. Isi CV perlu disesuaikan lagi dengan kebutuhan posisi yang dilamar."
    tips = []
    if missing:
        tips.append("Tambahkan/perjelas skill relevan: " + ", ".join(missing[:8]) + ".")
    if matched:
        tips.append("Pertahankan skill yang sudah sesuai: " + ", ".join(matched[:6]) + ".")
    if any(s in missing for s in ["python", "sql", "pandas", "numpy", "data analysis", "data visualization"]):
        tips.append("Untuk bidang data, tambahkan proyek data cleaning, analisis data, dashboard, Python, dan SQL.")
    if any(s in missing for s in ["html", "css", "javascript", "react", "laravel", "flask"]):
        tips.append("Untuk bidang web, tambahkan proyek website, framework yang digunakan, dan link GitHub/portofolio.")
    if any(s in missing for s in ["git", "github", "gitlab"]):
        tips.append("Tambahkan link GitHub atau pengalaman version control agar CV lebih profesional.")
    if not tips:
        tips.append("Pastikan pengalaman, proyek, dan pencapaian ditulis singkat, jelas, dan relevan.")
    return start + "\n\nSaran Perbaikan:\n" + "\n".join(f"{i}. {t}" for i, t in enumerate(tips, 1))


def format_result(d):
    return f"""
HASIL ANALISIS CVRank AI - SPRINT 3 FINAL

Tanggal Analisis:
{d['tanggal']}

Nama File CV:
{d['filename']}

Skor Akhir:
{d['final']}%

Kategori:
{d['category']}

Skor Similarity Teks:
{d['text_score']}%

Skor Kecocokan Skill:
{d['skill_score']}%

Skill yang Cocok:
{', '.join(d['matched']) if d['matched'] else 'Belum ada skill utama yang cocok.'}

Skill Gap / Keyword yang Belum Ada di CV:
{', '.join(d['missing']) if d['missing'] else 'Tidak ada skill utama yang hilang berdasarkan lowongan.'}

Rekomendasi Perbaikan:
{d['recommendation']}

Ringkasan:
- Jumlah skill pada CV: {len(d['cv_skills'])}
- Jumlah skill pada lowongan: {len(d['job_skills'])}
- Jumlah skill yang cocok: {len(d['matched'])}
- Jumlah skill gap: {len(d['missing'])}

Catatan:
Hasil analisis ini bersifat rekomendasi awal. Pengguna tetap perlu menyesuaikan CV dengan pengalaman dan kemampuan asli yang dimiliki.
""".strip()


class CVRankApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1180x780")
        self.root.minsize(1040, 720)
        self.cv_path = None
        self.last_text = ""
        ensure_history()
        self.build_ui()

    def build_ui(self):
        header = Frame(self.root, bg="#111827")
        header.pack(fill=X)
        Label(header, text="CVRank AI", font=("Arial", 28, "bold"), fg="white", bg="#111827").pack(pady=(18, 4))
        Label(header, text="Aplikasi Analisis Kesesuaian CV Mahasiswa dengan Lowongan Magang - Sprint 3 Final", font=("Arial", 12), fg="#e5e7eb", bg="#111827").pack(pady=(0, 18))

        style = ttk.Style()
        style.theme_use("default")
        style.configure("TNotebook.Tab", padding=[12, 8], font=("Arial", 10, "bold"))
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"))
        style.configure("Treeview", rowheight=28)

        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill=BOTH, expand=True, padx=18, pady=16)
        self.tab_analysis = Frame(self.tabs)
        self.tab_history = Frame(self.tabs)
        self.tab_guide = Frame(self.tabs)
        self.tabs.add(self.tab_analysis, text="Analisis CV")
        self.tabs.add(self.tab_history, text="Riwayat Analisis")
        self.tabs.add(self.tab_guide, text="Panduan & UAT")
        self.analysis_ui()
        self.history_ui()
        self.guide_ui()
        Label(self.root, text="Sprint 3 Final: Bug fixing, UAT, riwayat analisis, export hasil, dan produk siap demo.", font=("Arial", 9), fg="gray").pack(pady=(0, 10))

    def analysis_ui(self):
        main = Frame(self.tab_analysis)
        main.pack(fill=BOTH, expand=True, padx=12, pady=12)
        left = Frame(main)
        left.pack(side=LEFT, fill=BOTH, expand=True, padx=(0, 12))
        right = Frame(main)
        right.pack(side=LEFT, fill=BOTH, expand=True, padx=(12, 0))
        Label(left, text="1. Upload CV PDF", font=("Arial", 13, "bold")).pack(anchor="w")
        self.file_label = Label(left, text="Belum ada file dipilih", font=("Arial", 10), fg="gray")
        self.file_label.pack(anchor="w", pady=(4, 8))
        uf = Frame(left); uf.pack(fill=X, pady=(0, 14))
        Button(uf, text="Pilih File CV PDF", command=self.choose_pdf, font=("Arial", 10), padx=10, pady=6).pack(side=LEFT, padx=(0, 8))
        Button(uf, text="Reset", command=self.reset, font=("Arial", 10), padx=10, pady=6).pack(side=LEFT)
        Label(left, text="2. Deskripsi Lowongan Magang", font=("Arial", 13, "bold")).pack(anchor="w")
        self.job_box = Text(left, height=20, wrap="word", font=("Arial", 10))
        self.job_box.pack(fill=BOTH, expand=True, pady=(8, 10))
        bf = Frame(left); bf.pack(fill=X)
        Button(bf, text="Isi Contoh Lowongan", command=self.sample_job, font=("Arial", 10)).pack(side=LEFT, padx=(0, 8))
        Button(bf, text="Analisis CV", command=self.analyze, font=("Arial", 11, "bold"), bg="#2563eb", fg="white", padx=12, pady=7).pack(side=LEFT, fill=X, expand=True)

        Label(right, text="3. Hasil Analisis", font=("Arial", 13, "bold")).pack(anchor="w")
        self.score_label = Label(right, text="Skor Akhir: -", font=("Arial", 20, "bold"), fg="#1d4ed8")
        self.score_label.pack(anchor="w", pady=(12, 4))
        self.category_label = Label(right, text="Kategori: -", font=("Arial", 12, "bold"))
        self.category_label.pack(anchor="w", pady=(0, 8))
        self.progress = ttk.Progressbar(right, orient="horizontal", mode="determinate", maximum=100)
        self.progress.pack(fill=X, pady=(0, 12))
        af = Frame(right); af.pack(fill=X, pady=(0, 10))
        Button(af, text="Download Hasil TXT", command=self.export_txt, font=("Arial", 10)).pack(side=LEFT, padx=(0, 8))
        Button(af, text="Export Riwayat CSV", command=self.export_csv, font=("Arial", 10)).pack(side=LEFT, padx=(0, 8))
        Button(af, text="Buka Tab Riwayat", command=lambda: self.tabs.select(self.tab_history), font=("Arial", 10)).pack(side=LEFT)
        rf = Frame(right); rf.pack(fill=BOTH, expand=True)
        sb = Scrollbar(rf); sb.pack(side=RIGHT, fill=Y)
        self.result_box = Text(rf, wrap="word", font=("Arial", 10), yscrollcommand=sb.set)
        self.result_box.pack(side=LEFT, fill=BOTH, expand=True)
        sb.config(command=self.result_box.yview)

    def history_ui(self):
        top = Frame(self.tab_history); top.pack(fill=X, padx=12, pady=(12, 6))
        Label(top, text="Riwayat Analisis", font=("Arial", 15, "bold")).pack(side=LEFT)
        Button(top, text="Refresh", command=self.load_history, font=("Arial", 10)).pack(side=RIGHT, padx=(8, 0))
        Button(top, text="Hapus Riwayat", command=self.clear_history, font=("Arial", 10)).pack(side=RIGHT, padx=(8, 0))
        Button(top, text="Export CSV", command=self.export_csv, font=("Arial", 10)).pack(side=RIGHT)
        frame = Frame(self.tab_history); frame.pack(fill=BOTH, expand=True, padx=12, pady=8)
        cols = ("Tanggal", "Nama File", "Skor Akhir", "Kategori", "Skor Teks", "Skor Skill", "Skill Cocok", "Skill Gap")
        self.tree = ttk.Treeview(frame, columns=cols, show="headings")
        widths = [150, 180, 90, 140, 90, 90, 230, 260]
        for c, w in zip(cols, widths):
            self.tree.heading(c, text=c)
            self.tree.column(c, width=w, anchor="w")
        y = Scrollbar(frame, orient="vertical", command=self.tree.yview)
        x = Scrollbar(frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y.set, xscrollcommand=x.set)
        self.tree.pack(side=LEFT, fill=BOTH, expand=True)
        y.pack(side=RIGHT, fill=Y)
        x.pack(fill=X)
        self.load_history()

    def guide_ui(self):
        f = Frame(self.tab_guide); f.pack(fill=BOTH, expand=True, padx=12, pady=12)
        sb = Scrollbar(f); sb.pack(side=RIGHT, fill=Y)
        box = Text(f, wrap="word", font=("Arial", 10), yscrollcommand=sb.set)
        box.pack(side=LEFT, fill=BOTH, expand=True)
        sb.config(command=box.yview)
        box.insert(END, """
PANDUAN PENGGUNAAN CVRank AI - SPRINT 3 FINAL

1. Klik 'Pilih File CV PDF'.
2. Pilih CV dalam format PDF yang teksnya bisa diseleksi.
3. Masukkan deskripsi lowongan magang.
4. Klik 'Analisis CV'.
5. Sistem menampilkan skor akhir, kategori, skill cocok, skill gap, dan rekomendasi.
6. Klik 'Download Hasil TXT' untuk menyimpan hasil analisis.
7. Buka tab 'Riwayat Analisis' untuk melihat hasil sebelumnya.
8. Gunakan 'Export CSV' untuk menyimpan riwayat analisis.

SKENARIO UAT SPRINT 3:
1. Pengguna membuka aplikasi -> aplikasi terbuka tanpa error.
2. Pengguna upload CV PDF -> nama file tampil.
3. Pengguna input lowongan -> teks diterima sistem.
4. Pengguna klik Analisis CV -> hasil analisis tampil.
5. Pengguna klik Download Hasil TXT -> file hasil tersimpan.
6. Pengguna buka tab Riwayat -> data analisis tampil.
7. Pengguna klik Reset -> input dan hasil kosong.
8. Pengguna hapus riwayat -> tabel riwayat kosong.

CATATAN:
Aplikasi belum mendukung PDF scan/foto karena belum menggunakan OCR. Hasil analisis adalah rekomendasi awal.
""".strip())
        box.config(state="disabled")

    def choose_pdf(self):
        path = filedialog.askopenfilename(title="Pilih File CV PDF", filetypes=[("PDF Files", "*.pdf")])
        if not path: return
        if not path.lower().endswith(".pdf"):
            messagebox.showwarning("Peringatan", "File harus berformat PDF.")
            return
        if os.path.getsize(path) > 10 * 1024 * 1024:
            messagebox.showwarning("Peringatan", "Ukuran file terlalu besar. Maksimal 10 MB.")
            return
        self.cv_path = path
        self.file_label.config(text=os.path.basename(path), fg="black")

    def sample_job(self):
        sample = "Kami mencari mahasiswa magang Data Analyst yang menguasai Python, SQL, Excel, data analysis, data visualization, GitHub, komunikasi yang baik, dan mampu bekerja dalam tim. Nilai tambah jika memahami machine learning dasar, pandas, numpy, problem solving, dan Power BI."
        self.job_box.delete("1.0", END); self.job_box.insert(END, sample)

    def reset(self):
        self.cv_path = None
        self.last_text = ""
        self.file_label.config(text="Belum ada file dipilih", fg="gray")
        self.job_box.delete("1.0", END)
        self.result_box.delete("1.0", END)
        self.score_label.config(text="Skor Akhir: -")
        self.category_label.config(text="Kategori: -")
        self.progress["value"] = 0

    def analyze(self):
        if not self.cv_path:
            messagebox.showwarning("Peringatan", "Silakan pilih file CV PDF terlebih dahulu.")
            return
        job = self.job_box.get("1.0", END).strip()
        if len(job) < 20:
            messagebox.showwarning("Peringatan", "Deskripsi lowongan terlalu pendek. Masukkan deskripsi yang lebih lengkap.")
            return
        cv = extract_pdf(self.cv_path)
        if not cv or len(cv) < 30:
            messagebox.showerror("Error", "Teks CV tidak berhasil dibaca atau terlalu sedikit. Pastikan CV berupa PDF teks, bukan hasil scan/foto.")
            return
        cv_sk = detect_skills(cv); job_sk = detect_skills(job)
        matched = sorted(set(cv_sk) & set(job_sk))
        missing = sorted(set(job_sk) - set(cv_sk))
        ts = text_similarity(cv, job)
        ss = skill_score(matched, job_sk)
        fs = final_score(ts, ss)
        cat = category(fs)
        rec = recommendation(fs, matched, missing)
        data = {"tanggal": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "filename": os.path.basename(self.cv_path), "text_score": ts, "skill_score": ss, "final": fs, "category": cat, "cv_skills": cv_sk, "job_skills": job_sk, "matched": matched, "missing": missing, "recommendation": rec}
        self.last_text = format_result(data)
        self.score_label.config(text=f"Skor Akhir: {fs}%")
        self.category_label.config(text=f"Kategori: {cat}")
        self.progress["value"] = min(fs, 100)
        self.result_box.delete("1.0", END); self.result_box.insert(END, self.last_text)
        self.save_history(data); self.load_history()
        messagebox.showinfo("Berhasil", "Analisis selesai dan riwayat berhasil disimpan.")

    def save_history(self, d):
        ensure_history()
        with open(HISTORY_FILE, "a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow([d["tanggal"], d["filename"], d["final"], d["category"], d["text_score"], d["skill_score"], ", ".join(d["matched"]), ", ".join(d["missing"]), d["recommendation"].replace("\n", " ")])

    def load_history(self):
        ensure_history()
        if not hasattr(self, "tree"): return
        for item in self.tree.get_children(): self.tree.delete(item)
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for r in reader:
                self.tree.insert("", END, values=(r.get("Tanggal", ""), r.get("Nama File", ""), r.get("Skor Akhir", ""), r.get("Kategori", ""), r.get("Skor Teks", ""), r.get("Skor Skill", ""), r.get("Skill Cocok", ""), r.get("Skill Gap", "")))

    def export_txt(self):
        if not self.last_text:
            messagebox.showwarning("Peringatan", "Belum ada hasil analisis untuk di-download.")
            return
        path = filedialog.asksaveasfilename(title="Simpan Hasil Analisis", defaultextension=".txt", filetypes=[("Text Files", "*.txt")])
        if path:
            with open(path, "w", encoding="utf-8") as f: f.write(self.last_text)
            messagebox.showinfo("Berhasil", "Hasil analisis berhasil disimpan.")

    def export_csv(self):
        ensure_history()
        path = filedialog.asksaveasfilename(title="Export Riwayat Analisis", defaultextension=".csv", filetypes=[("CSV Files", "*.csv")])
        if path:
            shutil.copy(HISTORY_FILE, path)
            messagebox.showinfo("Berhasil", "Riwayat analisis berhasil diexport.")

    def clear_history(self):
        if messagebox.askyesno("Konfirmasi", "Apakah kamu yakin ingin menghapus seluruh riwayat analisis?"):
            if HISTORY_FILE.exists(): HISTORY_FILE.unlink()
            ensure_history(); self.load_history()
            messagebox.showinfo("Berhasil", "Riwayat analisis berhasil dihapus.")


if __name__ == "__main__":
    root = Tk()
    CVRankApp(root)
    root.mainloop()
