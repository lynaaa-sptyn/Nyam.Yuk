
import streamlit as st
import gspread
import pandas as pd
import uuid
import io

from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload

# ==========================================
# PENGATURAN WEBSITE
# ==========================================

st.set_page_config(
    page_title="Nyam.Yuk | Kuliner",
    page_icon="🍜",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #FFF9F0;
}
[data-testid="stSidebar"] {
    background-color: #F7E5CF;
}
.main-title {
    color: #C66A28;
    font-size: 40px;
    font-weight: 800;
}
.section-title {
    color: #C66A28;
    font-size: 28px;
    font-weight: bold;
}
div.stButton > button {
    background-color: #D97732;
    color: white;
    border-radius: 10px;
    border: none;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# KONEKSI GOOGLE SHEETS DAN DRIVE
# ==========================================

@st.cache_resource
def koneksi_google():

    info = dict(st.secrets["gcp_service_account"])

    credentials = Credentials.from_service_account_info(
        info,
        scopes=[
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]
    )

    gc = gspread.authorize(credentials)

    spreadsheet = gc.open_by_key(info["spreadsheet_id"])

    drive = build(
        "drive",
        "v3",
        credentials=credentials,
        cache_discovery=False
    )

    return spreadsheet, drive


# ==========================================
# MENYIAPKAN DATABASE
# ==========================================

def siapkan_database(spreadsheet):

    try:
        produk = spreadsheet.worksheet("Sheet1")
    except Exception:
        try:
            produk = spreadsheet.worksheet("Produk")
        except Exception:
            produk = spreadsheet.add_worksheet(
                title="Produk",
                rows=1000,
                cols=6
            )

    if not produk.row_values(1):
        produk.append_row([
            "ID", "Nama Produk", "Kategori",
            "Harga", "Deskripsi", "Foto"
        ])

    try:
        tahapan = spreadsheet.worksheet("Tahapan")
    except Exception:
        tahapan = spreadsheet.add_worksheet(
            title="Tahapan",
            rows=500,
            cols=3
        )
        tahapan.append_row(["Tahap", "Bagian", "Isi"])

    return produk, tahapan


# ==========================================
# MEMBACA DATA PRODUK
# ==========================================

def baca_produk(sheet):

    data = sheet.get_all_records()

    if not data:
        return pd.DataFrame(
            columns=[
                "ID", "Nama Produk", "Kategori",
                "Harga", "Deskripsi", "Foto"
            ]
        )

    return pd.DataFrame(data)


# ==========================================
# UPLOAD FOTO KE GOOGLE DRIVE
# ==========================================

def upload_foto(drive, file, folder_id):

    media = MediaIoBaseUpload(
        io.BytesIO(file.getvalue()),
        mimetype=file.type,
        resumable=True
    )

    hasil = drive.files().create(
        body={
            "name": file.name,
            "parents": [folder_id]
        },
        media_body=media,
        fields="id"
    ).execute()

    file_id = hasil["id"]

    drive.permissions().create(
        fileId=file_id,
        body={"type": "anyone", "role": "reader"}
    ).execute()

    return f"https://drive.google.com/uc?export=view&id={file_id}"


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.markdown(
    "<h1 style='color:#C66A28;'>Nyam.Yuk</h1>",
    unsafe_allow_html=True
)

st.sidebar.caption("Teman Kuliner Favoritmu")
st.sidebar.divider()

mode = st.sidebar.radio(
    "Pilih Halaman",
    ["Halaman Publik", "Halaman Admin"]
)


# ==========================================
# KONEKSI DATABASE
# ==========================================

try:
    spreadsheet, drive = koneksi_google()
    sheet_produk, sheet_tahapan = siapkan_database(spreadsheet)
    database_aktif = True

except Exception as e:
    database_aktif = False
    st.error("Koneksi database belum berhasil.")
    st.error(str(e))
    st.info(
        "Periksa kembali Google Sheets, Google Drive, "
        "dan pengaturan Secrets Streamlit."
    )


# ==========================================
# HALAMAN PUBLIK
# ==========================================

if mode == "Halaman Publik":

    st.markdown(
        '<p class="main-title">Selamat Datang di Nyam.Yuk!</p>',
        unsafe_allow_html=True
    )

    st.write(
        "Temukan makanan dan minuman favoritmu "
        "bersama Nyam.Yuk."
    )

    st.divider()

    st.markdown(
        '<p class="section-title">Menu Kami</p>',
        unsafe_allow_html=True
    )

    if database_aktif:

        df = baca_produk(sheet_produk)

        kategori = st.selectbox(
            "Pilih kategori",
            ["Semua Menu", "Makanan", "Minuman"]
        )

        if kategori != "Semua Menu":
            df = df[df["Kategori"] == kategori]

        if df.empty:
            st.info(
                "Belum ada produk. "
                "Admin dapat menambahkan menu melalui halaman Admin."
            )

        else:

            kolom = st.columns(3)

            for i, (_, produk) in enumerate(df.iterrows()):

                with kolom[i % 3]:

                    if produk["Foto"]:
                        try:
                            st.image(
                                produk["Foto"],
                                use_container_width=True
                            )
                        except Exception:
                            st.warning("Foto tidak dapat ditampilkan.")

                    st.subheader(str(produk["Nama Produk"]))

                    st.write(
                        f"Kategori: {produk['Kategori']}"
                    )

                    st.write(
                        f"Harga: Rp{int(produk['Harga']):,}".replace(",", ".")
                    )

                    if produk["Deskripsi"]:
                        st.write(produk["Deskripsi"])

                    st.divider()

    else:
        st.warning("Menu belum dapat ditampilkan karena database belum terhubung.")

    st.markdown(
        "<h3 style='text-align:center;color:#C66A28;'>"
        "Nyam.Yuk — Yuk, Nikmati Kelezatannya!"
        "</h3>",
        unsafe_allow_html=True
    )


# ==========================================
# HALAMAN ADMIN
# ==========================================

elif mode == "Halaman Admin":

    st.markdown(
        '<p class="main-title">Admin Nyam.Yuk</p>',
        unsafe_allow_html=True
    )

    try:
        admin_password = st.secrets["ADMIN_PASSWORD"]
    except Exception:
        admin_password = "GantiPassword123!"

    if not st.session_state.get("admin_login", False):

        st.subheader("Login Pemilik Nyam.Yuk")

        with st.form("login_form"):

            password = st.text_input(
                "Password Admin",
                type="password"
            )

            masuk = st.form_submit_button("Masuk")

        if masuk:

            if password == admin_password:
                st.session_state.admin_login = True
                st.rerun()

            else:
                st.error("Password yang kamu masukkan salah.")

    else:

        st.success("Berhasil masuk sebagai Admin.")

        if st.sidebar.button("Logout"):
            st.session_state.admin_login = False
            st.rerun()

        halaman = st.sidebar.selectbox(
            "Navigasi Pengelolaan Usaha",
            [
                "Dashboard",
                "Kelola Produk",
                "Perencanaan Usaha",
                "Perencanaan Modal",
                "Persiapan Produk",
                "Persiapan Operasional",
                "Pelaksanaan Penjualan",
                "Pengelolaan Keuangan",
                "Evaluasi Usaha",
                "Pengembangan Usaha"
            ]
        )

        # ==================================
        # DASHBOARD
        # ==================================

        if halaman == "Dashboard":

            st.title("Dashboard Nyam.Yuk")

            df = baca_produk(sheet_produk)

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Menu", len(df))
            col2.metric("Kategori Menu", df["Kategori"].nunique() if not df.empty else 0)
            col3.metric("Status Website", "Aktif")

            st.divider()

            st.write("Selamat datang di pusat pengelolaan usaha Nyam.Yuk.")

        # ==================================
        # KELOLA PRODUK
        # ==================================

        elif halaman == "Kelola Produk":

            st.title("Kelola Menu Nyam.Yuk")

            tab1, tab2, tab3 = st.tabs([
                "Tambah Produk",
                "Edit Produk",
                "Hapus Produk"
            ])

            with tab1:

                st.subheader("Tambahkan Menu Baru")

                with st.form("form_tambah_produk"):

                    nama = st.text_input("Nama Produk")

                    kategori = st.selectbox(
                        "Kategori",
                        ["Makanan", "Minuman"]
                    )

                    harga = st.number_input(
                        "Harga Produk (Rp)",
                        min_value=0,
                        step=1000
                    )

                    deskripsi = st.text_area("Deskripsi Produk")

                    foto = st.file_uploader(
                        "Upload Foto Produk",
                        type=["jpg", "jpeg", "png", "webp"]
                    )

                    simpan = st.form_submit_button("Simpan Produk")

                if simpan:

                    if not nama:
                        st.warning("Nama produk harus diisi.")

                    elif harga <= 0:
                        st.warning("Harga produk harus lebih dari nol.")

                    else:

                        try:

                            link_foto = ""

                            if foto is not None:
                                folder_id = st.secrets[
                                    "gcp_service_account"
                                ]["drive_folder_id"]

                                link_foto = upload_foto(
                                    drive,
                                    foto,
                                    folder_id
                                )

                            sheet_produk.append_row([
                                str(uuid.uuid4())[:8],
                                nama,
                                kategori,
                                int(harga),
                                deskripsi,
                                link_foto
                            ])

                            st.success("Produk berhasil ditambahkan!")
                            st.rerun()

                        except Exception as e:
                            st.error(f"Gagal menyimpan produk: {e}")

            with tab2:

                st.subheader("Edit Data Produk")

                df = baca_produk(sheet_produk)

                if df.empty:
                    st.info("Belum ada produk.")

                else:

                    pilihan = st.selectbox(
                        "Pilih Produk",
                        df["ID"].astype(str).tolist()
                    )

                    produk = df[df["ID"].astype(str) == pilihan].iloc[0]

                    with st.form("form_edit_produk"):

                        nama_baru = st.text_input(
                            "Nama Produk",
                            value=str(produk["Nama Produk"])
                        )

                        kategori_baru = st.selectbox(
                            "Kategori",
                            ["Makanan", "Minuman"],
                            index=0 if produk["Kategori"] == "Makanan" else 1
                        )

                        harga_baru = st.number_input(
                            "Harga",
                            min_value=0,
                            value=int(produk["Harga"]),
                            step=1000
                        )

                        deskripsi_baru = st.text_area(
                            "Deskripsi",
                            value=str(produk["Deskripsi"])
                        )

                        foto_baru = st.file_uploader(
                            "Ganti Foto (opsional)",
                            type=["jpg", "jpeg", "png", "webp"]
                        )

                        update = st.form_submit_button("Simpan Perubahan")

                    if update:

                        try:

                            link_foto = produk["Foto"]

                            if foto_baru is not None:

                                folder_id = st.secrets[
                                    "gcp_service_account"
                                ]["drive_folder_id"]

                                link_foto = upload_foto(
                                    drive,
                                    foto_baru,
                                    folder_id
                                )

                            nomor_baris = df.index[
                                df["ID"].astype(str) == pilihan
                            ][0] + 2

                            sheet_produk.update(
                                range_name=f"B{nomor_baris}:F{nomor_baris}",
                                values=[[
                                    nama_baru,
                                    kategori_baru,
                                    int(harga_baru),
                                    deskripsi_baru,
                                    link_foto
                                ]]
                            )

                            st.success("Produk berhasil diperbarui!")
                            st.rerun()

                        except Exception as e:
                            st.error(f"Gagal memperbarui produk: {e}")

            with tab3:

                st.subheader("Hapus Produk")

                df = baca_produk(sheet_produk)

                if df.empty:
                    st.info("Belum ada produk.")

                else:

                    pilihan_hapus = st.selectbox(
                        "Pilih produk yang akan dihapus",
                        df["ID"].astype(str).tolist(),
                        key="hapus_produk"
                    )

                    if st.button("Hapus Produk"):

                        nomor_baris = df.index[
                            df["ID"].astype(str) == pilihan_hapus
                        ][0] + 2

                        sheet_produk.delete_rows(nomor_baris)

                        st.success("Produk berhasil dihapus!")
                        st.rerun()

        # ==================================
        # DELAPAN TAHAPAN USAHA
        # ==================================

        else:

            tahapan = {
                "Perencanaan Usaha": [
                    "Konsep usaha",
                    "Target konsumen",
                    "Jenis produk",
                    "Strategi penjualan"
                ],
                "Perencanaan Modal": [
                    "Modal awal",
                    "Biaya operasional",
                    "Sumber pendanaan"
                ],
                "Persiapan Produk": [
                    "Daftar menu",
                    "Resep",
                    "Bahan baku",
                    "HPP",
                    "Harga jual"
                ],
                "Persiapan Operasional": [
                    "Peralatan",
                    "Bahan baku",
                    "Kemasan",
                    "Tempat usaha"
                ],
                "Pelaksanaan Penjualan": [
                    "Produksi",
                    "Pesanan",
                    "Transaksi",
                    "Stok"
                ],
                "Pengelolaan Keuangan": [
                    "Omzet",
                    "Biaya",
                    "Keuntungan",
                    "Arus kas"
                ],
                "Evaluasi Usaha": [
                    "Menu terlaris",
                    "Keuntungan",
                    "Pengeluaran",
                    "Perkembangan penjualan"
                ],
                "Pengembangan Usaha": [
                    "Rencana pengembangan",
                    "Inovasi produk",
                    "Strategi pemasaran",
                    "Target usaha"
                ]
            }

            nomor = list(tahapan.keys()).index(halaman) + 1

            st.title(f"Tahap {nomor} — {halaman}")

            data_lama = sheet_tahapan.get_all_records()

            for item in tahapan[halaman]:

                isi_lama = ""

                for baris in data_lama:
                    if (
                        baris.get("Tahap") == halaman
                        and baris.get("Bagian") == item
                    ):
                        isi_lama = baris.get("Isi", "")
                        break

                st.session_state.setdefault(
                    f"isi_{halaman}_{item}",
                    isi_lama
                )

            with st.form(f"form_{halaman}"):

                hasil_input = {}

                for item in tahapan[halaman]:

                    hasil_input[item] = st.text_area(
                        item,
                        key=f"form_input_{halaman}_{item}",
                        value=next(
                            (
                                str(b.get("Isi", ""))
                                for b in data_lama
                                if b.get("Tahap") == halaman
                                and b.get("Bagian") == item
                            ),
                            ""
                        )
                    )

                simpan_tahap = st.form_submit_button("Simpan Tahap")

            if simpan_tahap:

                data_lama = sheet_tahapan.get_all_records()

                for item, isi in hasil_input.items():

                    ditemukan = False

                    for nomor_baris, baris in enumerate(data_lama, start=2):

                        if (
                            baris.get("Tahap") == halaman
                            and baris.get("Bagian") == item
                        ):

                            sheet_tahapan.update(
                                range_name=f"A{nomor_baris}:C{nomor_baris}",
                                values=[[halaman, item, isi]]
                            )

                            ditemukan = True
                            break

                    if not ditemukan:

                        sheet_tahapan.append_row([
                            halaman,
                            item,
                            isi
                        ])

                st.success("Data tahapan berhasil disimpan!")
                st.rerun()
