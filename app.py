import io
import re
import uuid
import secrets

import gspread
import pandas as pd
import streamlit as st
from google.oauth2.service_account import Credentials
from google.oauth2.credentials import Credentials as UserCredentials
from google_auth_oauthlib.flow import Flow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload

# =========================================================
# PENGATURAN HALAMAN DAN DESAIN
# =========================================================
st.set_page_config(
    page_title="Nyam.Yuk | Kuliner",
    page_icon="🍜",
    layout="wide"
)

st.markdown("""
<style>
.stApp { background-color: #FFF9F0; }
[data-testid="stSidebar"] { background-color: #F7E5CF; }
.main-title { color: #C66A28; font-size: 42px; font-weight: 800; }
.subtitle { color: #795438; font-size: 18px; }
.section-title { color: #C66A28; font-size: 30px; font-weight: bold; }
div.stButton > button, div.stFormSubmitButton > button {
    background-color: #D97732; color: white; border-radius: 10px; border: none;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# KONFIGURASI DAN KONEKSI GOOGLE
# =========================================================
HEADER_PRODUK = ["ID", "Nama Produk", "Kategori", "Harga", "Deskripsi", "Foto"]
HEADER_TAHAPAN = ["Tahap", "Bagian", "Isi"]


def hubungkan_google():
    # Google Sheets menggunakan service account.
    info = dict(st.secrets["gcp_service_account"])
    spreadsheet_id = str(info.pop("spreadsheet_id", "")).strip()
    drive_folder_id = str(info.pop("drive_folder_id", "")).strip()

    if not spreadsheet_id:
        raise ValueError("spreadsheet_id belum diisi di Streamlit Secrets.")
    if not drive_folder_id:
        raise ValueError("drive_folder_id belum diisi di Streamlit Secrets.")

    scopes_sheets = ["https://www.googleapis.com/auth/spreadsheets"]
    sheets_credentials = Credentials.from_service_account_info(
        info, scopes=scopes_sheets
    )
    client = gspread.authorize(sheets_credentials)
    spreadsheet = client.open_by_key(spreadsheet_id)

    nama_worksheet = [ws.title for ws in spreadsheet.worksheets()]
    if "Produk" in nama_worksheet:
        sheet_produk = spreadsheet.worksheet("Produk")
    elif "Sheet1" in nama_worksheet:
        sheet_produk = spreadsheet.worksheet("Sheet1")
    else:
        sheet_produk = spreadsheet.add_worksheet(
            title="Produk", rows=1000, cols=len(HEADER_PRODUK)
        )
    if not sheet_produk.row_values(1):
        sheet_produk.append_row(HEADER_PRODUK)

    if "Tahapan" in nama_worksheet:
        sheet_tahapan = spreadsheet.worksheet("Tahapan")
    else:
        sheet_tahapan = spreadsheet.add_worksheet(
            title="Tahapan", rows=1000, cols=len(HEADER_TAHAPAN)
        )
    if not sheet_tahapan.row_values(1):
        sheet_tahapan.append_row(HEADER_TAHAPAN)

    # Google Drive menggunakan OAuth akun Google pribadi.
    oauth = st.secrets["google_oauth"]
    drive_scopes = ["https://www.googleapis.com/auth/drive"]
    refresh_token = str(oauth.get("refresh_token", "")).strip()
    drive_credentials = None

    if refresh_token:
        drive_credentials = UserCredentials(
            token=None,
            refresh_token=refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=oauth["client_id"],
            client_secret=oauth["client_secret"],
            scopes=drive_scopes,
        )
        drive_credentials.refresh(Request())

    elif "code" in st.query_params:
        # Callback diproses tanpa PKCE; state dipulihkan dari URL callback.
        state = str(st.query_params.get("state", ""))
        code = str(st.query_params.get("code", ""))
        if not state or not code:
            st.error("Data balasan Google tidak lengkap. Silakan hubungkan ulang.")
            st.stop()

        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": oauth["client_id"],
                    "client_secret": oauth["client_secret"],
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                }
            },
            scopes=drive_scopes,
            state=state,
            redirect_uri=oauth["redirect_uri"],
            autogenerate_code_verifier=False,
        )
        try:
            flow.fetch_token(code=code)
            token_baru = flow.credentials.refresh_token
            st.query_params.clear()
            if token_baru:
                st.success("Otorisasi Google berhasil!")
                st.write("Salin refresh token ini ke Streamlit Secrets:")
                st.code(token_baru)
                st.info(
                    'Tambahkan baris refresh_token = "TOKEN_KAMU" '
                    "di dalam bagian [google_oauth]."
                )
            else:
                st.error(
                    "Google tidak mengirim refresh token. Cabut akses aplikasi "
                    "Nyam.Yuk dari akun Google, lalu ulangi proses Hubungkan Google Drive."
                )
        except Exception as e:
            st.query_params.clear()
            st.error("Otorisasi Google gagal. Periksa detail berikut:")
            st.code(str(e))
        st.stop()

    elif mode == "Halaman Admin":
        # State acak dipakai untuk mengaitkan callback dengan permintaan login.
        # PKCE dimatikan untuk alur web server ini agar tidak membutuhkan
        # code_verifier lintas sesi Streamlit.
        oauth_state = secrets.token_urlsafe(32)
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": oauth["client_id"],
                    "client_secret": oauth["client_secret"],
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                }
            },
            scopes=drive_scopes,
            redirect_uri=oauth["redirect_uri"],
            autogenerate_code_verifier=False,
        )
        url, _ = flow.authorization_url(
            access_type="offline",
            prompt="consent",
            state=oauth_state,
        )
        st.warning("Hubungkan akun Google untuk mengaktifkan upload foto.")
        st.link_button("Hubungkan Google Drive", url)

    drive = None
    if drive_credentials:
        drive = build(
            "drive", "v3",
            credentials=drive_credentials,
            cache_discovery=False,
        )

    return sheet_produk, sheet_tahapan, drive, drive_folder_id


def baca_produk(sheet_produk):
    """Baca produk dan normalkan judul kolom, termasuk huruf kapital/typo lama."""
    semua_baris = sheet_produk.get_all_values()
    if len(semua_baris) <= 1:
        return pd.DataFrame(columns=HEADER_PRODUK)

    header_asli = [str(x).strip() for x in semua_baris[0]]
    alias = {
        "id": "ID",
        "nama produk": "Nama Produk",
        "namaproduk": "Nama Produk",
        "kategori": "Kategori",
        "harga": "Harga",
        "deskripsi": "Deskripsi",
        "dekripsi": "Deskripsi",
        "foto": "Foto",
    }

    indeks = {}
    for nomor, nama_kolom in enumerate(header_asli):
        kunci = nama_kolom.casefold().replace("_", " ").strip()
        tujuan = alias.get(kunci)
        if tujuan:
            indeks[tujuan] = nomor

    hasil = []
    for baris in semua_baris[1:]:
        if not any(str(nilai).strip() for nilai in baris):
            continue
        item = {}
        for kolom in HEADER_PRODUK:
            posisi = indeks.get(kolom)
            item[kolom] = baris[posisi] if posisi is not None and posisi < len(baris) else ""
        hasil.append(item)

    return pd.DataFrame(hasil, columns=HEADER_PRODUK)


def upload_foto(file, drive, folder_id):
    if file is None:
        return ""

    isi_file = file.getvalue()
    metadata = {
        "name": f"{uuid.uuid4().hex}_{file.name}",
        "parents": [folder_id]
    }
    media = MediaIoBaseUpload(
        io.BytesIO(isi_file),
        mimetype=file.type or "application/octet-stream",
        resumable=True
    )
    hasil = drive.files().create(
        body=metadata,
        media_body=media,
        fields="id"
    ).execute()

    file_id = hasil["id"]
    drive.permissions().create(
        fileId=file_id,
        body={"type": "anyone", "role": "reader"},
        fields="id"
    ).execute()
    return f"https://drive.google.com/thumbnail?id={file_id}&sz=w1000"


def url_foto_tampil(url):
    """Ubah tautan berbagi Google Drive menjadi URL gambar thumbnail."""
    url = str(url or "").strip()
    if not url:
        return ""
    if "drive.google.com" in url:
        cocok = re.search(r"(?:[?&]id=|/d/)([A-Za-z0-9_-]+)", url)
        if cocok:
            return f"https://drive.google.com/thumbnail?id={cocok.group(1)}&sz=w1000"
    return url


def simpan_produk(sheet_produk, data):
    sheet_produk.append_row(data, value_input_option="USER_ENTERED")


def simpan_tahapan(sheet_tahapan, tahap, bagian, isi):
    semua = sheet_tahapan.get_all_values()
    # Baris pertama adalah header. Cari pasangan tahap dan bagian.
    for nomor_baris, baris in enumerate(semua[1:], start=2):
        nilai_tahap = baris[0] if len(baris) > 0 else ""
        nilai_bagian = baris[1] if len(baris) > 1 else ""
        if nilai_tahap == tahap and nilai_bagian == bagian:
            sheet_tahapan.update(
                range_name=f"A{nomor_baris}:C{nomor_baris}",
                values=[[tahap, bagian, isi]]
            )
            return
    sheet_tahapan.append_row([tahap, bagian, isi])


def baca_isi_tahapan(sheet_tahapan, tahap, bagian):
    for baris in sheet_tahapan.get_all_values()[1:]:
        if len(baris) >= 3 and baris[0] == tahap and baris[1] == bagian:
            return baris[2]
    return ""


# =========================================================
# NAVIGASI UTAMA
# =========================================================
st.sidebar.markdown(
    "<h1 style='color:#C66A28;'>🍜 Nyam.Yuk</h1>",
    unsafe_allow_html=True
)
st.sidebar.caption("Teman Kuliner Favoritmu")
st.sidebar.divider()

mode = st.sidebar.radio(
    "Pilih Halaman",
    ["Halaman Publik", "Halaman Admin"]
)

# =========================================================
# KONEKSI DATABASE
# =========================================================
try:
    sheet_produk, sheet_tahapan, drive, drive_folder_id = hubungkan_google()
    database_aktif = True
    pesan_database = ""
except Exception as e:
    database_aktif = False
    pesan_database = str(e)
    sheet_produk = sheet_tahapan = drive = drive_folder_id = None


# =========================================================
# HALAMAN PUBLIK
# =========================================================
if mode == "Halaman Publik":
    st.markdown(
        '<p class="main-title">Selamat Datang di Nyam.Yuk!</p>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<p class="subtitle">Temukan makanan dan minuman favoritmu di sini.</p>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns([1.2, 1])
    with col1:
        st.markdown("### 🍽️ Nikmati Kelezatan Setiap Hari")
        st.write(
            "Nyam.Yuk hadir dengan berbagai pilihan makanan dan minuman "
            "yang lezat, praktis, serta ramah di kantong."
        )
        st.write(
            "Temukan menu favoritmu dan nikmati pengalaman kuliner "
            "bersama Nyam.Yuk!"
        )
    with col2:
        st.image(
            "https://images.unsplash.com/photo-1547592180-85f173990554"
            "?auto=format&fit=crop&w=1000&q=85",
            use_container_width=True
        )

    st.divider()
    st.markdown(
        '<p class="section-title">Tentang Nyam.Yuk</p>',
        unsafe_allow_html=True
    )
    st.write(
        "Nyam.Yuk merupakan usaha kuliner yang menyediakan berbagai "
        "pilihan makanan dan minuman dengan cita rasa lezat dan harga "
        "yang terjangkau."
    )

    st.divider()
    st.markdown(
        '<p class="section-title">Menu Kami</p>',
        unsafe_allow_html=True
    )

    if database_aktif:
        df = baca_produk(sheet_produk)
        if df.empty:
            st.info("Menu belum ditambahkan. Admin dapat menambahkan produk melalui Halaman Admin.")
        else:
            pilihan_kategori = ["Semua Menu"] + sorted(
                [str(x) for x in df["Kategori"].dropna().unique() if str(x).strip()]
            )
            kategori = st.selectbox("Pilih kategori menu", pilihan_kategori)
            if kategori != "Semua Menu":
                df = df[df["Kategori"].astype(str) == kategori]

            for awal in range(0, len(df), 3):
                kolom = st.columns(3)
                for kolom_ui, (_, produk) in zip(kolom, df.iloc[awal:awal + 3].iterrows()):
                    with kolom_ui:
                        with st.container(border=True):
                            foto = str(produk.get("Foto", "") or "").strip()
                            if foto:
                                st.image(url_foto_tampil(foto), use_container_width=True)
                            st.subheader(str(produk.get("Nama Produk", "")))
                            st.caption(str(produk.get("Kategori", "")))
                            try:
                                harga = float(produk.get("Harga", 0) or 0)
                                st.markdown(f"**Rp{harga:,.0f}**".replace(",", "."))
                            except (ValueError, TypeError):
                                st.markdown(f"**{produk.get('Harga', '')}**")
                            deskripsi = str(produk.get("Deskripsi", "") or "")
                            if deskripsi:
                                st.write(deskripsi)
    else:
        st.error("Koneksi database belum berhasil.")
        st.code(pesan_database)
        st.info("Menu belum dapat ditampilkan karena database belum terhubung.")

    st.divider()
    st.markdown(
        '<p class="section-title">Mengapa Nyam.Yuk?</p>',
        unsafe_allow_html=True
    )
    a, b, c = st.columns(3)
    a.markdown("### 🍜")
    a.write("Pilihan menu beragam")
    b.markdown("### ❤️")
    b.write("Rasa yang menggugah selera")
    c.markdown("### 💰")
    c.write("Harga terjangkau")

    st.divider()
    st.markdown(
        "<h3 style='text-align:center;color:#C66A28;'>"
        "Nyam.Yuk — Yuk, Nikmati Kelezatannya!</h3>",
        unsafe_allow_html=True
    )
    st.markdown(
        "<p style='text-align:center;color:#98765A;'>"
        "© Nyam.Yuk | Website Usaha Kuliner</p>",
        unsafe_allow_html=True
    )


# =========================================================
# HALAMAN ADMIN
# =========================================================
elif mode == "Halaman Admin":
    st.markdown(
        '<p class="main-title">Admin Nyam.Yuk</p>',
        unsafe_allow_html=True
    )

    admin_password = st.secrets.get("ADMIN_PASSWORD", st.secrets.get("admin_password", ""))
    if not admin_password:
        st.error("ADMIN_PASSWORD belum diatur pada Streamlit Secrets.")
        st.stop()

    if not st.session_state.get("admin_login", False):
        st.subheader("Login Pemilik Nyam.Yuk")
        with st.form("login_form"):
            password = st.text_input("Password Admin", type="password")
            masuk = st.form_submit_button("Masuk")
        if masuk:
            if password == admin_password:
                st.session_state.admin_login = True
                st.rerun()
            else:
                st.error("Password yang kamu masukkan salah.")
        st.stop()

    st.success("Berhasil masuk sebagai Admin.")
    if st.sidebar.button("Logout"):
        st.session_state.admin_login = False
        st.rerun()

    if not database_aktif:
        st.error("Koneksi database belum berhasil.")
        st.code(pesan_database)
        st.info("Periksa konfigurasi Google Sheets, Google Drive, dan Secrets.")
        st.stop()

    tahapan = {
        "Perencanaan Usaha": [
            "Konsep usaha", "Target konsumen", "Jenis produk", "Strategi penjualan"
        ],
        "Perencanaan Modal": [
            "Modal awal", "Biaya operasional", "Sumber pendanaan"
        ],
        "Persiapan Produk": [
            "Daftar menu", "Resep", "Bahan baku", "HPP", "Harga jual"
        ],
        "Persiapan Operasional": [
            "Peralatan", "Bahan baku", "Kemasan", "Tempat usaha"
        ],
        "Pelaksanaan Penjualan": [
            "Produksi", "Pesanan", "Transaksi", "Stok"
        ],
        "Pengelolaan Keuangan": [
            "Omzet", "Biaya", "Keuntungan", "Arus kas"
        ],
        "Evaluasi Usaha": [
            "Menu terlaris", "Keuntungan", "Pengeluaran", "Perkembangan penjualan"
        ],
        "Pengembangan Usaha": [
            "Rencana pengembangan", "Inovasi produk",
            "Strategi pemasaran", "Target usaha"
        ]
    }

    halaman = st.sidebar.selectbox(
        "Navigasi Pengelolaan Usaha",
        ["Dashboard", "Kelola Produk"] + list(tahapan.keys())
    )

    if halaman == "Dashboard":
        st.title("Dashboard Nyam.Yuk")
        df = baca_produk(sheet_produk)
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Menu", len(df))
        c2.metric("Kategori Menu", df["Kategori"].nunique() if not df.empty else 0)
        c3.metric("Tahapan Usaha", "8")
        st.divider()
        st.subheader("Delapan Tahapan Usaha")
        for nomor, nama in enumerate(tahapan.keys(), start=1):
            st.write(f"**Tahap {nomor} — {nama}**")

    elif halaman == "Kelola Produk":
        st.title("Kelola Menu dan Produk")
        st.write("Tambahkan produk dan unggah foto sendiri. Produk yang disimpan akan tampil di halaman publik.")

        with st.form("form_tambah_produk", clear_on_submit=True):
            st.subheader("Tambah Produk")
            nama = st.text_input("Nama Produk")
            kategori = st.selectbox("Kategori", ["Makanan", "Minuman", "Dessert", "Lainnya"])
            harga = st.number_input("Harga Jual (Rp)", min_value=0, step=1000)
            deskripsi = st.text_area("Deskripsi Produk")
            foto = st.file_uploader(
                "Unggah Foto Produk",
                type=["jpg", "jpeg", "png", "webp"]
            )
            simpan = st.form_submit_button("Simpan Produk")

        if simpan:
            if not nama.strip():
                st.error("Nama produk harus diisi.")
            else:
                with st.spinner("Menyimpan produk..."):
                    url_foto = upload_foto(foto, drive, drive_folder_id) if foto else ""
                    id_produk = uuid.uuid4().hex[:10]
                    simpan_produk(
                        sheet_produk,
                        [id_produk, nama.strip(), kategori, int(harga), deskripsi.strip(), url_foto]
                    )
                st.success("Produk berhasil disimpan.")
                st.rerun()

        st.divider()
        st.subheader("Daftar Produk")
        df = baca_produk(sheet_produk)
        if df.empty:
            st.info("Belum ada produk.")
        else:
            for _, produk in df.iterrows():
                with st.container(border=True):
                    kiri, tengah, kanan = st.columns([1, 3, 1])
                    with kiri:
                        if str(produk.get("Foto", "")).strip():
                            st.image(url_foto_tampil(produk["Foto"]), use_container_width=True)
                    with tengah:
                        st.markdown(f"**{produk['Nama Produk']}**")
                        st.caption(f"{produk['Kategori']} • Rp{produk['Harga']}")
                        st.write(str(produk.get("Deskripsi", "") or ""))
                    with kanan:
                        if st.button("Hapus", key=f"hapus_{produk['ID']}"):
                            semua = sheet_produk.get_all_records()
                            for nomor_baris, data in enumerate(semua, start=2):
                                if str(data.get("ID", "")) == str(produk["ID"]):
                                    sheet_produk.delete_rows(nomor_baris)
                                    break
                            st.success("Produk dihapus.")
                            st.rerun()

    else:
        nomor = list(tahapan.keys()).index(halaman) + 1
        st.title(f"Tahap {nomor} — {halaman}")
        with st.form(f"form_tahap_{nomor}"):
            nilai_baru = {}
            for item in tahapan[halaman]:
                nilai_baru[item] = st.text_area(
                    item,
                    value=baca_isi_tahapan(sheet_tahapan, halaman, item),
                    placeholder=f"Tuliskan informasi {item}...",
                    key=f"isi_{nomor}_{item}"
                )
            simpan_tahap = st.form_submit_button("Simpan Tahap")
        if simpan_tahap:
            for item, isi in nilai_baru.items():
                simpan_tahapan(sheet_tahapan, halaman, item, isi)
            st.success("Data tahapan berhasil disimpan ke Google Sheets.")
