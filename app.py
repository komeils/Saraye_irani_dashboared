import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from io import BytesIO

st.set_page_config(
    page_title="سرای ایرانی | داشبورد مدیریت",
    page_icon="🛏️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .stApp { background-color: #ffffff; }
    [data-testid="stSidebar"] { background-color: #b71c1c; }
    [data-testid="stSidebar"] * { color: white !important; }
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] .stRadio label,
    [data-testid="stSidebar"] .stMultiSelect label { color: white !important; }
    h1, h2, h3 { color: #b71c1c !important; font-family: Tahoma, Arial, sans-serif; }
    [data-testid="stMetric"] {
        background-color: #fff5f5;
        padding: 15px;
        border-radius: 12px;
        border: 1px solid #ffcdd2;
    }
    [data-testid="stMetricLabel"] { color: #b71c1c !important; font-weight: bold; }
    .stButton > button {
        background-color: #b71c1c;
        color: white;
        border-radius: 8px;
        border: none;
        font-weight: bold;
    }
    .stButton > button:hover { background-color: #d32f2f; color: white; }
    .stDownloadButton > button {
        background-color: #2e7d32;
        color: white;
        border-radius: 8px;
        border: none;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def get_default_inventory():
    data = {
        "برند": [
            "پتو شادیلون", "آذرریس", "آکسون", "لرد", "فروغ",
            "ایران حوله", "کاردلن", "حریران", "پتو گلبافت", "چمدان",
            "گود اسلیپ", "ماژرو", "کورن‌وال", "گرین رست"
        ],
        "موجودی_کل": [5279, 4394, 1786, 2312, 4166, 11650, 588, 1658, 2511, 3249, 358, 282, 998, 1962],
        "میانگین_فروش_ماهانه": [3750, 2800, 920, 560, 1620, 1580, 350, 880, 1150, 1750, 95, 55, 240, 620],
        "قم": [1100, 900, 350, 450, 800, 2300, 100, 320, 500, 650, 70, 50, 200, 400],
        "اصفهان": [1200, 1000, 400, 500, 900, 2500, 120, 350, 550, 700, 80, 60, 220, 420],
        "تهران": [1500, 1200, 500, 600, 1100, 3000, 150, 400, 600, 800, 90, 70, 250, 500],
        "مشهد": [900, 800, 300, 400, 700, 2000, 110, 300, 450, 600, 60, 50, 180, 350],
        "کاشان": [579, 494, 236, 362, 666, 1850, 108, 288, 411, 499, 58, 52, 148, 292]
    }
    df = pd.DataFrame(data)
    df["پوشش_ماه"] = (df["موجودی_کل"] / df["میانگین_فروش_ماهانه"]).round(1)
    return df

@st.cache_data
def get_default_sales():
    data = {
        "برند": ["پتو شادیلون", "آذرریس", "آکسون", "لرد", "فروغ", "چمدان", "کاردلن", "پتو گلبافت", "حریران", "ایران حوله"],
        "تعداد": [3550, 2550, 600, 380, 1920, 1500, 360, 1800, 850, 2200],
        "مبلغ": [10500000000, 5500000000, 4200000000, 4600000000, 9200000000, 18500000000, 9000000000, 7800000000, 4600000000, 6200000000],
        "ماه": ["آذر"] * 10
    }
    return pd.DataFrame(data)

if "inventory_df" not in st.session_state:
    st.session_state.inventory_df = get_default_inventory()
if "sales_df" not in st.session_state:
    st.session_state.sales_df = get_default_sales()

inv_df = st.session_state.inventory_df
sales_df = st.session_state.sales_df

with st.sidebar:
    st.markdown("## 🛏️ سرای ایرانی")
    st.markdown("### داشبورد مدیریت کالای خواب")
    st.markdown("---")
    
    page = st.radio(
        "منو",
        ["🏠 صفحه اصلی", "📊 فروش", "📦 موجودی", "🛒 پیشنهاد سفارش", "⚙️ آپلود داده"],
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    branch = st.selectbox(
        "فیلتر شعبه",
        ["همه شعبه‌ها", "قم", "اصفهان", "تهران", "مشهد", "کاشان"]
    )
    
    st.markdown("---")
    st.caption("نسخه پایتون | Streamlit")

def get_filtered_inventory(df, branch):
    if branch == "همه شعبه‌ها" or branch not in df.columns:
        return df.copy()
    filtered = df[["برند", branch, "میانگین_فروش_ماهانه"]].copy()
    filtered = filtered.rename(columns={branch: "موجودی_کل"})
    filtered["میانگین_فروش_ماهانه"] = (filtered["میانگین_فروش_ماهانه"] / 5).round(0).astype(int)
    filtered["پوشش_ماه"] = (filtered["موجودی_کل"] / filtered["میانگین_فروش_ماهانه"].replace(0, 1)).round(1)
    return filtered

filtered_inv = get_filtered_inventory(inv_df, branch)

if page == "🏠 صفحه اصلی":
    st.title("🛏️ داشبورد سرای ایرانی")
    st.markdown(f"### مدیریت هوشمند خرید و موجودی | شعبه: **{branch}**")
    
    total_sales = sales_df["مبلغ"].sum() if not sales_df.empty else 0
    low_stock = len(filtered_inv[filtered_inv["پوشش_ماه"] < 1.5]) if not filtered_inv.empty else 0
    avg_cover = filtered_inv["پوشش_ماه"].mean().round(1) if not filtered_inv.empty else 0
    need_order = len(filtered_inv[filtered_inv["پوشش_ماه"] < 2.5]) if not filtered_inv.empty else 0
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("فروش ماه جاری", f"{total_sales/1e9:.1f} میلیارد")
    with col2:
        st.metric("کالای کم‌موجود", f"{low_stock}")
    with col3:
        st.metric("پوشش متوسط", f"{avg_cover} ماه")
    with col4:
        st.metric("نیاز به سفارش", f"{need_order} برند")
    
    st.markdown("---")
    
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.subheader("وضعیت پوشش موجودی")
        if not filtered_inv.empty:
            colors = ["#f44336" if x < 1.5 else "#ff9800" if x < 2.5 else "#4caf50" for x in filtered_inv["پوشش_ماه"]]
            fig = go.Figure(data=[go.Bar(x=filtered_inv["برند"], y=filtered_inv["پوشش_ماه"], marker_color=colors)])
            fig.update_layout(plot_bgcolor="white", paper_bgcolor="white", font_family="Tahoma",
                              yaxis_title="ماه پوشش", xaxis_title="", height=400)
            st.plotly_chart(fig, use_container_width=True)
    
    with col_right:
        st.subheader("کالاهای نیازمند توجه")
        critical = filtered_inv[filtered_inv["پوشش_ماه"] < 2.0].sort_values("پوشش_ماه")
        if not critical.empty:
            st.dataframe(
                critical[["برند", "موجودی_کل", "میانگین_فروش_ماهانه", "پوشش_ماه"]],
                use_container_width=True, hide_index=True
            )
        else:
            st.success("همه کالاها پوشش مناسبی دارند.")

elif page == "📊 فروش":
    st.title("📊 تحلیل فروش")
    
    if sales_df.empty:
        st.warning("هنوز داده فروشی وارد نشده است.")
    else:
        st.dataframe(sales_df, use_container_width=True, hide_index=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("مقایسه تعداد فروش")
            fig = px.bar(sales_df, x="برند", y="تعداد", color="برند",
                         color_discrete_sequence=px.colors.sequential.Reds)
            fig.update_layout(plot_bgcolor="white", paper_bgcolor="white", font_family="Tahoma", showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("سهم مبلغ فروش")
            fig2 = px.pie(sales_df, values="مبلغ", names="برند", color_discrete_sequence=px.colors.sequential.Reds)
            fig2.update_layout(font_family="Tahoma")
            st.plotly_chart(fig2, use_container_width=True)

elif page == "📦 موجودی":
    st.title(f"📦 وضعیت موجودی | {branch}")
    
    if filtered_inv.empty:
        st.warning("هنوز داده موجودی وارد نشده است.")
    else:
        def status_text(cover):
            if cover < 1.5: return "🔴 کمبود"
            elif cover < 2.5: return "🟠 نیاز به توجه"
            else: return "🟢 مناسب"
        
        display_df = filtered_inv.copy()
        display_df["وضعیت"] = display_df["پوشش_ماه"].apply(status_text)
        
        st.dataframe(
            display_df[["برند", "موجودی_کل", "میانگین_فروش_ماهانه", "پوشش_ماه", "وضعیت"]],
            use_container_width=True, hide_index=True
        )
        
        if branch == "همه شعبه‌ها" and all(c in inv_df.columns for c in ["قم", "اصفهان", "تهران", "مشهد", "کاشان"]):
            st.subheader("موجودی به تفکیک شعبه")
            branch_cols = ["برند", "قم", "اصفهان", "تهران", "مشهد", "کاشان", "موجودی_کل"]
            st.dataframe(inv_df[branch_cols], use_container_width=True, hide_index=True)

elif page == "🛒 پیشنهاد سفارش":
    st.title(f"🛒 پیشنهاد سفارش هوشمند | {branch}")
    
    target_cover = st.slider("هدف پوشش موجودی (ماه)", 1.0, 4.0, 2.5, 0.1)
    
    if filtered_inv.empty:
        st.warning("داده موجودی وجود ندارد.")
    else:
        calc_df = filtered_inv.copy()
        calc_df["پیشنهاد_سفارش"] = ((target_cover * calc_df["میانگین_فروش_ماهانه"]) - calc_df["موجودی_کل"]).clip(lower=0).astype(int)
        calc_df["اولویت"] = calc_df["پوشش_ماه"].apply(lambda x: "فوری" if x < 1.5 else ("متوسط" if x < 2.2 else "عادی"))
        
        need_order = calc_df[calc_df["پیشنهاد_سفارش"] > 0].sort_values("پوشش_ماه")
        
        if not need_order.empty:
            st.markdown("### لیست سفارش پیشنهادی")
            st.dataframe(
                need_order[["برند", "موجودی_کل", "میانگین_فروش_ماهانه", "پوشش_ماه", "پیشنهاد_سفارش", "اولویت"]],
                use_container_width=True, hide_index=True
            )
            
            output = BytesIO()
            with pd.ExcelWriter(output, engine="openpyxl") as writer:
                need_order[["برند", "موجودی_کل", "میانگین_فروش_ماهانه", "پوشش_ماه", "پیشنهاد_سفارش", "اولویت"]].to_excel(
                    writer, index=False, sheet_name="پیشنهاد سفارش"
                )
            output.seek(0)
            
            st.download_button(
                label="📥 دانلود پیشنهاد سفارش (اکسل)",
                data=output,
                file_name=f"پیشنهاد_سفارش_{branch}_{datetime.now().strftime('%Y%m%d')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
            
            st.success(f"✅ {len(need_order)} برند نیاز به سفارش دارند.")
        else:
            st.success("✅ در حال حاضر همه برندها پوشش مناسبی دارند.")
        
        st.info(f"پیشنهادها بر اساس هدف پوشش {target_cover} ماه و شعبه **{branch}** محاسبه شده‌اند.")

elif page == "⚙️ آپلود داده":
    st.title("⚙️ آپلود و مدیریت داده")
    
    st.markdown("### آپلود فایل موجودی")
    inv_file = st.file_uploader("فایل اکسل یا CSV موجودی", type=["xlsx", "xls", "csv"], key="inv")
    
    if inv_file:
        try:
            if inv_file.name.endswith(".csv"):
                new_inv = pd.read_csv(inv_file)
            else:
                new_inv = pd.read_excel(inv_file)
            st.write("پیش‌نمایش:")
            st.dataframe(new_inv.head(10), use_container_width=True)
            
            if st.button("اعمال داده‌های موجودی"):
                st.session_state.inventory_df = new_inv
                st.success("داده‌های موجودی به‌روز شد.")
                st.rerun()
        except Exception as e:
            st.error(f"خطا: {e}")
    
    st.markdown("---")
    st.markdown("### آپلود فایل فروش")
    sales_file = st.file_uploader("فایل اکسل یا CSV فروش", type=["xlsx", "xls", "csv"], key="sales")
    
    if sales_file:
        try:
            if sales_file.name.endswith(".csv"):
                new_sales = pd.read_csv(sales_file)
            else:
                new_sales = pd.read_excel(sales_file)
            st.write("پیش‌نمایش:")
            st.dataframe(new_sales.head(10), use_container_width=True)
            
            if st.button("اعمال داده‌های فروش"):
                st.session_state.sales_df = new_sales
                st.success("داده‌های فروش به‌روز شد.")
                st.rerun()
        except Exception as e:
            st.error(f"خطا: {e}")
    
    st.markdown("---")
    if st.button("بارگذاری مجدد داده‌های پیش‌فرض"):
        st.session_state.inventory_df = get_default_inventory()
        st.session_state.sales_df = get_default_sales()
        st.success("داده‌های پیش‌فرض بارگذاری شد.")
        st.rerun()

st.markdown("---")
st.caption("داشبورد سرای ایرانی | نسخه پایتون (Streamlit) | سیستم‌سازی خرید کالای خواب")
