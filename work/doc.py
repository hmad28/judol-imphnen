#!/usr/bin/env python3
"""Dossier PDF builder for Hackathon 303 (text layer, fixed 8 pages)."""
import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth

W, H = A4
M = 40.0
CW = W - 2 * M

C_BG = (0.06, 0.07, 0.09)
C_FG = (0.10, 0.11, 0.13)
C_MUT = (0.42, 0.45, 0.50)
C_ACC = (0.72, 0.12, 0.16)
C_LINE = (0.80, 0.82, 0.85)


def wrap(text, font, size, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if stringWidth(t, font, size) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
            while stringWidth(cur, font, size) > width and len(cur) > 1:
                cut = len(cur)
                while cut > 1 and stringWidth(cur[:cut], font, size) > width:
                    cut -= 1
                lines.append(cur[:cut])
                cur = cur[cut:]
    if cur:
        lines.append(cur)
    return lines


def para(c, text, x, y, w, font="Helvetica", size=8.6, lead=11.4, color=C_FG):
    c.setFont(font, size)
    c.setFillColorRGB(*color)
    for ln in wrap(text, font, size, w):
        if y < M + 26:
            break
        c.drawString(x, y, ln)
        y -= lead
    return y


def h1(c, tag, title, page, seed, team):
    c.setFillColorRGB(*C_ACC)
    c.rect(M, H - 64, CW, 3, stroke=0, fill=1)
    c.setFillColorRGB(*C_FG)
    c.setFont("Helvetica-Bold", 13.5)
    c.drawString(M, H - 84, title)
    c.setFont("Helvetica", 7.4)
    c.setFillColorRGB(*C_MUT)
    c.drawString(M, H - 96, f"{team}  ·  {seed}  ·  Hackathon 303")
    c.setFont("Helvetica-Bold", 7.6)
    c.setFillColorRGB(*C_ACC)
    c.drawRightString(W - M, H - 84, tag)
    footer(c, page, seed)


def footer(c, page, seed):
    c.setStrokeColorRGB(*C_LINE)
    c.setLineWidth(0.4)
    c.line(M, M + 14, W - M, M + 14)
    c.setFont("Helvetica", 6.6)
    c.setFillColorRGB(*C_MUT)
    c.drawString(M, M + 4, f"Hackathon 303 · IMPHNEN · {seed}")
    c.drawRightString(W - M, M + 4, f"Halaman {page} / 8")


def kv(c, x, y, pairs, w1=118, size=8.1):
    for k, v in pairs:
        c.setFont("Helvetica-Bold", size)
        c.setFillColorRGB(*C_MUT)
        c.drawString(x, y, k)
        c.setFont("Helvetica", size)
        c.setFillColorRGB(*C_FG)
        lines = wrap(str(v), "Helvetica", size, CW - w1 - 6)
        for i, ln in enumerate(lines[:3]):
            c.drawString(x + w1, y - i * (size + 2.4), ln)
        y -= max(1, len(lines[:3])) * (size + 2.4) + 3.2
    return y


def table(c, x, y, cols, rows, size=7.3, pad=4, header=True, maxrows=None):
    """cols: [(label, width)]"""
    rows = rows[:maxrows] if maxrows else rows
    c.setLineWidth(0.35)
    if header:
        c.setFillColorRGB(0.93, 0.94, 0.96)
        c.rect(x, y - 13, sum(w for _, w in cols), 13, stroke=0, fill=1)
        c.setFont("Helvetica-Bold", size - 0.4)
        c.setFillColorRGB(*C_FG)
        cx = x + pad
        for label, w in cols:
            c.drawString(cx, y - 9, label)
            cx += w
        y -= 13
    c.setFont("Helvetica", size - 0.5)
    for r in rows:
        hgt = 0
        cells = []
        for (label, w), val in zip(cols, r):
            cl = wrap(str(val), "Helvetica", size - 0.5, w - 2 * pad)
            cells.append(cl)
            hgt = max(hgt, len(cl))
        hgt = max(11, hgt * (size) + 3)
        if y - hgt < M + 24:
            break
        c.setStrokeColorRGB(*C_LINE)
        c.setFillColorRGB(*C_FG)
        cx = x + pad
        for (label, w), cl in zip(cols, cells):
            for i, ln in enumerate(cl):
                c.drawString(cx, y - size, ln)
                if i >= 3:
                    break
            cx += w
        c.line(x, y - hgt, x + sum(w for _, w in cols), y - hgt)
        y -= hgt
    c.setStrokeColorRGB(*C_MUT)
    c.rect(x, y, sum(w for _, w in cols), 0, stroke=1, fill=0)
    return y - 6


def mono(c, x, y, text, w=CW, size=6.5, lead=8.0, maxlines=40, bg=True):
    lines = []
    for raw in text.splitlines():
        lines.extend(wrap(raw, "Courier", size, w - 10) or [""])
    lines = lines[:maxlines]
    h = len(lines) * lead + 8
    if bg:
        c.setFillColorRGB(0.965, 0.968, 0.975)
        c.rect(x, y - h, w, h, stroke=0, fill=1)
        c.setFillColorRGB(0.85, 0.86, 0.89)
        c.rect(x, y - h, 1.6, h, stroke=0, fill=1)
    c.setFont("Courier", size)
    c.setFillColorRGB(0.13, 0.15, 0.18)
    yy = y - 11
    for ln in lines:
        c.drawString(x + 7, yy, ln)
        yy -= lead
    return y - h - 6


def shot(c, path, x, y, w, caption=""):
    if not path or not os.path.exists(path):
        return y
    try:
        img = ImageReader(path)
        iw, ih = img.getSize()
    except Exception:
        return y
    hmax = 300
    h = w * ih / iw
    if h > hmax:
        h = hmax
        w = h * iw / ih
    c.setStrokeColorRGB(*C_LINE)
    c.rect(x, y - h - 2, w + 2, h + 2, stroke=1, fill=0)
    c.drawImage(path, x + 1, y - h - 1, w, h, preserveAspectRatio=True, anchor='n')
    y -= h + 10
    if caption:
        y = para(c, caption, x, y, CW, "Helvetica-Oblique", 6.8, 8.4, C_MUT) - 2
    return y


def badge(c, x, y, text, color=C_ACC):
    c.setFillColorRGB(*color)
    tw = stringWidth(text, "Helvetica-Bold", 7) + 10
    c.rect(x, y, tw, 12, stroke=0, fill=1)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica-Bold", 7)
    c.drawString(x + 5, y + 3.5, text)
    return x + tw + 6


class Dossier:
    def __init__(self, path, case):
        self.case = case
        self.path = path
        c = canvas.Canvas(path, pagesize=A4)
        c.setTitle(f"Dossier {case['seed']} — {case['team']}")
        c.setAuthor(case['team'])
        c.setSubject("Hackathon 303 — bukti temuan situs judi daring")
        self.c = c

    # ---------- page 1 ----------
    def cover(self):
        c, cs = self.c, self.case
        c.setFillColorRGB(*C_BG)
        c.rect(0, H - 232, W, 232, stroke=0, fill=1)
        c.setFillColorRGB(1, 1, 1)
        c.setFont("Helvetica", 8.2)
        c.drawString(M, H - 44, f"{cs['submission_id']}   ·   TIM {cs['team']}   ·   {cs['team_size']} anggota")
        c.setFont("Helvetica-Bold", 9)
        c.drawString(M, H - 62, "HACKATHON 303  |  BERANTAS WEB ILEGAL DI INDO")
        c.setFont("Helvetica", 7.4)
        c.drawString(M, H - 74, "IMPHNEN  ·  didukung AMD dan Netra Runtime")
        c.setFont("Helvetica-Bold", 27)
        c.drawString(M, H - 118, "Dossier Temuan")
        c.setFont("Helvetica-Bold", 33)
        c.drawString(M, H - 158, cs["seed"])
        c.setFont("Helvetica", 9)
        c.drawString(M, H - 180, f'{cs["brand"]}  ·  kategori {cs["category"]}  ·  klaster {cs["cluster_id"]} '
                                 f'({cs["cluster_size"]} domain terverifikasi)')
        y = H - 206
        c.setFont("Helvetica", 7.6)
        c.setFillColorRGB(0.75, 0.78, 0.82)
        c.drawString(M, y, "Klasifikasi: dokumen publik. Data pribadi pengguna diredaksi; "
                           "nama pemilik rekening boleh tampil karena terpampang di situs.")
        # metadata
        y = H - 252
        c.setFillColorRGB(*C_FG)
        pairs = [("Seed domain", cs["seed"]),
                 ("Kategori klaim", "judi daring (judol) — slot, kasino, togel, sportsbook"),
                 ("Waktu temuan", cs["found_at_human"]),
                 ("Waktu submit", cs["submit_at_human"]),
                 ("Perangkat", "curl, python-requests, dnspython, Playwright, RDAP, TLS/SNI, mmh3"),
                 ("Model AI", cs["ai_used"][0])]
        y = kv(c, M, y, pairs, w1=92)
        y -= 14
        c.setFont("Helvetica-Bold", 10)
        c.setFillColorRGB(*C_ACC)
        c.drawString(M, y, "Ringkasan")
        y -= 14
        y = para(c, cs["summary"], M, y, CW, size=8.4, lead=11.2)
        y -= 8
        c.setFont("Helvetica-Bold", 10)
        c.setFillColorRGB(*C_ACC)
        c.drawString(M, y, "Klaim item dan poin")
        y -= 12
        rows = [(x["item_code"], x["basis"], f'{x["points"]}', f'Hal. {x["evidence_page"]}') for x in cs["claims"]]
        rows.append(("TOTAL", f'{len(cs["claims"])} klaim (cap 20/klaster)', str(min(20, cs["raw_points"])),
                     f'{min(20, cs["raw_points"])}'))
        y = table(c, M, y, [("item_code", 88), ("Dasar klaim", 250), ("Poin", 34), ("Bukti", 44)],
                  rows, size=7.2)
        y -= 2
        y = para(c, "Poin di atas 20 pada satu klaster tidak menambah skor (Handbook Bagian 6.1). "
                    f"Total mentah klaim ini {cs['raw_points']}; nilai yang berlaku untuk klaster ini "
                    f"{min(20, cs['raw_points'])}.", M, y, CW, "Helvetica-Oblique", 6.8, 8.4, C_MUT)
        y -= 6
        c.setFont("Helvetica-Bold", 9)
        c.setFillColorRGB(*C_FG)
        c.drawString(M, y, "Pernyataan integritas")
        y -= 11
        for line in cs["integrity"]:
            y = para(c, "•  " + line, M + 4, y, CW - 8, size=7.6, lead=9.6) - 1.6
        footer(c, 1, cs["seed"])
        c.showPage()

    # ---------- page 2 ----------
    def claims_page(self):
        c, cs = self.c, self.case
        h1(c, "BAGIAN 1", "1. Blok klaim terstruktur (claims.json)", 2, cs["seed"], cs["team"])
        y = H - 118
        y = para(c, "Blok berikut disalin persis dari claims.json yang dikirim bersama dossier. "
                    "Pipeline panitia mencocokkan setiap item dengan halaman bukti di dokumen ini "
                    "dan dengan hasil pengambilan ulang oleh server panitia.", M, y, CW, size=8.2, lead=10.8)
        y -= 8
        y = mono(c, M, y, cs["claims_json"], size=6.4, lead=7.8, maxlines=52)
        y -= 2
        c.setFont("Helvetica-Bold", 8.4)
        c.drawString(M, y, "Catatan pemetaan halaman")
        y -= 11
        note = ("Halaman 3 memuat bukti situs aktif dan elemen judol; halaman 4 klaster operator dan "
                "sinyal lintas kelas; halaman 5 instrumen pembayaran; halaman 6 iklan, pelacak, dan klaim "
                "legal; halaman 7 rotasi domain dan peta jaringan; halaman 8 tindakan, status efek, dan "
                "penutup. Nomor halaman yang dirujuk claims.json adalah nomor halaman fisik PDF ini.")
        y = para(c, note, M, y, CW, size=7.4, lead=9.4, color=C_MUT)
        c.showPage()

    # ---------- page 3 ----------
    def active_page(self):
        c, cs = self.c, self.case
        h1(c, "BAGIAN 2", "2. Bukti situs aktif saat diperiksa", 3, cs["seed"], cs["team"])
        y = H - 112
        y = para(c, cs["active_intro"], M, y, CW, size=8.0, lead=10.4)
        y -= 4
        y = mono(c, M, y, cs["headers_raw"], size=6.3, lead=7.6, maxlines=20)
        y -= 2
        y = table(c, M, y,
                  [("Parameter", 92), ("Nilai", 320)],
                  [(k, v) for k, v in cs["infra_rows"]], size=7.0)
        y -= 4
        c.setFont("Helvetica-Bold", 8.6)
        c.drawString(M, y, "Elemen judi daring yang terverifikasi pada halaman publik")
        y -= 11
        y = table(c, M, y, [("Elemen", 96), ("Kutipan / nilai yang ditemukan", 316)],
                  cs["judol_rows"], size=6.9)
        y -= 2
        y = shot(c, cs.get("shot_home"), M, y - 2, min(CW, 430), cs["shot_home_caption"])
        c.showPage()

    # ---------- page 4 ----------
    def cluster_page(self):
        c, cs = self.c, self.case
        h1(c, "BAGIAN 3", "3. Klaster operator dan sinyal lintas kelas", 4, cs["seed"], cs["team"])
        y = H - 112
        y = para(c, cs["cluster_intro"], M, y, CW, size=8.0, lead=10.4)
        y -= 4
        cols = [("Domain", 118), ("Favicon mmh3", 62), ("ID pelacak", 96), ("Kelas sinyal", 82),
                ("IP / NS", 54)]
        y = table(c, M, y, cols, cs["cluster_rows"], size=6.5, maxrows=14)
        y -= 4
        for block_title, block in cs["cluster_notes"]:
            c.setFont("Helvetica-Bold", 8.2)
            c.setFillColorRGB(*C_FG)
            c.drawString(M, y, block_title)
            y -= 10
            y = para(c, block, M, y, CW, size=7.3, lead=9.2, color=C_FG) - 3
        y = shot(c, cs.get("shot_cluster"), M, y, min(CW, 420), cs.get("shot_cluster_caption", ""))
        y = shot(c, cs.get("shot_linkalt"), M, y, min(CW, 380), cs.get("shot_linkalt_caption", ""))
        c.showPage()

    # ---------- page 5 ----------
    def pay_page(self):
        c, cs = self.c, self.case
        h1(c, "BAGIAN 4", "4. Instrumen pembayaran pada halaman deposit", 5, cs["seed"], cs["team"])
        y = H - 112
        y = para(c, cs["pay_intro"], M, y, CW, size=8.0, lead=10.4)
        y -= 4
        if cs["pay_rows"]:
            y = table(c, M, y, [("Instrumen", 66), ("Detail yang terpampang", 168), ("Atas nama", 106),
                                ("Catatan", 72)], cs["pay_rows"], size=6.8, maxrows=12)
            y -= 4
        y = shot(c, cs.get("shot_pay"), M, y, min(CW, 420), cs.get("shot_pay_caption", ""))
        if cs.get("pay_notes"):
            y -= 2
            y = para(c, cs["pay_notes"], M, y, CW, size=7.2, lead=9.0, color=C_MUT)
        c.showPage()

    # ---------- page 6 ----------
    def ads_page(self):
        c, cs = self.c, self.case
        h1(c, "BAGIAN 5", "5. Jaringan iklan, pelacak, dan klaim legal", 6, cs["seed"], cs["team"])
        y = H - 112
        y = para(c, cs["ads_intro"], M, y, CW, size=8.0, lead=10.4)
        y -= 4
        y = table(c, M, y, [("Jenis", 84), ("Nilai / ID yang teridentifikasi", 300),
                            ("Sumber", 60)], cs["ads_rows"], size=6.9)
        y -= 6
        c.setFont("Helvetica-Bold", 8.4)
        c.drawString(M, y, "Klaim legal yang tercantum di situs")
        y -= 11
        y = table(c, M, y, [("Klaim", 92), ("Kutipan", 240), ("Status", 84)], cs["legal_rows"], size=6.9)
        y -= 6
        y = para(c, cs["legal_note"], M, y, CW, size=7.3, lead=9.2, color=C_MUT)
        c.showPage()

    # ---------- page 7 ----------
    def network_page(self):
        c, cs = self.c, self.case
        h1(c, "BAGIAN 6", "6. Rotasi domain, arsip, dan peta jaringan", 7, cs["seed"], cs["team"])
        y = H - 112
        y = para(c, cs["net_intro"], M, y, CW, size=8.0, lead=10.4)
        y -= 4
        y = table(c, M, y, [("Domain", 120), ("Registrar", 108), ("Dibuat", 62), ("Berakhir", 62),
                            ("Status", 84)], cs["rotation_rows"], size=6.6, maxrows=13)
        y -= 6
        c.setFont("Helvetica-Bold", 8.4)
        c.drawString(M, y, "Peta jaringan (infrastruktur bersama)")
        y -= 11
        y = mono(c, M, y, cs["netmap"], size=6.3, lead=7.6, maxlines=16)
        y -= 2
        y = shot(c, cs.get("shot_net"), M, y, 300, cs.get("shot_net_caption", ""))
        y = para(c, cs["archive_note"], M, y, CW, size=7.2, lead=9.0, color=C_MUT)
        c.showPage()

    # ---------- page 8 ----------
    def action_page(self):
        c, cs = self.c, self.case
        h1(c, "BAGIAN 7", "7. Tindakan, status efek, dan penutup", 8, cs["seed"], cs["team"])
        y = H - 112
        y = para(c, cs["action_intro"], M, y, CW, size=8.0, lead=10.4)
        y -= 4
        y = table(c, M, y, [("Jalur", 96), ("Tujuan", 150), ("Ref ID", 90), ("Status", 82)],
                  cs["action_rows"], size=6.9)
        y -= 6
        c.setFont("Helvetica-Bold", 8.4)
        c.drawString(M, y, "Status efek saat submit (baseline untuk verifikasi audit)")
        y -= 11
        y = table(c, M, y, [("Pemeriksaan", 96), ("Status", 150), ("Catatan", 172)],
                  cs["effect_rows"], size=6.9)
        if cs.get("deep_rows"):
            y -= 6
            c.setFont("Helvetica-Bold", 8.4)
            c.drawString(M, y, "Pemeriksaan akses terbuka (read-only)")
            y -= 11
            y = table(c, M, y, [("Path", 90), ("Status", 60), ("Tipe / ukuran", 86), ("Kutipan", 182)],
                      cs["deep_rows"], size=6.5)
        y -= 8
        c.setFont("Helvetica-Bold", 9)
        c.drawString(M, y, "Metode dan penggunaan AI")
        y -= 12
        for blk in cs["method"]:
            y = para(c, blk, M, y, CW, size=7.5, lead=9.5) - 3
        if y > M + 120:
            y -= 4
            c.setFont("Helvetica-Bold", 9)
            c.drawString(M, y, "Pernyataan penutup")
            y -= 12
            for blk in cs["closing"]:
                y = para(c, blk, M, y, CW, size=7.5, lead=9.5) - 3
        c.setFont("Helvetica", 7.6)
        c.setFillColorRGB(*C_MUT)
        c.drawString(M, max(M + 18, y - 6), f'{cs["team"]}  ·  {cs["contact"]}  ·  {cs["submit_at_human"]}')
        c.showPage()

    def build(self):
        self.cover()
        self.claims_page()
        self.active_page()
        self.cluster_page()
        self.pay_page()
        self.ads_page()
        self.network_page()
        self.action_page()
        self.c.save()
        return self.path
