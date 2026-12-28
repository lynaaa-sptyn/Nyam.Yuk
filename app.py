
import streamlit as st

# ==========================================
# KONFIGURASI WEBSITE
# ==========================================

st.set_page_config(
    page_title="Nyam.Yuk | Usaha Kuliner",
    page_icon="🍜",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Warna dan tampilan
st.markdown("""
<style>
.stApp {
    background-color: #FFF9F0;
}
[data-testid="stSidebar"] {
    background-color: #F8E6CE;
}
.main-title {
    color: #C66A28;
    font-size: 42px;
    font-weight: bold;
}
.subtitle {
    color: #805333;
    font-size: 17px;
}
.section-title {
    color: #C66A28;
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
# DATA NAVIGASI
# ==========================================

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

# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.markdown(
    "<h1 style='color:#C66A28;'>🍜 Nyam.Yuk</h1>",
    unsafe_allow_html=True
)
st.sidebar.caption("Website Pengelolaan Usaha Kuliner")
st.sidebar.divider()

mode = st.sidebar.radio(
    "Pilih halaman",
    ["Halaman Publik", "Halaman Admin"]
)

# ==========================================
# HALAMAN PUBLIK
# ==========================================

if mode == "Halaman Publik":

    st.markdown(
        '<p class="main-title">Selamat Datang di Nyam.Yuk!</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="subtitle">Nikmati berbagai pilihan makanan dan minuman favoritmu.</p>',
        unsafe_allow_html=True
    )

    st.image(
        "https://images.unsplash.com/photo-1547592180-85f173990554"
        "?auto=format&fit=crop&w=1400&q=85",
        use_container_width=True
    )

    st.divider()

    st.markdown(
        '<h2 class="section-title">Tentang Nyam.Yuk</h2>',
        unsafe_allow_html=True
    )

    st.write(
        "Nyam.Yuk merupakan usaha kuliner yang menyediakan "
        "berbagai pilihan makanan dan minuman dengan cita rasa "
        "lezat dan harga yang terjangkau."
    )

    st.divider()

    st.markdown(
        '<h2 class="section-title">Kategori Menu</h2>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🍛 Makanan")
        st.write("Berbagai pilihan makanan lezat.")

    with col2:
        st.subheader("🥤 Minuman")
        st.write("Berbagai pilihan minuman segar.")

    st.info(
        "Daftar produk, foto, dan harga akan ditampilkan "
        "setelah data menu dihubungkan."
    )

    st.divider()
    st.caption("© Nyam.Yuk | Website Usaha Kuliner")

# ==========================================
# HALAMAN ADMIN
# ==========================================

elif mode == "Halaman Admin":

    st.markdown(
        '<h1 class="main-title">Halaman Admin</h1>',
        unsafe_allow_html=True
    )

    # Password sementara. Nantinya diganti melalui Streamlit Secrets.
    try:
        admin_password = st.secrets["ADMIN_PASSWORD"]
    except Exception:
        admin_password = "GantiPassword123!"
        st.warning(
            "Masih menggunakan password sementara. "
            "Ganti melalui Streamlit Secrets sebelum website dipublikasikan."
        )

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

        if st.sidebar.button("Keluar / Logout"):
            st.session_state.admin_login = False
            st.rerun()

        halaman = st.sidebar.selectbox(
            "Navigasi Pengelolaan Usaha",
            ["Dashboard"] + list(tahapan.keys())
        )

        if halaman == "Dashboard":

            st.title("Dashboard Nyam.Yuk")
            st.write(
                "Selamat datang di pusat pengelolaan usaha Nyam.Yuk."
            )

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Menu", "Belum tersedia")
            col2.metric("Total Penjualan", "Belum tersedia")
            col3.metric("Keuntungan", "Belum tersedia")

            st.divider()
            st.subheader("Delapan Tahapan Pengelolaan Usaha")

            for nomor, nama in enumerate(tahapan.keys(), start=1):
                st.write(f"**Tahap {nomor} — {nama}**")

        else:

            nomor = list(tahapan.keys()).index(halaman) + 1

            st.title(f"Tahap {nomor} — {halaman}")
            st.write(
                "Silakan isi informasi pengelolaan usaha "
                "pada bagian berikut."
            )

            for item in tahapan[halaman]:

                st.subheader(item)

                st.text_area(
                    f"Isi {item}",
                    placeholder=f"Tuliskan informasi {item} di sini...",
                    key=f"{halaman}_{item}"
                )

            st.info(
                "Formulir ini merupakan tampilan awal. "
                "Penyimpanan permanen ke Google Sheets "
                "akan kita buat pada tahap berikutnya."
            )

