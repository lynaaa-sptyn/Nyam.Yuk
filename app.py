import streamlit as st

# =====================================
# PENGATURAN WEBSITE
# =====================================

st.set_page_config(
    page_title="Nyam.Yuk | Kuliner",
    page_icon="🍜",
    layout="wide"
)

# =====================================
# DESAIN WEBSITE
# =====================================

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
    font-size: 42px;
    font-weight: 800;
}
.subtitle {
    color: #795438;
    font-size: 18px;
}
.section-title {
    color: #C66A28;
    font-size: 30px;
    font-weight: bold;
}
.product-card {
    background-color: #FFFFFF;
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #F0DFC9;
    text-align: center;
    min-height: 175px;
}
.product-icon {
    font-size: 48px;
}
.product-name {
    color: #754522;
    font-size: 19px;
    font-weight: bold;
}
.product-category {
    color: #98765A;
    font-size: 14px;
}
div.stButton > button {
    background-color: #D97732;
    color: white;
    border-radius: 10px;
    border: none;
}
</style>
""", unsafe_allow_html=True)


# =====================================
# DATA MENU AWAL NYAM.YUK
# =====================================

menu = {
    "Makanan": [
        {"nama": "Nasi Goreng", "ikon": "🍛"},
        {"nama": "Mie Goreng", "ikon": "🍜"},
        {"nama": "Mie Nasi Goreng", "ikon": "🍝"},
        {"nama": "Nasi Ayam Geprek", "ikon": "🍗"},
        {"nama": "Kentang Goreng", "ikon": "🍟"},
        {"nama": "Cireng", "ikon": "🥟"},
        {"nama": "Dimsum", "ikon": "🥟"},
        {"nama": "Sosis Goreng", "ikon": "🌭"},
        {"nama": "Nugget Ayam", "ikon": "🍗"},
        {"nama": "Pisang Goreng", "ikon": "🍌"},
    ],
    "Minuman": [
        {"nama": "Es Coklat", "ikon": "🍫"},
        {"nama": "Es Teh", "ikon": "🧋"},
        {"nama": "Cappuccino Dingin", "ikon": "☕"},
        {"nama": "Es Jeruk Peras", "ikon": "🍊"},
        {"nama": "Pudding Mangga", "ikon": "🥭"},
        {"nama": "Salad Buah", "ikon": "🍓"},
    ]
}


# =====================================
# NAVIGASI SIDEBAR
# =====================================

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


# =====================================
# HALAMAN PUBLIK
# =====================================

if mode == "Halaman Publik":

    # BANNER UTAMA
    st.markdown(
        '<p class="main-title">Selamat Datang di Nyam.Yuk!</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="subtitle">'
        'Temukan makanan dan minuman favoritmu di sini.'
        '</p>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns([1.2, 1])

    with col1:
        st.markdown("### 🍽️ Nikmati Kelezatan Setiap Hari")
        st.write(
            "Nyam.Yuk hadir dengan berbagai pilihan makanan "
            "dan minuman yang lezat, praktis, serta ramah di kantong."
        )
        st.write(
            "Temukan menu favoritmu dan nikmati pengalaman "
            "kuliner bersama Nyam.Yuk!"
        )

    with col2:
        st.image(
            "https://images.unsplash.com/photo-1547592180-85f173990554"
            "?auto=format&fit=crop&w=1000&q=85",
            use_container_width=True
        )

    st.divider()

    # PROFIL USAHA
    st.markdown(
        '<p class="section-title">Tentang Nyam.Yuk</p>',
        unsafe_allow_html=True
    )

    st.write(
        "Nyam.Yuk merupakan usaha kuliner yang menyediakan "
        "berbagai pilihan makanan dan minuman dengan cita rasa "
        "lezat dan harga yang terjangkau."
    )

    st.divider()

    # KATALOG PRODUK
    st.markdown(
        '<p class="section-title">Menu Favorit Kami</p>',
        unsafe_allow_html=True
    )

    kategori = st.selectbox(
        "Pilih kategori menu",
        ["Semua Menu", "Makanan", "Minuman"]
    )

    if kategori == "Semua Menu":
        daftar_menu = (
            menu["Makanan"] + menu["Minuman"]
        )
    else:
        daftar_menu = menu[kategori]

    kolom_per_baris = 3

    for i in range(0, len(daftar_menu), kolom_per_baris):
        kolom = st.columns(kolom_per_baris)

        for j, produk in enumerate(
            daftar_menu[i:i + kolom_per_baris]
        ):
            with kolom[j]:
                st.markdown(
                    f"""
                    <div class="product-card">
                        <div class="product-icon">
                            {produk['ikon']}
                        </div>
                        <div class="product-name">
                            {produk['nama']}
                        </div>
                        <div class="product-category">
                            Nyam.Yuk Menu
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    st.divider()

    # INFORMASI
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
        "Nyam.Yuk — Yuk, Nikmati Kelezatannya!"
        "</h3>",
        unsafe_allow_html=True
    )

    st.markdown(
        "<p style='text-align:center;color:#98765A;'>"
        "© Nyam.Yuk | Website Usaha Kuliner"
        "</p>",
        unsafe_allow_html=True
    )


# =====================================
# HALAMAN ADMIN
# =====================================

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

        halaman = st.sidebar.selectbox(
            "Navigasi Pengelolaan Usaha",
            ["Dashboard"] + list(tahapan.keys())
        )

        if halaman == "Dashboard":

            st.title("Dashboard Nyam.Yuk")
            st.write(
                "Selamat datang di pusat pengelolaan usaha."
            )

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Menu", "16")
            col2.metric("Total Penjualan", "Belum tersedia")
            col3.metric("Keuntungan", "Belum tersedia")

            st.divider()
            st.subheader("Delapan Tahapan Usaha")

            for nomor, nama in enumerate(
                tahapan.keys(), start=1
            ):
                st.write(f"**Tahap {nomor} — {nama}**")

        else:

            nomor = list(tahapan.keys()).index(halaman) + 1

            st.title(f"Tahap {nomor} — {halaman}")

            for item in tahapan[halaman]:

                st.subheader(item)

                st.text_area(
                    f"Isi {item}",
                    placeholder=f"Tuliskan informasi {item}...",
                    key=f"{halaman}_{item}"
                )

            st.info(
                "Penyimpanan permanen ke Google Sheets "
                "akan dihubungkan pada tahap selanjutnya."
            )
