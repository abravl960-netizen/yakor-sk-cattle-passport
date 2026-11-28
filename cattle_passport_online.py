import streamlit as st
import pandas as pd
from datetime import date, timedelta
from io import BytesIO
from supabase import create_client

st.set_page_config(page_title="Якорь СК | Цифровой паспорт стада", page_icon="⚓", layout="wide")
st.markdown("""<style>
:root{--yakor-navy:#102b46;--yakor-blue:#244f78;--yakor-soft:#edf3f8;--yakor-ink:#17324d;--yakor-muted:#698098}
.block-container{padding-top:1rem;padding-bottom:2.4rem;max-width:1450px}
[data-testid="stAppViewContainer"]{background:#f5f7fa}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#102b46 0%,#173b5d 75%,#102b46 100%)}
[data-testid="stSidebar"] *{color:#edf4fb!important}
[data-testid="stSidebar"] [data-testid="stRadio"] label{padding:6px 4px;border-radius:9px}
[data-testid="stMetric"]{background:linear-gradient(145deg,#fff,#f8fbfd);padding:17px 18px;border-radius:18px;border:1px solid #dce6ef;box-shadow:0 4px 16px rgba(23,50,77,.045)}
[data-testid="stMetricValue"]{color:#173b5d!important;font-weight:800!important}
[data-testid="stMetricLabel"]{color:#60758a!important;font-weight:600!important}
.stButton button,[data-testid="stFormSubmitButton"] button{border-radius:11px;font-weight:600}
[data-testid="stDataFrame"]{border:1px solid #dce6ef;border-radius:14px;overflow:hidden}
.hero-card{background:linear-gradient(110deg,rgba(16,43,70,.98) 0%,rgba(36,79,120,.93) 56%,rgba(58,101,140,.88) 100%);padding:30px 34px;border-radius:24px;color:white;margin:0 0 22px 0;box-shadow:0 10px 28px rgba(16,43,70,.16);position:relative;overflow:hidden}
.hero-card h1{color:white!important;margin:5px 0 8px 0;font-size:2.5rem;letter-spacing:.02em}
.hero-card p{color:#e3edf6!important;font-size:1.05rem;margin:0}
.hero-card:after{content:'⚓';position:absolute;right:5%;top:-18px;font-size:9rem;opacity:.08;transform:rotate(-12deg)}
.info-card{background:#fff;border:1px solid #dce6ef;border-radius:18px;padding:18px 20px;margin:8px 0;color:#17324d;box-shadow:0 4px 14px rgba(23,50,77,.04)}
.info-card h3{margin-top:0;color:#173b5d}
.kicker{letter-spacing:.12em;text-transform:uppercase;font-size:.78rem;font-weight:700;color:#bcd3e6}
.section-head{color:#173b5d;font-weight:750}

/* High-contrast readability fixes */
[data-testid="stAppViewContainer"], [data-testid="stMain"]{
  color:#172b40!important;
}
[data-testid="stMain"] p,[data-testid="stMain"] li,
[data-testid="stMain"] label,[data-testid="stMain"] span,
[data-testid="stMain"] div:not([data-testid="stMetricValue"]){
  color:inherit;
}
[data-testid="stMain"] h1,[data-testid="stMain"] h2,
[data-testid="stMain"] h3,[data-testid="stMain"] h4{
  color:#173b5d!important;
}
[data-testid="stMain"] [data-testid="stMarkdownContainer"] p,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] li{
  color:#263c52!important;
}
[data-testid="stMain"] input,[data-testid="stMain"] textarea,
[data-testid="stMain"] [data-baseweb="select"] *,
[data-testid="stMain"] [data-baseweb="input"] *{
  color:#172b40!important;
}
[data-testid="stMain"] button{
  color:#173b5d!important;
}
[data-testid="stSidebar"]{
  color:#f1f6fb!important;
}
[data-testid="stSidebar"] p,[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span,[data-testid="stSidebar"] div{
  color:#f1f6fb!important;
}
.info-card,.info-card *{color:#17324d!important}
.hero-card,.hero-card *{color:#ffffff!important}
.hero-card p{color:#e3edf6!important}
.kicker{color:#bcd3e6!important}
[data-testid="stMetricLabel"]{color:#536b82!important}
[data-testid="stMetricValue"]{color:#173b5d!important}

.home-banner{display:flex;align-items:center;justify-content:space-between;gap:20px;padding:30px 34px;border-radius:24px;margin:8px 0 22px;background:linear-gradient(110deg,rgba(12,36,59,.97),rgba(35,79,119,.9)),url('https://images.unsplash.com/photo-1516467508483-a7212febe31a?auto=format&fit=crop&w=1600&q=80');background-size:cover;background-position:center;color:white;min-height:170px;box-shadow:0 12px 30px rgba(16,43,70,.13)}
.home-banner h2{color:#fff!important;font-size:1.75rem;margin:7px 0 10px}.home-banner p{color:#e4eef7!important;margin:0}.banner-eyebrow{font-size:.78rem;letter-spacing:.13em;font-weight:700;color:#bcd3e6}.anchor-mark{font-size:5.5rem;opacity:.7;padding:0 22px}.kpi-card{background:white;border:1px solid #dce6ef;border-radius:18px;padding:18px 20px;min-height:145px;box-shadow:0 5px 18px rgba(23,50,77,.05);margin-bottom:10px}.kpi-icon{font-size:1.5rem;margin-bottom:10px}.kpi-label{font-size:.72rem;letter-spacing:.08em;font-weight:750;color:#71859a!important}.kpi-value{font-size:1.8rem;font-weight:800;color:#173b5d!important;margin-top:7px}.panel-title{font-size:1.12rem;font-weight:800;color:#173b5d;margin:12px 0}.dashboard-panel{background:white;border:1px solid #dce6ef;border-radius:18px;padding:18px 20px;margin:6px 0 12px;box-shadow:0 4px 14px rgba(23,50,77,.04)}.dashboard-panel h3{margin:0 0 8px;color:#173b5d!important}.dashboard-panel p{color:#536b82!important}.location-chip{display:inline-block;padding:6px 10px;background:#edf3f8;border-radius:999px;font-size:.8rem;color:#244f78!important;margin-bottom:10px}
\n
/* V4 visual correction: image hero and high contrast form controls */
.hero-card{background:linear-gradient(90deg,rgba(10,30,49,.96) 0%,rgba(18,53,82,.88) 55%,rgba(18,53,82,.48) 100%),url('https://images.unsplash.com/photo-1516467508483-a7212febe31a?auto=format&fit=crop&w=1800&q=85') center/cover!important;min-height:235px;padding:42px 44px!important;border-radius:26px!important;display:flex;flex-direction:column;justify-content:center;border:1px solid rgba(255,255,255,.12)}
.hero-card h1{font-size:3rem!important;letter-spacing:.06em!important;text-shadow:0 2px 15px rgba(0,0,0,.25)}
.hero-card p{max-width:760px!important;font-size:1.12rem!important}
.hero-card:after{content:'⚓';right:4%;top:16px;font-size:8rem;opacity:.16}
.home-banner{min-height:235px!important;padding:42px 44px!important;border:1px solid rgba(255,255,255,.12)}
/* Inputs: prevent inherited transparent/light text and ensure placeholders remain legible */
[data-testid='stMain'] input,[data-testid='stMain'] textarea,[data-testid='stMain'] [data-baseweb='input'] input,[data-testid='stMain'] [data-baseweb='textarea'] textarea{background-color:#fff!important;color:#172b40!important;-webkit-text-fill-color:#172b40!important;caret-color:#173b5d!important;border-color:#b9c9d8!important}
[data-testid='stMain'] input::placeholder,[data-testid='stMain'] textarea::placeholder,[data-testid='stMain'] [data-baseweb='input'] input::placeholder,[data-testid='stMain'] [data-baseweb='textarea'] textarea::placeholder{color:#62778c!important;opacity:1!important;-webkit-text-fill-color:#62778c!important}
[data-testid='stMain'] [data-baseweb='input'],[data-testid='stMain'] [data-baseweb='textarea']{background:#fff!important}
[data-testid='stMain'] [data-baseweb='select'] div{color:#172b40!important}
[data-testid='stMain'] [data-testid='stForm']{background:#fff!important;border:1px solid #d9e3ec!important;border-radius:18px!important;padding:18px!important}
[data-testid='stMain'] [data-testid='stForm'] label{color:#263c52!important}
[data-testid='stMain'] [data-testid='stFormSubmitButton'] button{background:#173b5d!important;color:#fff!important;border:0!important}
[data-testid='stMain'] button[kind='primary']{background:#173b5d!important;color:#fff!important}
[data-testid='stMain'] button[kind='secondary']{background:#fff!important;color:#173b5d!important;border:1px solid #c7d5e2!important}
[data-testid='stMain'] [data-testid='stAlert']{border-radius:12px}
[data-testid='stSidebar'] [data-testid='stButton'] button{background:#fff!important;color:#173b5d!important}

</style>""", unsafe_allow_html=True)

def make_client():
    return create_client(st.secrets["supabase"]["url"], st.secrets["supabase"]["key"])

if "sb_client" not in st.session_state:
    st.session_state.sb_client = make_client()
sb = st.session_state.sb_client

# Login / guest entry
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "guest_mode" not in st.session_state:
    st.session_state.guest_mode = False
if not st.session_state.logged_in and not st.session_state.guest_mode:
    st.markdown("<div class='hero-card'><div class='kicker'>Цифровая система учета</div><h1>ЯКОРЬ СК</h1><p>Единый облачный реестр животных, журнал хозяйственных и ветеринарных работ, учет молока.</p></div>", unsafe_allow_html=True)
    lcol, rcol = st.columns([1.15, .85], gap="large")
    with lcol:
        st.markdown("<div class='info-card'><h3>О системе</h3><p>Паспорт КРС · Якорь СК — цифровой инструмент для ведения индивидуальных карточек животных, регистрации выполненных работ и учета молочной продуктивности.</p><p>Данные доступны в соответствии с назначенной ролью пользователя.</p></div>", unsafe_allow_html=True)
        st.markdown("<div class='info-card'><h3>Основные возможности</h3><ul><li>Индивидуальные цифровые паспорта</li><li>Журнал работ и ветеринарных мероприятий</li><li>Ежедневный учет молока</li><li>Сводная статистика и выгрузка отчетов</li></ul></div>", unsafe_allow_html=True)
        st.markdown("<div class='info-card'><h3>📍 Место работы системы</h3><p><b>Хозяйство:</b> Якорь СК</p><p><b>Расположение:</b> село Якорь, Казахстан</p><p><a href=\"https://www.google.com/maps/search/?api=1&query=Село+Якорь+Казахстан\" target=\"_blank\">Открыть местоположение на карте</a></p><p><b>Назначение:</b> цифровой учет и мониторинг поголовья КРС</p></div>", unsafe_allow_html=True)
    with rcol:
        st.markdown("<div class='info-card'><h3>Вход в систему</h3><p>Введите учетные данные сотрудника.</p></div>", unsafe_allow_html=True)
        with st.form("login_form"):
            email=st.text_input("Логин (email)")
            password=st.text_input("Пароль",type="password")
            submit=st.form_submit_button("Войти",type="primary",use_container_width=True)
        if submit:
            try:
                auth=make_client()
                auth.auth.sign_in_with_password({"email":email.strip(),"password":password})
                st.session_state.sb_client=auth
                st.session_state.logged_in=True
                st.rerun()
            except Exception as e:
                st.error("Не удалось войти. Проверьте логин и пароль.")
        if st.button("Войти как гость",use_container_width=True):
            st.session_state.guest_mode=True
            st.rerun()
        with st.expander("Все логины и пароли (демо)"):
            st.warning("Демонстрационные аккаунты. Не используйте эти пароли для реальных данных.")
            demo_accounts = pd.DataFrame([
                {"Роль": "Руководитель", "Логин": "demo_manager@yakor-sk.kz", "Пароль": "123123"},
                {"Роль": "Ветеринар", "Логин": "demo_vet@yakor-sk.kz", "Пароль": "456456"},
                {"Роль": "Работник по уходу", "Логин": "demo_worker1@yakor-sk.kz", "Пароль": "123456"},
                {"Роль": "Дояр", "Логин": "demo_worker2@yakor-sk.kz", "Пароль": "654321"},
            ])
            st.dataframe(demo_accounts,use_container_width=True,hide_index=True)
            st.caption("Гость: вход без логина и пароля.")
    st.stop()

if st.session_state.logged_in:
    try:
        profile=sb.rpc("get_my_role").execute().data
        profile=profile[0] if profile else None
        if not profile or not profile.get("active"):
            st.error("Профиль не найден или отключён. Обратитесь к руководителю.")
            st.stop()
        role=profile.get("role")
        employee_name=profile.get("employee_name") or ""
        st.sidebar.write(f"**Пользователь:** {profile.get('full_name','')} · {role}")
    except Exception as e:
        st.error("Не удалось получить профиль пользователя. Проверьте RPC get_my_role и политики Supabase.")
        st.code(str(e)); st.stop()
else:
    role="guest"
    employee_name=""
    st.sidebar.write("**Режим гостя**")
    st.sidebar.warning("Гостевой режим — только сводная статистика")

if st.sidebar.button("Выйти"):
    try:
        if st.session_state.logged_in: sb.auth.sign_out()
    except Exception: pass
    for k in ["sb_client","logged_in","guest_mode"]:
        if k in st.session_state: del st.session_state[k]
    st.rerun()

def fetch(table):
    return sb.table(table).select("*").execute().data

def save_animal(data):
    sb.table("animals").upsert(data,on_conflict="tag").execute()

def save_work_for_tags(tags,payload):
    sb.table("works").insert([{"tag":t,**payload} for t in tags]).execute()

def save_milk(tag,record_date,morning,evening,notes):
    payload={"tag":tag,"record_date":str(record_date),"morning":float(morning),"evening":float(evening),"notes":notes}
    sb.table("milk_records").upsert(payload,on_conflict="tag,record_date").execute()

def excel_bytes(sheets):
    buf=BytesIO()
    with pd.ExcelWriter(buf,engine="openpyxl") as writer:
        for name,df in sheets.items():
            df.to_excel(writer,index=False,sheet_name=name[:31])
    buf.seek(0)
    return buf.getvalue()

if role=="guest":
    st.markdown("<div class='hero-card'><div class='kicker'>Обзор хозяйства</div><h1>ЯКОРЬ СК</h1><p>Цифровой мониторинг поголовья, хозяйственных процессов и молочной продуктивности.</p></div>", unsafe_allow_html=True)
    st.markdown("### 📍 О хозяйстве")
    g1,g2=st.columns([1.25,.75],gap="large")
    with g1:
        st.markdown("<div class='info-card'><h3>Якорь СК</h3><p>Облачный цифровой паспорт КРС — система учета животных, журналирования работ и молочной продуктивности.</p><p><b>Расположение:</b> село Якорь, Казахстан.</p><p><b>Что отслеживается:</b> поголовье, зарегистрированные хозяйственные и ветеринарные работы, молочная продуктивность.</p></div>",unsafe_allow_html=True)
        st.markdown("<div class='info-card'><h3>Открытая сводка</h3><p>В гостевом режиме доступна только агрегированная статистика. Индивидуальные карточки животных и сведения о сотрудниках не раскрываются в интерфейсе.</p></div>",unsafe_allow_html=True)
    with g2:
        st.markdown("<div class='info-card'><h3>Система учета</h3><ul><li>Единый цифровой реестр</li><li>История выполненных работ</li><li>Учет утреннего и вечернего удоя</li><li>Сводные показатели хозяйства</li></ul></div>",unsafe_allow_html=True)
    st.markdown("### 📊 Ключевые показатели")
    try:
        ga=sb.table("animals").select("tag").execute().data
        gm=sb.table("milk_records").select("morning,evening").execute().data
        gw=sb.table("works").select("employee").execute().data
        milk_sum=sum(float(x.get("morning") or 0)+float(x.get("evening") or 0) for x in gm)
        staff=set()
        for w in gw:
            for n in str(w.get("employee") or "").replace("\n",",").split(","):
                if n.strip(): staff.add(n.strip())
        a,b,c=st.columns(3)
        a.metric("Поголовье в реестре",len(ga)); b.metric("Общий удой, л",f"{milk_sum:,.1f}"); c.metric("Участники журнала работ",len(staff))
    except Exception:
        st.error("Не удалось загрузить сводные показатели.")
    st.markdown("[📍 Найти село Якорь на карте](https://www.google.com/maps/search/?api=1&query=Село+Якорь+Казахстан)")
    st.stop()

st.markdown("<div class='hero-card'><div class='kicker'>ЦИФРОВАЯ СИСТЕМА УПРАВЛЕНИЯ ХОЗЯЙСТВОМ</div><h1>ЯКОРЬ СК</h1><p>Цифровой паспорт стада · Реестр животных · История работ · Молочная продуктивность</p></div>",unsafe_allow_html=True)
try:
    animals=pd.DataFrame(fetch("animals")); works=pd.DataFrame(fetch("works")); milk=pd.DataFrame(fetch("milk_records"))
except Exception as e:
    st.error("Не удалось прочитать таблицы Supabase. Проверьте таблицы, права API и настройки доступа.")
    st.code(str(e)); st.stop()

animal_cols=["tag","owner_name","profession","breed","sex","birth_date","notes"]
work_cols=["tag","work_date","work_type","employee","profession","description","result"]
milk_cols=["id","tag","record_date","morning","evening","notes"]
if animals.empty: animals=pd.DataFrame(columns=animal_cols)
if works.empty: works=pd.DataFrame(columns=work_cols)
if milk.empty: milk=pd.DataFrame(columns=milk_cols)
for col in milk_cols:
    if col not in milk.columns: milk[col]=None
if not milk.empty:
    milk["morning"]=pd.to_numeric(milk["morning"],errors="coerce").fillna(0)
    milk["evening"]=pd.to_numeric(milk["evening"],errors="coerce").fillna(0)
    milk["total"]=milk["morning"]+milk["evening"]
    milk["record_date"]=pd.to_datetime(milk["record_date"],errors="coerce")

# Работники видят назначенные им животные через employee_animals, а не совпадение имени в карточке.
worker_kind = "care" if employee_name.strip().lower() in {"работник 1", "работник по уходу"} else "milker" if employee_name.strip().lower() in {"работник 2", "дояр"} else "other"
if role=="worker":
    try:
        assigned = pd.DataFrame(fetch("employee_animals"))
        assigned_tags = assigned.loc[assigned.employee_name.astype(str)==employee_name, "tag"].astype(str).tolist() if not assigned.empty and "employee_name" in assigned.columns and "tag" in assigned.columns else []
        animals=animals[animals.tag.astype(str).isin(assigned_tags)].copy()
        works=works[works.tag.astype(str).isin(assigned_tags)].copy()
        milk=milk[milk.tag.astype(str).isin(assigned_tags)].copy()
    except Exception as e:
        st.error("Не удалось загрузить назначенных животных. Проверьте политики employee_animals в Supabase.")
        st.code(str(e)); st.stop()
    if worker_kind == "care":
        milk=milk.iloc[0:0]
    elif worker_kind == "milker":
        # Дояр видит записи молока по назначенным животным.
        pass
    else:
        st.warning("Для этого аккаунта не задана специализация. Обратитесь к руководителю.")
        milk=milk.iloc[0:0]

# Общие показатели — выводятся в полноценном блоке главной страницы.
milk_total=float(milk["total"].sum()) if not milk.empty else 0
pages=["Главная / Реестр","Паспорт животного","Добавить животное","Добавить работу","Учет молока","Аналитика","Импорт Excel","Экспорт Excel"]
if role=="worker":
    if worker_kind == "care":
        pages=["Главная / Реестр","Паспорт животного","Добавить работу"]
    elif worker_kind == "milker":
        pages=["Главная / Реестр","Паспорт животного","Учет молока"]
    else:
        pages=["Главная / Реестр","Паспорт животного"]
page=st.sidebar.radio("Навигация",pages)
tags_list=animals.tag.astype(str).tolist() if not animals.empty else []

if page=="Главная / Реестр":
    # Полноценная главная: KPI, приветствие, сводки, график и журнал последних событий.
    st.markdown("<div class='home-banner'><div><div class='banner-eyebrow'>УПРАВЛЕНИЕ ХОЗЯЙСТВОМ · ЯКОРЬ СК</div><h2>Добро пожаловать в цифровое хозяйство</h2><p>Все ключевые данные стада — в одном рабочем пространстве.</p></div><div class='anchor-mark'>⚓</div></div>",unsafe_allow_html=True)
    if role == "worker" and worker_kind == "care":
        metric_items=[("НАЗНАЧЕНО ЖИВОТНЫХ",len(animals),"🐄"),("ЗАПИСИ О РАБОТАХ",len(works),"📋")]
    else:
        metric_items=[("ПОГОЛОВЬЕ",len(animals),"🐄"),("ЖУРНАЛ РАБОТ",len(works),"📋"),("ЗАПИСИ МОЛОКА",len(milk),"🥛"),("ОБЩИЙ УДОЙ",f"{milk_total:,.1f} л","📈")]
    mcols=st.columns(len(metric_items))
    for mc,(label,value,emoji) in zip(mcols,metric_items):
        mc.markdown(f"<div class='kpi-card'><div class='kpi-icon'>{emoji}</div><div class='kpi-label'>{label}</div><div class='kpi-value'>{value}</div></div>",unsafe_allow_html=True)
    left,right=st.columns([1.45,1],gap="large")
    with left:
        st.markdown("<div class='panel-title'>Молочная продуктивность</div>",unsafe_allow_html=True)
        if not milk.empty and not (role=="worker" and worker_kind=="care"):
            chartdata=milk.dropna(subset=["record_date"]).copy()
            if not chartdata.empty:
                chartdata=chartdata.groupby(chartdata.record_date.dt.date)["total"].sum().sort_index().tail(30)
                st.line_chart(chartdata, use_container_width=True)
                st.caption("Суммарный удой по дням · последние 30 дат с данными")
            else: st.info("Пока нет данных для графика.")
        else: st.info("График молочной продуктивности недоступен для этой роли или пока нет записей.")
    with right:
        st.markdown("<div class='panel-title'>О хозяйстве</div><div class='dashboard-panel'><div class='location-chip'>⌖ Село Якорь · Казахстан</div><h3>Якорь СК</h3><p>Цифровой учет поголовья, выполненных работ и продуктивности.</p><a href='https://www.google.com/maps/search/?api=1&query=Село+Якорь+Казахстан' target='_blank'>Открыть на карте ↗</a></div>",unsafe_allow_html=True)
        st.markdown("<div class='dashboard-panel'><h3>Рабочие разделы</h3><p>Реестр животных · История · Хозяйственные работы" + (" · Молоко" if not (role=="worker" and worker_kind=="care") else "") + "</p></div>",unsafe_allow_html=True)
    st.markdown("<div class='panel-title'>Последние события</div>",unsafe_allow_html=True)
    evcol1,evcol2=st.columns(2,gap="large")
    with evcol1:
        st.markdown("<div class='dashboard-panel'><h3>Последние работы</h3></div>",unsafe_allow_html=True)
        if not works.empty:
            recent=works.sort_values("work_date",ascending=False).head(5).copy()
            recent=recent.rename(columns={"tag":"Номер","work_date":"Дата","work_type":"Вид работы","employee":"Участники","description":"Описание","result":"Результат"})
            st.dataframe(recent[[c for c in ["Номер","Дата","Вид работы","Участники"] if c in recent.columns]],use_container_width=True,hide_index=True)
        else: st.caption("Нет зарегистрированных работ.")
    with evcol2:
        st.markdown("<div class='dashboard-panel'><h3>Последние записи молока</h3></div>",unsafe_allow_html=True)
        if not milk.empty and not (role=="worker" and worker_kind=="care"):
            recentmilk=milk.sort_values("record_date",ascending=False).head(5).copy()
            recentmilk["record_date"]=recentmilk["record_date"].dt.strftime("%Y-%m-%d")
            recentmilk=recentmilk.rename(columns={"tag":"Номер","record_date":"Дата","morning":"Утро, л","evening":"Вечер, л","total":"Всего, л"})
            st.dataframe(recentmilk[[c for c in ["Номер","Дата","Утро, л","Вечер, л","Всего, л"] if c in recentmilk.columns]],use_container_width=True,hide_index=True)
        else: st.caption("Нет доступных записей молока.")
    st.divider()
    st.subheader("Реестр животных")
    search=st.text_input("🔎 Поиск по номеру, сотрудникам, породе")
    view=animals.copy()
    if search and not view.empty: view=view[view.astype(str).apply(lambda c:c.str.contains(search,case=False,na=False)).any(axis=1)]
    if view.empty: st.info("Пока нет записей или по запросу ничего не найдено.")
    else:
        cols=[c for c in animal_cols if c in view.columns]
        st.dataframe(view[cols].rename(columns={"tag":"Номер","owner_name":"Сотрудники","profession":"Профессии","breed":"Порода","sex":"Пол","birth_date":"Дата рождения","notes":"Примечание"}),use_container_width=True,hide_index=True)
    if not works.empty:
        st.subheader("Последние выполненные работы")
        recent=works.sort_values("work_date",ascending=False).head(10).rename(columns={"tag":"Номер животного","work_date":"Дата","work_type":"Вид работы","employee":"Участники","profession":"Профессии","description":"Описание","result":"Результат"})
        st.dataframe(recent,use_container_width=True,hide_index=True)
    if not milk.empty and not (role=="worker" and worker_kind=="care"):
        st.subheader("Последние записи молока")
        recentmilk=milk.sort_values("record_date",ascending=False).head(10).copy()
        recentmilk["record_date"]=recentmilk["record_date"].dt.strftime("%Y-%m-%d")
        recentmilk=recentmilk.rename(columns={"tag":"Номер","record_date":"Дата","morning":"Утро, л","evening":"Вечер, л","total":"Всего, л","notes":"Примечание"})
        st.dataframe(recentmilk[[c for c in ["Номер","Дата","Утро, л","Вечер, л","Всего, л","Примечание"] if c in recentmilk.columns]],use_container_width=True,hide_index=True)

elif page=="Паспорт животного":
    st.subheader("Индивидуальный паспорт")
    if animals.empty: st.info("Сначала добавьте животных или загрузите Excel.")
    else:
        tag=st.selectbox("Выберите номер животного",tags_list)
        row=animals[animals.tag.astype(str)==tag].iloc[0]
        a,b=st.columns([1,2])
        with a: st.markdown("### 🐄"); st.markdown(f"## № {tag}"); st.caption("Цифровой паспорт животного")
        with b:
            st.markdown("#### Основные сведения")
            for k,v in {"Сотрудники":row.get("owner_name"),"Профессии":row.get("profession"),"Порода":row.get("breed"),"Пол":row.get("sex"),"Дата рождения":row.get("birth_date"),"Примечание":row.get("notes")}.items(): st.write(f"**{k}:** {v if pd.notna(v) and str(v).strip() else '—'}")
        history=works[works.tag.astype(str)==tag] if not works.empty else pd.DataFrame()
        st.markdown("#### История выполненных работ")
        if history.empty: st.info("История пока пустая.")
        else:
            for _,w in history.sort_values("work_date",ascending=False).iterrows():
                with st.expander(f"{w.get('work_date','')} · {w.get('work_type','')} · {w.get('employee','')}"):
                    st.write("**Участники:**",w.get("employee") or "—"); st.write("**Профессии / роли:**",w.get("profession") or "—"); st.write("**Описание:**",w.get("description") or "—"); st.write("**Результат:**",w.get("result") or "—")
        st.markdown("#### Удой")
        mh=milk[milk.tag.astype(str)==tag].copy() if not milk.empty else pd.DataFrame()
        if mh.empty: st.info("Записей молока пока нет.")
        else:
            mh=mh.sort_values("record_date"); st.metric("Общий удой по записям, л",f"{mh.total.sum():,.2f}")
            st.line_chart(mh.set_index("record_date")["total"])
            disp=mh.copy(); disp["record_date"]=disp["record_date"].dt.strftime("%Y-%m-%d")
            st.dataframe(disp.rename(columns={"record_date":"Дата","morning":"Утро, л","evening":"Вечер, л","total":"Всего, л","notes":"Примечание"})[["Дата","Утро, л","Вечер, л","Всего, л","notes"]],use_container_width=True,hide_index=True)

elif page=="Добавить животное":
    st.subheader("Создать паспорт")
    with st.form("animal_form"):
        tag=st.text_input("Номер животного / бирки *"); owner=st.text_input("ФИО сотрудников (если несколько — перечислите через запятую)"); profession=st.text_input("Профессии сотрудников")
        breed=st.text_input("Порода"); sex=st.selectbox("Пол",["","Самка","Самец"]); birth=st.date_input("Дата рождения",value=None); notes=st.text_area("Примечание"); submit=st.form_submit_button("Создать паспорт")
    if submit:
        if not tag.strip(): st.error("Укажите идентификационный номер животного.")
        else:
            try: save_animal({"tag":tag.strip(),"owner_name":owner,"profession":profession,"breed":breed,"sex":sex,"birth_date":str(birth) if birth else "","notes":notes}); st.success(f"Паспорт №{tag} сохранён!"); st.rerun()
            except Exception as e: st.error(f"Не удалось сохранить: {e}")

elif page=="Добавить работу":
    st.subheader("Добавить выполненную работу")
    st.caption("Одна запись может быть добавлена сразу в паспорта нескольких животных.")
    with st.form("work_form"):
        selected=st.multiselect("Выберите одно или несколько животных *",tags_list); work_date=st.date_input("Дата выполнения",value=date.today()); work_options=["Кормление / уход","Уборка","Перемещение"] if role=="worker" else ["Ветеринарный осмотр","Вакцинация","Лечение","Обработка","Кормление / уход","Уборка","Перемещение","Другое"]; work_type=st.selectbox("Тип работы",work_options)
        employee=st.text_area("ФИО участвовавших сотрудников *",placeholder="ФИО через запятую или с новой строки"); profession=st.text_area("Профессии / роли участников",placeholder="Ветеринар, зоотехник, помощник"); description=st.text_area("Что было выполнено? *"); result=st.text_area("Результат / комментарий"); submit=st.form_submit_button("Сохранить для выбранных животных")
    if submit:
        if not selected or not employee.strip() or not description.strip(): st.error("Выберите животных и заполните участников и описание.")
        else:
            try: save_work_for_tags(selected,{"work_date":str(work_date),"work_type":work_type,"employee":employee.strip(),"profession":profession.strip(),"description":description.strip(),"result":result.strip()}); st.success(f"Запись добавлена в паспорта {len(selected)} животных."); st.rerun()
            except Exception as e: st.error(f"Не удалось сохранить: {e}")

elif page=="Учет молока":
    st.subheader("🥛 Учет молока")
    if not tags_list: st.info("Сначала добавьте животных в реестр.")
    else:
        with st.form("milk_form"):
            tag=st.selectbox("Корова / номер бирки *",tags_list); record_date=st.date_input("Дата",value=date.today()); morning=st.number_input("Утренний удой, л",min_value=0.0,step=0.5); evening=st.number_input("Вечерний удой, л",min_value=0.0,step=0.5); notes=st.text_input("Примечание"); submit=st.form_submit_button("Сохранить удой")
        if submit:
            try: save_milk(tag,record_date,morning,evening,notes); st.success(f"Удой №{tag} за {record_date} сохранён/обновлён."); st.rerun()
            except Exception as e: st.error(f"Не удалось сохранить запись: {e}")
    st.divider(); st.subheader("История молока")
    if milk.empty: st.info("Пока нет записей молока.")
    else:
        filter_tag=st.selectbox("Фильтр по животному",["Все"]+tags_list,key="milk_filter_tag"); start=st.date_input("С",value=date.today()-timedelta(days=30),key="milk_start"); end=st.date_input("По",value=date.today(),key="milk_end")
        filtered=milk.copy(); filtered=filtered[(filtered.record_date.dt.date>=start)&(filtered.record_date.dt.date<=end)]
        if filter_tag!="Все": filtered=filtered[filtered.tag.astype(str)==filter_tag]
        if filtered.empty: st.info("За выбранный период записей нет.")
        else:
            st.metric("Молока за выбранный период, л",f"{filtered.total.sum():,.2f}")
            byday=filtered.groupby("record_date")["total"].sum().sort_index(); st.line_chart(byday)
            disp=filtered.copy(); disp["record_date"]=disp.record_date.dt.strftime("%Y-%m-%d"); disp=disp.rename(columns={"tag":"Номер","record_date":"Дата","morning":"Утро, л","evening":"Вечер, л","total":"Всего, л","notes":"Примечание"})
            st.dataframe(disp[["Номер","Дата","Утро, л","Вечер, л","Всего, л","Примечание"]],use_container_width=True,hide_index=True)
            st.download_button("Скачать выбранные записи молока (Excel)",excel_bytes({"Молоко":disp}),file_name="milk_records.xlsx",mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

elif page=="Аналитика":
    st.subheader("📈 Аналитика")
    if milk.empty: st.info("Добавьте записи молока, чтобы увидеть графики.")
    else:
        start=st.date_input("Начало периода",value=date.today()-timedelta(days=30),key="analytics_start"); end=st.date_input("Конец периода",value=date.today(),key="analytics_end"); chosen=st.selectbox("Животное",["Все"]+tags_list,key="analytics_tag")
        filtered=milk[(milk.record_date.dt.date>=start)&(milk.record_date.dt.date<=end)].copy()
        if chosen!="Все": filtered=filtered[filtered.tag.astype(str)==chosen]
        if filtered.empty: st.info("Нет данных за выбранный период.")
        else:
            total=float(filtered.total.sum()); days=filtered.record_date.nunique(); st.metric("Общий удой за период, л",f"{total:,.2f}"); st.metric("Среднее на запись, л",f"{filtered.total.mean():,.2f}")
            if chosen=="Все":
                daily=filtered.groupby("record_date")["total"].sum().sort_index(); st.markdown("#### Общий удой по дням"); st.line_chart(daily)
                percow=filtered.groupby("tag")["total"].sum().sort_values(ascending=False); st.markdown("#### Удой по животным"); st.bar_chart(percow)
            else:
                filtered=filtered.sort_values("record_date"); st.markdown("#### Динамика удоя выбранной коровы"); st.line_chart(filtered.set_index("record_date")["total"])
                st.markdown("#### Утро / вечер"); st.bar_chart(filtered.set_index("record_date")[["morning","evening"]])
            daily_rows=filtered.copy(); daily_rows["record_date"]=daily_rows["record_date"].dt.strftime("%Y-%m-%d")
            st.download_button("Скачать данные аналитики (Excel)",excel_bytes({"Молоко":daily_rows}),file_name="analytics_milk.xlsx",mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

elif page=="Импорт Excel":
    st.subheader("Импорт данных из Excel")
    st.write("Загрузите книгу Excel с листами животных, работ и молока. Можно также загрузить один CSV/Excel-лист с животными.")
    file=st.file_uploader("Выберите файл",type=["xlsx","xls","csv"])
    if file:
        try:
            is_csv=file.name.lower().endswith(".csv")
            if is_csv:
                sheets={"Данные":pd.read_csv(file,dtype=str,keep_default_na=False)}
            else:
                sheets=pd.read_excel(file,sheet_name=None,dtype=str).copy()
                sheets={k:v.fillna("") for k,v in sheets.items()}
            st.write("Листы в файле:",list(sheets.keys()))
            # Recognize the prepared multi-sheet workbook by common sheet names and header aliases.
            def find_col(df, aliases):
                norm={str(c).strip().lower():c for c in df.columns}
                for a in aliases:
                    if a.lower() in norm: return norm[a.lower()]
                return None
            animal_sheet=next((k for k in sheets if k.lower() in ["реестр_для_импорта","животные","animals","реестр"]),None)
            work_sheet=next((k for k in sheets if k.lower() in ["работы","журнал работ","works"]),None)
            milk_sheet=next((k for k in sheets if k.lower() in ["молоко","milk","milk_records"]),None)
            st.caption("Для подготовленного файла Якорь СК листы распознаются автоматически. Сводка и сотрудники пропускаются.")
            if st.button("Импортировать все распознанные листы",type="primary"):
                animal_added=work_added=milk_added=skipped=0
                errors=[]
                if animal_sheet:
                    df=sheets[animal_sheet]
                    tc=find_col(df,["Бирка","tag","номер животного","номер"])
                    if tc:
                        for _,r in df.iterrows():
                            tag=str(r.get(tc,"")).strip()
                            if not tag: skipped+=1; continue
                            val=lambda aliases: str(r.get(find_col(df,aliases),"")).strip() if find_col(df,aliases) else ""
                            try:
                                save_animal({"tag":tag,"owner_name":val(["Владелец/ответственный","Сотрудники","owner_name","владелец"]),"profession":val(["Профессия/роль","Профессии","profession"]),"breed":val(["Порода","breed"]),"sex":val(["Пол","sex"]),"birth_date":val(["Дата рождения","birth_date"]),"notes":val(["Примечания","Примечание","notes"])}); animal_added+=1
                            except Exception as e: skipped+=1; errors.append(f"Животное {tag}: {e}")
                    else: errors.append("На листе животных не найден столбец бирки.")
                if work_sheet:
                    df=sheets[work_sheet]
                    tc=find_col(df,["Бирка","tag","номер животного","номер"]); dc=find_col(df,["Дата","work_date"]); ty=find_col(df,["Вид работы","work_type"]); ec=find_col(df,["Сотрудник","Участники","employee"]); pc=find_col(df,["Должность","Профессии","profession"]); desc=find_col(df,["Описание","description"]); res=find_col(df,["Результат","result"])
                    if tc and dc and ty:
                        for _,r in df.iterrows():
                            tag=str(r.get(tc,"")).strip()
                            if not tag: skipped+=1; continue
                            try:
                                sb.table("works").insert({"tag":tag,"work_date":str(r.get(dc,"")),"work_type":str(r.get(ty,"")),"employee":str(r.get(ec,"")) if ec else "","profession":str(r.get(pc,"")) if pc else "","description":str(r.get(desc,"")) if desc else "","result":str(r.get(res,"")) if res else ""}).execute(); work_added+=1
                            except Exception as e: skipped+=1; errors.append(f"Работа по {tag}: {e}")
                    else: errors.append("На листе работ не найдены обязательные столбцы (бирка, дата, вид работы).")
                if milk_sheet:
                    df=sheets[milk_sheet]
                    tc=find_col(df,["Бирка","tag","номер животного","номер"]); dc=find_col(df,["Дата","record_date"]); mc=find_col(df,["Утро (л)","Утро","morning"]); ec=find_col(df,["Вечер (л)","Вечер","evening"]); nc=find_col(df,["Примечания","Примечание","notes"])
                    if tc and dc and mc and ec:
                        for _,r in df.iterrows():
                            tag=str(r.get(tc,"")).strip(); d=str(r.get(dc,"")).strip()
                            if not tag or not d: skipped+=1; continue
                            try:
                                save_milk(tag,d,float(str(r.get(mc,"0") or "0").replace(",",".")),float(str(r.get(ec,"0") or "0").replace(",",".")),str(r.get(nc,"")) if nc else ""); milk_added+=1
                            except Exception as e: skipped+=1; errors.append(f"Молоко {tag} {d}: {e}")
                    else: errors.append("На листе молока не найдены обязательные столбцы (бирка, дата, утро, вечер).")
                if not (animal_sheet or work_sheet or milk_sheet):
                    st.error("Не распознаны листы животных, работ или молока. Для одиночного листа используйте шаблон животных.")
                else:
                    st.success(f"Импорт завершён. Животных: {animal_added}; работ: {work_added}; записей молока: {milk_added}; пропущено/ошибок: {skipped}.")
                    if errors: st.warning("Некоторые строки не импортированы:"); st.write(errors[:20])
                    st.rerun()
            # retain a simple preview for files with recognized or unrecognized sheets
            for sheet_name,preview_df in sheets.items():
                st.markdown(f"**Предпросмотр: {sheet_name}**")
                st.dataframe(preview_df.head(5),use_container_width=True,hide_index=True)
        except Exception as e: st.error(f"Не удалось прочитать файл: {e}")

elif page=="Экспорт Excel":
    st.subheader("📤 Экспорт в Excel")
    st.write("Скачивайте реестр, журнал работ, молоко и сводный файл.")
    sheets={"Реестр":animals,"Работы":works}
    if not milk.empty:
        exportmilk=milk.copy(); exportmilk["record_date"]=exportmilk["record_date"].dt.strftime("%Y-%m-%d"); sheets["Молоко"]=exportmilk
    st.download_button("Скачать полный отчет Excel",excel_bytes(sheets),file_name="yakor_sk_report.xlsx",mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",type="primary")
    st.download_button("Скачать реестр животных",excel_bytes({"Реестр":animals}),file_name="animals.xlsx",mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    st.download_button("Скачать журнал работ",excel_bytes({"Работы":works}),file_name="works.xlsx",mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    if not milk.empty:
        exportmilk=milk.copy(); exportmilk["record_date"]=exportmilk["record_date"].dt.strftime("%Y-%m-%d")
        st.download_button("Скачать журнал молока",excel_bytes({"Молоко":exportmilk}),file_name="milk.xlsx",mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

st.sidebar.markdown("---"); st.sidebar.caption("Облачная версия · Якорь СК")
