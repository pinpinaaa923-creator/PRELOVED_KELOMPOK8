import os
import sys
import plotly.express as px
import streamlit as st

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from database.db_manager import DatabaseManager
from scraper.api_client import PrelovedMobileClient
from scraper.parser import PrelovedParser

st.set_page_config(
    page_title="Preloved Mobile Scraper - Kelompok 8",
    page_icon="🛍️",
    layout="wide",
)

db = DatabaseManager()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_info = None


def render_login_page():
    st.markdown(
        "<h2 style='text-align: center;'>🔐 Login Dashboard Scraper Preloved</h2>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='text-align: center; color: gray;'>Tugas Kelompok 8 - Mobile API Data Scraping</p>",
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Masukkan username")
            password = st.text_input(
                "Password", type="password", placeholder="Masukkan password"
            )
            submit = st.form_submit_button("Masuk ke Dashboard", use_container_width=True)

            if submit:
                user = db.verify_login(username, password)
                if user:
                    st.session_state.logged_in = True
                    st.session_state.user_info = user
                    st.rerun()
                else:
                    st.error("Username atau password salah!")

        st.info(
            "**Akun Demo:**\n"
            "- Admin: `admin` / `kelompok8`\n"
            "- Dosen: `dosen` / `dosen123`"
        )


def render_dashboard():
    user = st.session_state.user_info

    with st.sidebar:
        st.success(f"Halo, **{user['full_name']}**")
        if st.button("Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user_info = None
            st.rerun()

        st.divider()
        st.subheader("⚙️ Jalankan Mobile Scraper")
        keyword = st.text_input("Kata Kunci Produk", value="jersey")
        limit = st.slider("Jumlah Item per Halaman", min_value=10, max_value=40, value=20, step=10)
        max_pages = st.slider("Jumlah Halaman", min_value=1, max_value=5, value=2)
        fetch_detail = st.checkbox("Ambil Deskripsi Lengkap (Lebih lambat)", value=True)

        if st.button("🚀 Mulai Scraping Sekarang", type="primary", use_container_width=True):
            with st.spinner(f"Mengambil data mobile API Preloved untuk '{keyword}'..."):
                client = PrelovedMobileClient()
                raw_data = client.fetch_products(query=keyword, limit=limit, max_pages=max_pages)

                if raw_data:
                    df_parsed = PrelovedParser.parse_products(
                        raw_data, keyword=keyword, client=client, fetch_detail=fetch_detail
                    )
                    saved_count = db.save_products(df_parsed)
                    st.success(f"Berhasil mengambil & menyimpan {saved_count} produk!")
                else:
                    st.warning("Tidak ada data ditemukan atau akses dibatasi.")

        st.divider()
        if st.button("🗑️ Kosongkan Database", use_container_width=True):
            db.clear_products()
            st.rerun()

    st.title("🛍️ Dashboard Hasil Scraping Aplikasi Preloved")
    st.caption("Sumber Data: Mobile API Endpoint (`preloved.co.id/web-api/product`) | Database: SQLite")

    df = db.load_all_products()

    if df.empty:
        st.info("Database masih kosong. Silakan jalankan scraper melalui panel di sebelah kiri.")
        return

    col_f1, col_f2 = st.columns(2)
    with col_f1:
        keywords = ["Semua"] + sorted(df["search_keyword"].dropna().unique().tolist())
        selected_kw = st.selectbox("Filter Kata Kunci", keywords)
    with col_f2:
        conditions = ["Semua"] + sorted(df["condition"].dropna().unique().tolist())
        selected_cond = st.selectbox("Filter Kondisi Barang", conditions)

    filtered_df = df.copy()
    if selected_kw != "Semua":
        filtered_df = filtered_df[filtered_df["search_keyword"] == selected_kw]
    if selected_cond != "Semua":
        filtered_df = filtered_df[filtered_df["condition"] == selected_cond]

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Produk Tersimpan", f"{len(filtered_df):,} item")
    m2.metric("Rata-rata Harga", f"Rp {int(filtered_df['price'].mean()):,}".replace(",", "."))
    m3.metric("Harga Tertinggi", f"Rp {int(filtered_df['price'].max()):,}".replace(",", "."))
    m4.metric("Total Seller Unik", f"{filtered_df['seller_id'].nunique():,} akun")

    st.divider()

    c1, c2 = st.columns(2)
    with c1:
        fig_cond = px.pie(
            filtered_df,
            names="condition",
            title="Proporsi Kondisi Barang Preloved",
            hole=0.4,
        )
        st.plotly_chart(fig_cond, use_container_width=True)

    with c2:
        fig_price = px.histogram(
            filtered_df,
            x="price",
            nbins=20,
            title="Distribusi Harga Produk (Rp)",
            labels={"price": "Harga (Rp)", "count": "Jumlah Produk"},
        )
        st.plotly_chart(fig_price, use_container_width=True)

    st.subheader("📋 Data Produk Hasil Scraping")
    st.dataframe(
        filtered_df[
            [
                "thumbnail_url",
                "product_id",
                "seller_id",
                "title",
                "price",
                "condition",
                "size",
                "like_count",
                "created_at",
                "description",
                "product_url",
            ]
        ],
        column_config={
            "thumbnail_url": st.column_config.ImageColumn("Foto", width="small"),
            "product_url": st.column_config.LinkColumn("Link Produk"),
            "price": st.column_config.NumberColumn("Harga (Rp)", format="Rp %d"),
        },
        use_container_width=True,
        hide_index=True,
    )

    csv_data = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Data CSV",
        data=csv_data,
        file_name="hasil_scraping_preloved_kelompok8.csv",
        mime="text/csv",
    )


if __name__ == "__main__":
    if st.session_state.logged_in:
        render_dashboard()
    else:
        render_login_page()