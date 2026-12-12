import streamlit as st
import pandas as pd
import plotly.express as px
from src.aurora_turkey.worldbank import INDICATORS, fetch_indicator, fetch_many
from src.aurora_turkey.sources import SOURCES
from src.aurora_turkey.quality import profile, clean_import
from src.aurora_turkey.storage import save_frame

st.set_page_config(page_title="AURORA Turkey Intelligence", page_icon="🇹🇷", layout="wide")
st.markdown("""
<style>
.stApp {background:linear-gradient(135deg,#071321 0%,#122943 100%);}
[data-testid="stMetric"] {background:#19334f;padding:14px;border-radius:12px;}
</style>
""", unsafe_allow_html=True)
st.title("🇹🇷 AURORA TURKEY INTELLIGENCE")
st.caption("Türkiye • Ekonomi • Nüfus • Eğitim • Tarım • İstihdam • Çevre • Dijitalleşme")
st.info("Gerçek veriler API veya resmî kurum dosyalarından alınır. Gösterilen yıl, kaynak ve kapsam kontrol edilmelidir. Veriler gerçek zamanlı olmak zorunda değildir.")

tab1,tab2,tab3,tab4=st.tabs(["Türkiye Göstergeleri","Dosya Analizi","Resmî Kaynaklar","Proje"])
with tab1:
    st.subheader("World Bank Open Data – Türkiye")
    st.write("Bu bölüm Türkiye (TUR) için herkese açık World Bank Indicators API'sinden yıllık verileri çeker.")
    labels=list(INDICATORS.values())
    selected_labels=st.multiselect("Göstergeler",labels,default=[INDICATORS["SP.POP.TOTL"],INDICATORS["NY.GDP.MKTP.CD"],INDICATORS["FP.CPI.TOTL.ZG"],INDICATORS["SL.UEM.TOTL.ZS"]])
    reverse={v:k for k,v in INDICATORS.items()}
    codes=[reverse[x] for x in selected_labels]
    c1,c2=st.columns(2)
    start=c1.number_input("Başlangıç yılı",min_value=1960,max_value=2026,value=2000,step=1)
    end=c2.number_input("Bitiş yılı",min_value=1960,max_value=2026,value=2026,step=1)
    if st.button("Gerçek Türkiye verilerini getir",type="primary",disabled=not codes):
        if start>end: st.error("Başlangıç yılı bitiş yılından büyük olamaz.")
        else:
            try:
                with st.spinner("World Bank API'den veri alınıyor..."):
                    data=fetch_many(codes,int(start),int(end))
                if data.empty: st.warning("Bu aralıkta kullanılabilir gözlem bulunamadı.")
                else:
                    st.session_state["wb_data"]=data
                    st.success(f"{len(data):,} gözlem alındı.")
            except Exception as exc: st.error(f"Veri alınamadı: {exc}")
    data=st.session_state.get("wb_data")
    if data is not None and not data.empty:
        st.caption("Kaynak: World Bank Open Data API | Ülke: Türkiye | Yıllık gözlemler")
        st.dataframe(data,use_container_width=True,hide_index=True)
        chosen=st.selectbox("Grafiğini göster",data["indicator"].unique())
        chart=data[data["indicator"]==chosen]
        st.plotly_chart(px.line(chart,x="year",y="value",markers=True,title=chosen),use_container_width=True)
        st.download_button("Verileri CSV indir",data.to_csv(index=False).encode("utf-8-sig"),"turkiye_worldbank_indicators.csv","text/csv")
        if st.button("SQLite veritabanına kaydet"):
            st.success(f"Kaydedildi: {save_frame(data)}")
with tab2:
    st.subheader("TÜİK / YÖK / MEB / AFAD vb. resmî dosyaları analiz et")
    st.write("Kurumun yayımladığı CSV veya Excel dosyasını indirip buraya yükleyebilirsin.")
    upload=st.file_uploader("CSV veya XLSX dosyası",type=["csv","xlsx"])
    if upload:
        try:
            raw=pd.read_csv(upload) if upload.name.lower().endswith(".csv") else pd.read_excel(upload)
            df=clean_import(raw); p=profile(df)
            a,b,c=st.columns(3); a.metric("Satır",f"{p['rows']:,}"); b.metric("Sütun",p["columns"]); c.metric("Tekrar",p["duplicates"])
            st.write("Eksik değer sayıları"); st.json(p["missing"])
            st.dataframe(df.head(200),use_container_width=True)
            st.download_button("Tekrarlardan arındırılmış CSV indir",df.to_csv(index=False).encode("utf-8-sig"),"aurora_cleaned_official_data.csv","text/csv")
            if st.button("Yüklenen veri setini SQLite'a kaydet"):
                st.success(f"Kaydedildi: {save_frame(df,'official_imports')}")
        except Exception as e: st.error(f"Dosya okunamadı: {e}")
with tab3:
    st.subheader("Türkiye resmî veri kaynakları")
    src=pd.DataFrame(SOURCES)
    st.dataframe(src,use_container_width=True,hide_index=True,column_config={"Kaynak":st.column_config.LinkColumn("Kaynak")})
    st.caption("Her portalın API, indirme ve yeniden kullanım şartları farklıdır. Kurumun kendi koşullarını kontrol et.")
with tab4:
    st.subheader("AURORA TURKEY INTELLIGENCE")
    st.markdown("**Prepared by: Data ANALYST Emirhan KARAASLAN**")
    st.write("Sürüm 3.0.0 | Türkiye odaklı, çok alanlı ve genişletilebilir veri analiz platformu.")
    st.write("Siber güvenlik bölümü kamuya açık savunma duyuruları ve raporları içindir; canlı saldırı takibi veya hedef bilgisi üretmez.")
    st.write("World Bank göstergeleri yıllık yayımlanır ve gecikmeli olabilir. İl bazlı veriler için TÜİK ve ilgili kurumların yayımladığı il düzeyindeki tablolar ayrıca içe aktarılmalıdır.")
