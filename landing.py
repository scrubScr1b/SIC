# """Landing page ORBIT.

# Cara pakai (di file utama, setelah st.set_page_config):

#     from landing import show_landing

#     if not st.session_state.get("started", False):
#         show_landing()
#         st.stop()
# """

# import streamlit as st


# def _html(block: str) -> str:
#     # Hapus indentasi tiap baris agar Markdown tidak menganggapnya sebagai blok kode
#     return "\n".join(line.strip() for line in block.strip().splitlines() if line.strip())


# LANDING_CSS = _html("""
# <style>
# [data-testid="stSidebar"],
# [data-testid="collapsedControl"],
# [data-testid="stSidebarCollapsedControl"] { display: none; }
# .block-container { max-width: 1100px; padding-top: 2rem; }

# .orb-hero {
#     background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 60%, #0ea5e9 100%);
#     border-radius: 24px;
#     padding: 56px 40px;
#     text-align: center;
#     color: #ffffff;
#     margin-bottom: 28px;
# }
# .orb-badge {
#     display: inline-block;
#     padding: 6px 16px;
#     border-radius: 999px;
#     background: rgba(255,255,255,0.15);
#     font-size: 0.85rem;
#     letter-spacing: 0.04em;
#     margin-bottom: 18px;
# }
# .orb-hero h1 {
#     font-size: 3.4rem;
#     margin: 0 0 6px 0;
#     color: #ffffff;
#     letter-spacing: 0.08em;
# }
# .orb-sub { font-size: 1.05rem; opacity: 0.9; margin-bottom: 18px; }
# .orb-desc {
#     max-width: 720px;
#     margin: 0 auto;
#     font-size: 1.05rem;
#     line-height: 1.7;
#     opacity: 0.95;
# }

# .orb-section-title { text-align: center; margin: 40px 0 6px 0; font-size: 1.7rem; font-weight: 700; }
# .orb-section-sub { text-align: center; opacity: 0.7; margin-bottom: 22px; }

# .orb-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 16px; }
# .orb-card {
#     background: rgba(128,128,128,0.08);
#     border: 1px solid rgba(128,128,128,0.25);
#     border-radius: 16px;
#     padding: 22px;
# }
# .orb-card .icon { font-size: 2rem; margin-bottom: 8px; }
# .orb-card h3 { margin: 0 0 8px 0; font-size: 1.1rem; }
# .orb-card p { margin: 0; font-size: 0.93rem; line-height: 1.6; opacity: 0.85; }

# .orb-step-num {
#     width: 36px; height: 36px; border-radius: 50%;
#     background: #1e3a8a; color: #ffffff;
#     display: flex; align-items: center; justify-content: center;
#     font-weight: 700; margin-bottom: 10px;
# }

# .orb-example {
#     background: rgba(14,165,233,0.10);
#     border-left: 4px solid #0ea5e9;
#     border-radius: 8px;
#     padding: 12px 16px;
#     margin-bottom: 10px;
#     font-size: 0.95rem;
# }
# .orb-note { text-align: center; opacity: 0.6; font-size: 0.82rem; margin-top: 36px; }
# </style>
# """)


# HERO_HTML = _html("""
# <div class="orb-hero">
#     <div class="orb-badge">🛰️ AI AGENT UNTUK ADMIN &amp; ANALISA DATA</div>
#     <h1>ORBIT</h1>
#     <div class="orb-sub">Operational Records &amp; Business Intelligence Technology</div>
#     <div class="orb-desc">
#         Tanyakan apa saja tentang dokumen dan data project Anda dalam bahasa Indonesia.
#         ORBIT membaca PDF dan Excel, menghitung angkanya secara akurat,
#         lalu menjawab lengkap dengan sumber file-nya.
#     </div>
# </div>
# """)


# FEATURES_HTML = _html("""
# <div class="orb-section-title">Apa yang bisa dilakukan ORBIT?</div>
# <div class="orb-section-sub">Satu tempat untuk mencari informasi dan menganalisis data operasional</div>
# <div class="orb-grid">
#     <div class="orb-card">
#         <div class="icon">📄</div>
#         <h3>Tanya Dokumen PDF</h3>
#         <p>Cari isi quotation, kontrak, dan dokumen lain tanpa membuka satu per satu.
#         Jawaban disertai nama file dan halaman.</p>
#     </div>
#     <div class="orb-card">
#         <div class="icon">📊</div>
#         <h3>Analisis Excel Akurat</h3>
#         <p>Total, rata-rata, rekap per kategori, ranking, dan filter dihitung oleh Pandas,
#         sehingga angkanya bukan tebakan AI.</p>
#     </div>
#     <div class="orb-card">
#         <div class="icon">🔗</div>
#         <h3>Data Lintas File</h3>
#         <p>List Project, Periode Project, dan Schema Utility dihubungkan lewat WBS,
#         jadi satu pertanyaan bisa memakai ketiganya.</p>
#     </div>
# </div>
# """)


# STEPS_HTML = _html("""
# <div class="orb-section-title">Cara kerja</div>
# <div class="orb-section-sub">Tiga langkah dari pertanyaan sampai jawaban</div>
# <div class="orb-grid">
#     <div class="orb-card">
#         <div class="orb-step-num">1</div>
#         <h3>Ajukan pertanyaan</h3>
#         <p>Tulis seperti bertanya pada rekan kerja, misalnya jumlah project per wilayah
#         atau detail project tertentu.</p>
#     </div>
#     <div class="orb-card">
#         <div class="orb-step-num">2</div>
#         <h3>ORBIT memilih sumber</h3>
#         <p>ORBIT menentukan apakah jawabannya ada di Excel, di dokumen PDF,
#         atau perlu keduanya.</p>
#     </div>
#     <div class="orb-card">
#         <div class="orb-step-num">3</div>
#         <h3>Terima jawaban + sumber</h3>
#         <p>Hasil tampil sebagai ringkasan dan tabel, lengkap dengan file asal data
#         untuk Anda verifikasi.</p>
#     </div>
# </div>
# """)


# EXAMPLES_HTML = _html("""
# <div class="orb-section-title">Contoh pertanyaan</div>
# <div class="orb-section-sub">Beberapa ide untuk memulai</div>
# <div class="orb-example">📊 Berapa jumlah project per Region?</div>
# <div class="orb-example">📊 Kontrak mana saja yang berakhir pada tahun 2027?</div>
# <div class="orb-example">📊 Berapa rincian Rp/kWh untuk project A?</div>
# <div class="orb-example">📄 Apa isi rincian penawaran Danone Sukabumi?</div>
# """)


# NOTE_HTML = _html("""
# <div class="orb-note">
#     ORBIT adalah asisten AI. Verifikasi angka penting pada file sumber yang ditampilkan.
# </div>
# """)


# def _start_button(key: str) -> None:
#     _, middle, _ = st.columns([1, 1.2, 1])
#     with middle:
#         if st.button("🚀 Mulai Gunakan ORBIT", type="primary", width="stretch", key=key):
#             st.session_state.started = True
#             st.rerun()


# def show_landing() -> None:
#     """Tampilkan landing page. Panggil st.stop() setelahnya di file utama."""
#     st.markdown(LANDING_CSS, unsafe_allow_html=True)
#     st.markdown(HERO_HTML, unsafe_allow_html=True)
#     _start_button("start_top")

#     st.markdown(FEATURES_HTML, unsafe_allow_html=True)
#     st.markdown(STEPS_HTML, unsafe_allow_html=True)
#     st.markdown(EXAMPLES_HTML, unsafe_allow_html=True)

#     st.write("")
#     _start_button("start_bottom")
#     st.markdown(NOTE_HTML, unsafe_allow_html=True)


# NEW CODE
"""Landing page ORBIT.

Cara pakai (di file utama, setelah st.set_page_config):

    from landing import show_landing

    if not st.session_state.get("started", False):
        show_landing()
        st.stop()

Kustomisasi: ubah COMPANY_NAME, BACKGROUND_IMAGE, dan LOGO_IMAGE di bawah ini.
Letakkan gambar di folder "assets" (sejajar dengan landing.py).
"""

from __future__ import annotations

import base64
import html
import io
from datetime import datetime
from functools import lru_cache
from pathlib import Path

import streamlit as st

# =========================================================
# KONFIGURASI
# =========================================================

COMPANY_NAME = "PT SUMBERDAYA SEWATAMA"      # <- ganti dengan nama perusahaan
BACKGROUND_IMAGE = "assets/wallpaper.jpg"  # <- wallpaper perusahaan (opsional)
LOGO_IMAGE = "assets/logo.png"             # <- logo perusahaan (opsional)

BASE_DIR = Path(__file__).resolve().parent


# =========================================================
# HELPER
# =========================================================

def _html(block: str) -> str:
    # Hapus indentasi tiap baris agar Markdown tidak menganggapnya sebagai blok kode
    return "\n".join(line.strip() for line in block.strip().splitlines() if line.strip())


@lru_cache(maxsize=None)
def _image_data_uri(relative_path: str, max_side: int, as_png: bool) -> str | None:
    """Ubah gambar menjadi data URI (diperkecil agar ringan). None jika file tidak ada."""
    path = BASE_DIR / relative_path
    if not relative_path or not path.is_file():
        return None

    try:
        from PIL import Image

        img = Image.open(path)
        img.thumbnail((max_side, max_side))
        buffer = io.BytesIO()
        if as_png:
            img.convert("RGBA").save(buffer, format="PNG", optimize=True)
            mime = "image/png"
        else:
            img.convert("RGB").save(buffer, format="JPEG", quality=80, optimize=True)
            mime = "image/jpeg"
        data = buffer.getvalue()
    except Exception:
        data = path.read_bytes()
        mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"

    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


# =========================================================
# CSS
# =========================================================

_CSS_TEMPLATE = """
<style>
[data-testid="stSidebar"],
[data-testid="collapsedControl"],
[data-testid="stSidebarCollapsedControl"] { display: none; }
.block-container { max-width: 1100px; padding-top: 2rem; }

/* ---------- KEYFRAMES ---------- */
@keyframes orb-fade-up { from { opacity: 0; transform: translateY(26px); } to { opacity: 1; transform: translateY(0); } }
@keyframes orb-slide-in { from { opacity: 0; transform: translateX(-28px); } to { opacity: 1; transform: translateX(0); } }
@keyframes orb-title-in { from { opacity: 0; letter-spacing: 0.35em; } to { opacity: 1; letter-spacing: 0.08em; } }
@keyframes orb-kenburns { from { transform: scale(1) translate(0, 0); } to { transform: scale(1.12) translate(-1.5%, -1.5%); } }
@keyframes orb-gradient { 0% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } 100% { background-position: 0% 50%; } }
@keyframes orb-spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
@keyframes orb-float { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-5px); } }
@keyframes orb-pulse { 0%, 100% { box-shadow: 0 0 0 0 rgba(14,165,233,0.55); } 50% { box-shadow: 0 0 0 14px rgba(14,165,233,0); } }

/* ---------- HERO ---------- */
.orb-hero {
    position: relative;
    isolation: isolate;
    overflow: hidden;
    background: #0f172a;
    border-radius: 24px;
    padding: 64px 40px;
    text-align: center;
    color: #ffffff;
    margin-bottom: 28px;
}
.orb-hero::before {
    content: "";
    position: absolute;
    inset: 0;
    z-index: -2;
    /*HERO_BEFORE*/
}
.orb-hero::after {
    content: "";
    position: absolute;
    inset: 0;
    z-index: -1;
    /*HERO_AFTER*/
}
.orb-hero-content { position: relative; z-index: 1; }
.orb-hero-content > * { animation: orb-fade-up 0.8s ease backwards; }
.orb-hero-content > *:nth-child(1) { animation-delay: 0.05s; }
.orb-hero-content > *:nth-child(2) { animation-delay: 0.15s; }
.orb-hero-content > *:nth-child(3) { animation-delay: 0.25s; }
.orb-hero-content > *:nth-child(4) { animation-delay: 0.4s; }
.orb-hero-content > *:nth-child(5) { animation-delay: 0.55s; }

.orb-company {
    display: inline-flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 16px;
    font-weight: 700;
    letter-spacing: 0.14em;
    font-size: 0.95rem;
    text-transform: uppercase;
}
.orb-logo { height: 42px; width: auto; display: block; }
.orb-badge {
    display: inline-block;
    padding: 6px 16px;
    border-radius: 999px;
    background: rgba(255,255,255,0.15);
    border: 1px solid rgba(255,255,255,0.25);
    backdrop-filter: blur(4px);
    font-size: 0.85rem;
    letter-spacing: 0.04em;
    margin-bottom: 18px;
    animation: orb-fade-up 0.8s ease 0.1s backwards, orb-float 4s ease-in-out 1s infinite;
}
.orb-hero h1 {
    font-size: 3.6rem;
    margin: 0 0 6px 0;
    color: #ffffff;
    letter-spacing: 0.08em;
    animation: orb-title-in 1.2s ease 0.2s backwards;
}
.orb-sub { font-size: 1.05rem; opacity: 0.92; margin-bottom: 18px; }
.orb-desc {
    max-width: 720px;
    margin: 0 auto;
    font-size: 1.05rem;
    line-height: 1.7;
    opacity: 0.95;
}

/* cincin orbit dekoratif */
.orb-rings {
    position: absolute;
    right: -110px;
    top: 50%;
    width: 400px;
    height: 400px;
    margin-top: -200px;
    z-index: 0;
    pointer-events: none;
    opacity: 0.55;
}
.orb-ring {
    position: absolute;
    border: 1px solid rgba(255,255,255,0.35);
    border-radius: 50%;
}
.orb-ring.r1 { inset: 0; animation: orb-spin 26s linear infinite; }
.orb-ring.r2 { inset: 70px; animation: orb-spin 16s linear infinite reverse; }
.orb-ring i {
    position: absolute;
    top: -5px;
    left: 50%;
    width: 10px;
    height: 10px;
    margin-left: -5px;
    border-radius: 50%;
    background: #7dd3fc;
    box-shadow: 0 0 14px 2px #38bdf8;
}

/* ---------- SECTION ---------- */
.orb-section-title { text-align: center; margin: 40px 0 6px 0; font-size: 1.7rem; font-weight: 700; }
.orb-section-sub { text-align: center; opacity: 0.7; margin-bottom: 22px; }

.orb-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 16px; }
.orb-card {
    background: rgba(128,128,128,0.08);
    border: 1px solid rgba(128,128,128,0.25);
    border-radius: 16px;
    padding: 22px;
    transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
    animation: orb-fade-up 0.7s ease backwards;
}
.orb-card:hover {
    transform: translateY(-6px);
    border-color: #0ea5e9;
    box-shadow: 0 14px 30px rgba(14,165,233,0.18);
}
.orb-grid .orb-card:nth-child(1) { animation-delay: 0.05s; }
.orb-grid .orb-card:nth-child(2) { animation-delay: 0.18s; }
.orb-grid .orb-card:nth-child(3) { animation-delay: 0.31s; }
.orb-card .icon { font-size: 2rem; margin-bottom: 8px; display: inline-block; transition: transform 0.3s ease; }
.orb-card:hover .icon { transform: scale(1.2) rotate(-6deg); }
.orb-card h3 { margin: 0 0 8px 0; font-size: 1.1rem; }
.orb-card p { margin: 0; font-size: 0.93rem; line-height: 1.6; opacity: 0.85; }

.orb-step-num {
    width: 36px; height: 36px; border-radius: 50%;
    background: #1e3a8a; color: #ffffff;
    display: flex; align-items: center; justify-content: center;
    font-weight: 700; margin-bottom: 10px;
    transition: transform 0.3s ease, background 0.3s ease;
}
.orb-card:hover .orb-step-num { transform: scale(1.15); background: #0ea5e9; }

.orb-examples .orb-example {
    background: rgba(14,165,233,0.10);
    border-left: 4px solid #0ea5e9;
    border-radius: 8px;
    padding: 12px 16px;
    margin-bottom: 10px;
    font-size: 0.95rem;
    transition: transform 0.25s ease, background 0.25s ease;
    animation: orb-slide-in 0.6s ease backwards;
}
.orb-examples .orb-example:hover { transform: translateX(8px); background: rgba(14,165,233,0.18); }
.orb-examples .orb-example:nth-child(1) { animation-delay: 0.05s; }
.orb-examples .orb-example:nth-child(2) { animation-delay: 0.15s; }
.orb-examples .orb-example:nth-child(3) { animation-delay: 0.25s; }
.orb-examples .orb-example:nth-child(4) { animation-delay: 0.35s; }

.orb-note { text-align: center; opacity: 0.6; font-size: 0.82rem; margin-top: 36px; line-height: 1.7; }

/* ---------- TOMBOL MULAI ---------- */
div.stButton > button { transition: transform 0.2s ease, box-shadow 0.2s ease; }
div.stButton > button:hover { transform: translateY(-3px); box-shadow: 0 10px 24px rgba(14,165,233,0.35); }
div.stButton > button[kind="primary"],
div.stButton > button[data-testid="stBaseButton-primary"] { animation: orb-pulse 2.4s ease-in-out infinite; }

/* ---------- MUNCUL SAAT DI-SCROLL (browser yang mendukung) ---------- */
@supports (animation-timeline: view()) {
    .orb-grid .orb-card,
    .orb-examples .orb-example {
        animation-timeline: view();
        animation-range: entry 0% entry 70%;
        animation-delay: 0s !important;
        animation-duration: auto;
    }
}

/* ---------- RESPONSIF ---------- */
@media (max-width: 700px) {
    .orb-hero { padding: 44px 20px; }
    .orb-hero h1 { font-size: 2.6rem; }
    .orb-rings { display: none; }
}

/* ---------- HORMATI PENGATURAN "KURANGI GERAKAN" ---------- */
@media (prefers-reduced-motion: reduce) {
    .orb-hero::before, .orb-ring, .orb-badge, .orb-hero h1,
    .orb-hero-content > *, .orb-card, .orb-example,
    div.stButton > button { animation: none !important; transition: none !important; }
}
</style>
"""


def _build_css() -> str:
    image = _image_data_uri(BACKGROUND_IMAGE, 1600, False)

    if image:
        before = (
            f'background-image: url("{image}"); background-size: cover; '
            "background-position: center; animation: orb-kenburns 26s ease-in-out infinite alternate;"
        )
        # lapisan gelap agar teks tetap terbaca di atas foto
        after = (
            "background: linear-gradient(135deg, rgba(15,23,42,0.84) 0%, "
            "rgba(30,58,138,0.66) 60%, rgba(14,165,233,0.40) 100%);"
        )
    else:
        before = (
            "background: linear-gradient(135deg, #0f172a, #1e3a8a, #0ea5e9, #1e3a8a, #0f172a); "
            "background-size: 300% 300%; animation: orb-gradient 16s ease infinite;"
        )
        after = "background: none;"

    css = _CSS_TEMPLATE.replace("/*HERO_BEFORE*/", before).replace("/*HERO_AFTER*/", after)
    return _html(css)


# =========================================================
# KONTEN
# =========================================================

def _hero_html() -> str:
    logo = _image_data_uri(LOGO_IMAGE, 400, True)
    company = html.escape(COMPANY_NAME.strip())

    company_block = ""
    if logo or company:
        logo_tag = f'<img class="orb-logo" src="{logo}" alt="logo">' if logo else ""
        name_tag = f"<span>{company}</span>" if company else ""
        company_block = f'<div class="orb-company">{logo_tag}{name_tag}</div>'

    return _html(f"""
<div class="orb-hero">
    <div class="orb-rings"><span class="orb-ring r1"><i></i></span><span class="orb-ring r2"><i></i></span></div>
    <div class="orb-hero-content">
        <div>{company_block}</div>
        <div class="orb-badge">🛰️ AI AGENT UNTUK ADMIN &amp; ANALISA DATA</div>
        <h1>ORBIT</h1>
        <div class="orb-sub">Operational Records &amp; Business Intelligence Technology</div>
        <div class="orb-desc">
            Tanyakan apa saja tentang dokumen dan data project Anda dalam bahasa Indonesia.
            ORBIT membaca PDF dan Excel, menghitung angkanya secara akurat,
            lalu menjawab lengkap dengan sumber file-nya.
        </div>
    </div>
</div>
""")


FEATURES_HTML = _html("""
<div class="orb-section-title">Apa yang bisa dilakukan ORBIT?</div>
<div class="orb-section-sub">Satu tempat untuk mencari informasi dan menganalisis data operasional</div>
<div class="orb-grid">
    <div class="orb-card">
        <div class="icon">📄</div>
        <h3>Tanya Dokumen PDF</h3>
        <p>Cari isi quotation, kontrak, dan dokumen lain tanpa membuka satu per satu.
        Jawaban disertai nama file dan halaman.</p>
    </div>
    <div class="orb-card">
        <div class="icon">📊</div>
        <h3>Analisis Excel Akurat</h3>
        <p>Total, rata-rata, rekap per kategori, ranking, dan filter dihitung oleh Pandas,
        sehingga angkanya bukan tebakan AI.</p>
    </div>
    <div class="orb-card">
        <div class="icon">🔗</div>
        <h3>Data Lintas File</h3>
        <p>List Project, Periode Project, dan Schema Utility dihubungkan lewat WBS,
        jadi satu pertanyaan bisa memakai ketiganya.</p>
    </div>
</div>
""")


STEPS_HTML = _html("""
<div class="orb-section-title">Cara kerja</div>
<div class="orb-section-sub">Tiga langkah dari pertanyaan sampai jawaban</div>
<div class="orb-grid">
    <div class="orb-card">
        <div class="orb-step-num">1</div>
        <h3>Ajukan pertanyaan</h3>
        <p>Tulis seperti bertanya pada rekan kerja, misalnya jumlah project per wilayah
        atau isi penawaran tertentu.</p>
    </div>
    <div class="orb-card">
        <div class="orb-step-num">2</div>
        <h3>ORBIT memilih sumber</h3>
        <p>ORBIT menentukan apakah jawabannya ada di Excel, di dokumen PDF,
        atau perlu keduanya.</p>
    </div>
    <div class="orb-card">
        <div class="orb-step-num">3</div>
        <h3>Terima jawaban + sumber</h3>
        <p>Hasil tampil sebagai ringkasan dan tabel, lengkap dengan file asal data
        untuk Anda verifikasi.</p>
    </div>
</div>
""")


EXAMPLES_HTML = _html("""
<div class="orb-section-title">Contoh pertanyaan</div>
<div class="orb-section-sub">Beberapa ide untuk memulai</div>
<div class="orb-examples">
    <div class="orb-example">📊 Berapa jumlah project per Region?</div>
    <div class="orb-example">📊 Kontrak mana saja yang berakhir pada tahun 2027?</div>
    <div class="orb-example">📊 Berapa rincian Rp/kWh untuk project A?</div>
    <div class="orb-example">📄 Apa isi rincian penawaran Danone Sukabumi?</div>
</div>
""")


def _note_html() -> str:
    company = html.escape(COMPANY_NAME.strip())
    copyright_line = f"© {datetime.now().year} {company}<br>" if company else ""
    return _html(f"""
<div class="orb-note">
    {copyright_line}ORBIT adalah asisten AI. Verifikasi angka penting pada file sumber yang ditampilkan.
</div>
""")


# =========================================================
# TAMPILAN
# =========================================================

def _start_button(key: str) -> None:
    _, middle, _ = st.columns([1, 1.2, 1])
    with middle:
        if st.button("🚀 Mulai Gunakan ORBIT", type="primary", width="stretch", key=key):
            st.session_state.started = True
            st.rerun()


def show_landing() -> None:
    """Tampilkan landing page. Panggil st.stop() setelahnya di file utama."""
    st.markdown(_build_css(), unsafe_allow_html=True)
    st.markdown(_hero_html(), unsafe_allow_html=True)
    _start_button("start_top")

    st.markdown(FEATURES_HTML, unsafe_allow_html=True)
    st.markdown(STEPS_HTML, unsafe_allow_html=True)
    st.markdown(EXAMPLES_HTML, unsafe_allow_html=True)

    st.write("")
    _start_button("start_bottom")
    st.markdown(_note_html(), unsafe_allow_html=True)