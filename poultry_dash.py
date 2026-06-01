import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import random

# 1. إعدادات المنظومة واشتراطات الـ RTL
st.set_page_config(page_title="AI Poultry Expert System", layout="wide")
st.markdown("""<style>
    th, td { text-align: right !important; }
    div.st-ae { text-align: right !important; }
    h1, h2, h3, h4, h5, h6, p, div { direction: RTL; text-align: right; }
    .stDataFrame { direction: LTR; } 
    .kpi-card {
        background-color: #ffffff; padding: 20px; border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05); border-right: 6px solid #2563eb; margin-bottom: 15px;
    }
    .kpi-title { color: #64748b; font-size: 14px; font-weight: bold; }
    .kpi-value { color: #0f172a; font-size: 26px; font-weight: 800; }
</style>""", unsafe_allow_html=True)

st.title("🦅 منظومة العقل الاصطناعي لإدارة وتشغيل فيسيولوجيا الدواجن")
st.markdown("<p style='color:#475569;'>المنصة الرقمية المعتمدة للتحكم الفسيولوجي والهندسي بعنابر التسمين المغلقة</p>", unsafe_allow_html=True)
st.markdown("---")

# 2. شريط التحكم الجانبي الذكي
st.sidebar.header("🧬 إدارة سلالة الدورة")
selected_breed = st.sidebar.selectbox("اختر نوع السلالة المستقبلة:", ["Ross 308", "Cobb 500", "Indian River (IR)", "Arbor Acres"])

st.sidebar.markdown("---")
st.sidebar.header("🌍 الرادار الجغرافي الدولي")
selected_country = st.sidebar.selectbox("اختر الدولة المستضيفة للمشروع:", ["مصر", "المملكة العربية السعودية", "الكويت", "العراق"])
location_input = st.sidebar.text_input("📍 حدد المنطقة بدقة:", "المنطقة المركزية")

st.sidebar.markdown("---")
st.sidebar.header("🌾 إدارة التغذية")
feed_type = st.sidebar.selectbox("نوع العلف الحالي:", ["بادي سوبر 23%", "نامي سوبر 21%", "ناهي سوبر 19%"])

# 3. كتالوج السلالات المرجعي
def get_breed_standards(breed, day):
    t, h, w, fcr = 22.0, 65, 1000, 1.5
    if breed == "Ross 308":
        if day <= 7: t, h, w, fcr = 33.0 - (day-1)*0.4, 60, 42 + (day*20), 0.9 + (day*0.02)
        elif day <= 14: t, h, w, fcr = 30.2 - (day-7)*0.4, 65, 182 + (day-7)*45, 1.05 + (day-7)*0.02
        else: t, h, w, fcr = max(20.0, 27.4 - (day-14)*0.4), 70, 497 + (day-14)*85, 1.25 + (day-14)*0.03
    elif breed == "Cobb 500":
        if day <= 7: t, h, w, fcr = 32.5 - (day-1)*0.4, 60, 40 + (day*22), 0.88 + (day*0.02)
        elif day <= 14: t, h, w, fcr = 29.8 - (day-7)*0.4, 65, 194 + (day-7)*48, 1.03 + (day-7)*0.02
        else: t, h, w, fcr = max(20.0, 27.0 - (day-14)*0.4), 70, 530 + (day-14)*90, 1.22 + (day-14)*0.03
    else:
        if day <= 7: t, h, w, fcr = 33.0 - (day-1)*0.4, 60, 41 + (day*19), 0.91 + (day*0.02)
        else: t, h, w, fcr = max(20.0, 30.0 - (day-7)*0.4), 65, 180 + (day-7)*50, 1.10 + (day-7)*0.03
    return {"temp": round(t, 1), "hid": h, "weight": w, "fcr": round(fcr, 2)}

# حجز حاويات العرض المتغير
placeholder_kpis = st.empty()
placeholder_alarms = st.empty()
placeholder_vaccines = st.empty()
placeholder_charts = st.empty()

st.markdown("---")
st.subheader("🛠️ نافذة الإدخال الميداني اليومي (متصفّرة وجاهزة)")

# 4. إدارة قاعدة البيانات الحية - تفتتح بأصفار تماماً للإدخال الجديد ونظافة الشغل
if 'poultry_master_df' not in st.session_state:
    st.session_state.poultry_master_df = pd.DataFrame({
        'اليوم (Day)': [1],
        'العلف اليومي للمحطة (كيلو جرام)': [0.0],
        'سحب المياه اليومي (لتر)': [0.0], 
        'النافق اليومي (عدد رؤوس)': [0],
        'متوسط الوزن الفعلي (جرام)': [0.0]
    })

# تفعيل الإدخال الديناميكي الحر للمشرفين
edited_df = st.data_editor(st.session_state.poultry_master_df, num_rows="dynamic", use_container_width=True)
st.session_state.poultry_master_df = edited_df

# زر تصدير الدورة
csv_data = edited_df.to_csv(index=False).encode('utf-8-sig')
st.download_button("📥 تصدير تقرير الأداء الحالي (CSV)", csv_data, "Poultry_Report.csv", "text/csv")

# 5. محرك الحسابات الفسيولوجية والمناخية الكبرى
if not edited_df.empty:
    total_birds, acc_feed, total_dead = 30000, 0, 0
    days, calc_fcr, actual_w, water, feed, epef_h = [], [], [], [], [], []
    
    for idx, row in edited_df.iterrows():
        try:
            d = int(row['اليوم (Day)'])
            f_kg = float(row['العلف اليومي للمحطة (كيلو جرام)'])
            w_l = float(row['سحب المياه اليومي (لتر)'])
            dead = int(row['النافق اليومي (عدد رؤوس)'])
            w_g = float(row['متوسط الوزن الفعلي (جرام)'])
        except: continue
            
        # حماية ضد القيم الصفرية قبل أن يكتب المشرف بياناته كاملة
        if w_g == 0 or f_kg == 0 or w_l == 0:
            continue
            
        total_dead += dead
        acc_feed += f_kg
        std = get_breed_standards(selected_breed, d)
        
        days.append(d)
        water.append(w_l)
        feed.append(f_kg)
        actual_w.append(int(w_g))
        
        active_birds = total_birds - total_dead
        biomass = (active_birds * w_g) / 1000
        fcr_val = acc_feed / biomass if biomass > 0 else std["fcr"]
        calc_fcr.append(round(fcr_val, 2))
        
        livability = (active_birds / total_birds) * 100
        epef_val = (livability * (w_g / 1000) * 100) / (d * fcr_val) if fcr_val > 0 and d > 0 else 0
        epef_h.append(round(epef_val, 1))
        
    if days:
        last_day = days[-1]
        std = get_breed_standards(selected_breed, last_day)
        f_fcr, f_w, liv_pct, f_epef = calc_fcr[-1], actual_w[-1], ((total_birds - total_dead)/total_birds)*100, epef_h[-1]
        w_f_ratio = water[-1] / feed[-1] if feed[-1] > 0 else 0

        # 6. تحديث المراية العليا (KPIs)
        with placeholder_kpis.container():
            st.markdown(f"### 📊 مراقبة كفاءة الأداء [ {selected_country} - {selected_breed} ]")
            c1, c2, c3, c4 = st.columns(4)
            
            c1.markdown(f"<div class='kpi-card'><div class='kpi-title'>🏆 كفاءة الإنتاج (EPEF)</div><div class='kpi-value'>{f_epef}</div></div>", unsafe_allow_html=True)
            c2.markdown(f"<div class='kpi-card'><div class='kpi-title'>🐓 معامل التحويل (FCR)</div><div class='kpi-value'>{f_fcr:.2f}</div><div style='font-size:12px; color:#64748b;'>الكتالوج: {std['fcr']}</div></div>", unsafe_allow_html=True)
            c3.markdown(f"<div class='kpi-card'><div class='kpi-title'>🎯 حيوية القطيع</div><div class='kpi-value'>{liv_pct:.2f} %</div><div style='font-size:12px; color:red;'>النافق: {total_dead}</div></div>", unsafe_allow_html=True)
            c4.markdown(f"<div class='kpi-card'><div class='kpi-title'>⚖️ الوزن الميداني الفعلي</div><div class='kpi-value'>{f_w} ج</div><div style='font-size:12px; color:green;'>الانحراف: {int(f_w - std['weight'])} ج</div></div>", unsafe_allow_html=True)
            
            st.info(f"💧 معدل استهلاك (المياه : العلف) = **1 : {w_f_ratio:.2f}** | حالة جدار الأمعاء والامتصاص: **{'مستقرة ونشطة' if 1.6 <= w_f_ratio <= 2.2 else 'إنذار خطر معوي / إسهال'}**")

        # 7. مركز اتخاذ القرار الآلي ورادار الطقس القياسي
        with placeholder_alarms.container():
            st.subheader("🤖 مركز التحليل واتخاذ القرار البيئي والفسيولوجي الآلي")
            env_temp, env_hid, env_ammonia = round(std["temp"] + random.uniform(-0.5, 0.5), 1), int(std["hid"] + random.randint(-2, 2)), 12
            st.write(f"🛰️ **المستشعرات الافتراضية:** حرارة الكتالوج المطلوبة: `{env_temp}°C` | رطوبة: `{env_hid}%` | أمونيا آمنة: `{env_ammonia} ppm` | النطاق الجغرافي: `{selected_country}`")
            
            if f_fcr > std["fcr"] + 0.15:
                st.error(f"🔬 **إنذار فسيولوجيا هضم وتقييم علف:** معامل التحويل ({f_fcr:.2f}) مرتفع عن الكتالوج. يرجى فحص كفاءة امتصاص الدهون (Lipid Absorption) وتكوين الـ (Mixed Micelles)؛ قد يكون هناك نشاط كوكسيديا يعيق الاستفادة من العليقة `{feed_type}`.")
            if w_f_ratio > 2.2:
                st.error(f"❌ **إنذار إسهال فسيولوجي وغرق الفرشة:** معدل استهلاك المياه بالنسبة للعلف حاد ({w_f_ratio:.2f}). مراجع ملوحة المياه فوراً وضخ مطهر معوي.")
            if f_fcr <= std["fcr"] + 0.15 and w_f_ratio <= 2.2:
                st.success(f"✅ المؤشرات الحيوية والامتصاص المعوي في وضع مثالي ومطابق لكتالوج {selected_breed}.")

        # 8. برامج التحصينات والأمان الحيوي اليومي
        with placeholder_vaccines.container():
            st.subheader("🛡️ بروتوكول الأمان الحيوي والتحصين الوقائي اليومي")
            if last_day <= 3: st.warning("🧬 **بروتوكول الاستقبال:** ضخ محلول جفاف وفيتامينات استقبال ومراقبة جودة مياه الشرب للكتكوت.")
            elif 4 <= last_day <= 8: st.warning("🦠 **تحصين عمر 7 أيام:** موعد تحصين (هيتشنر B1 + IB) رش أو تقطير. الإجراء: إيقاف الشفاطات لـ 15 دقيقة وضخ رافع مناعة.")
            elif 9 <= last_day <= 14: st.warning("🦠 **تحصين الجمبورو (Gumboro) - عمر 12 يوم:** في مياه الشرب مع تعطيش القطيع من 1.5 إلى 2 ساعة لضمان توزيع المناعة بالتساوي.")
            else: st.warning("🛡️ **الأمان الحيوي للأعمار الكبيرة:** تشغيل نظام تعقيم الإطارات والأحذية بالفوم، وضبط تهوية الأمونيا لحماية السلامة التنفسية.")

        # 9. الرسم البياني الاحترافي
        with placeholder_charts.container():
            st.subheader("📈 منحنيات النمو الميداني وكفاءة الإنتاج")
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=days, y=actual_w, mode='lines+markers', name='الوزن الفعلي (جرام)', line=dict(color='#1e40af', width=3)))
            cat_w = [get_breed_standards(selected_breed, d)["weight"] for d in days]
            fig.add_trace(go.Scatter(x=days, y=cat_w, mode='lines', name='المعيار القياسي للكتالوج', line=dict(color='#64748b', dash='dash')))
            fig.add_trace(go.Scatter(x=days, y=epef_h, mode='lines+markers', name='مؤشر EPEF التراكمي', line=dict(color='#b91c1c', dash='dot'), yaxis="y2"))
            
            fig.update_layout(
                paper_bgcolor='#ffffff', plot_bgcolor='#ffffff',
                xaxis=dict(title="عمر القطيع بالأيام", gridcolor='#f1f5f9', title_font=dict(color='#1e293b')),
                yaxis=dict(title="وزن الطائر (جرام)", gridcolor='#f1f5f9', title_font=dict(color='#1e40af')),
                yaxis2=dict(title="مؤشر EPEF", title_font=dict(color='#b91c1c'), overlaying="y", side="right"),
                legend=dict(orientation="h", y=1.1, x=1)
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("💡 الجدول متصفّر وجاهز تماماً للدورة الجديدة. يرجى إدخال بيانات اليوم (Day 1) والأوزان والسحب الفعلي للمحطة لبدء التحليل الفوري الكلي.")
