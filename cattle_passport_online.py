import streamlit as st
import pandas as pd
from datetime import date
from supabase import create_client

st.set_page_config(page_title="Паспорт КРС | Якорь СК", page_icon="🐄", layout="wide")
st.markdown("""<style>
.block-container {padding-top:1.5rem; padding-bottom:2rem}
[data-testid="stMetric"] {background:linear-gradient(135deg,#e4f3e9,#ffffff);padding:16px;border-radius:14px;border:1px solid #b9d8c5}
[data-testid="stMetricValue"] {color:#14532d !important;font-weight:800 !important}
[data-testid="stMetricLabel"] {color:#1f2937 !important;font-weight:600 !important}
</style>""", unsafe_allow_html=True)

@st.cache_resource
def get_client():
    return create_client(st.secrets["supabase"]["url"], st.secrets["supabase"]["key"])

try:
    sb=get_client()
except Exception:
    st.error("Не настроено подключение к облачной базе. Администратор должен добавить параметры Supabase в Secrets.")
    st.stop()

def fetch(table):
    return sb.table(table).select("*").execute().data

def save_animal(data):
    sb.table("animals").upsert(data, on_conflict="tag").execute()

def save_work_for_tags(tags, payload):
    rows=[{"tag":tag, **payload} for tag in tags]
    sb.table("works").insert(rows).execute()

st.title("🐄 Паспорт КРС")
st.caption("Якорь СК · Общий облачный реестр животных и журнал работ")

try:
    animals=pd.DataFrame(fetch("animals"))
    works=pd.DataFrame(fetch("works"))
except Exception as e:
    st.error("Не удалось прочитать таблицы Supabase. Проверьте создание таблиц и настройки доступа.")
    st.stop()

if animals.empty:
    animals=pd.DataFrame(columns=["tag","owner_name","profession","breed","sex","birth_date","notes"])
if works.empty:
    works=pd.DataFrame(columns=["tag","work_date","work_type","employee","profession","description","result"])

m1,m2,m3,m4=st.columns(4)
m1.metric("Всего животных",len(animals))
m2.metric("Записей о работах",len(works))
m3.metric("Животных с историей",works.tag.nunique() if not works.empty else 0)
m4.metric("Работы за сегодня",int((works.work_date.astype(str)==str(date.today())).sum()) if not works.empty else 0)

page=st.sidebar.radio("Навигация",["Главная / Реестр","Паспорт животного","Добавить животное","Добавить работу","Импорт Excel"])

if page=="Главная / Реестр":
    st.subheader("Реестр животных")
    search=st.text_input("🔎 Поиск по номеру, сотрудникам, породе")
    view=animals.copy()
    if search and not view.empty:
        view=view[view.astype(str).apply(lambda col:col.str.contains(search,case=False,na=False)).any(axis=1)]
    if view.empty: st.info("Пока нет записей или по запросу ничего не найдено.")
    else:
        cols=[x for x in ["tag","owner_name","profession","breed","sex","birth_date","notes"] if x in view.columns]
        st.dataframe(view[cols].rename(columns={"tag":"Номер","owner_name":"Сотрудники","profession":"Профессии","breed":"Порода","sex":"Пол","birth_date":"Дата рождения","notes":"Примечание"}),use_container_width=True,hide_index=True)
    if not works.empty:
        st.subheader("Последние выполненные работы")
        recent=works.sort_values(["work_date"],ascending=False).head(10).rename(columns={"tag":"Номер животного","work_date":"Дата","work_type":"Вид работы","employee":"Участники","profession":"Профессии","description":"Описание","result":"Результат"})
        st.dataframe(recent,use_container_width=True,hide_index=True)

elif page=="Паспорт животного":
    st.subheader("Индивидуальный паспорт")
    if animals.empty: st.info("Сначала добавьте животных или загрузите Excel.")
    else:
        tags=animals.tag.astype(str).tolist()
        tag=st.selectbox("Выберите номер животного",tags)
        row=animals[animals.tag.astype(str)==tag].iloc[0]
        a,b=st.columns([1,2])
        with a:
            st.markdown("### 🐄"); st.markdown(f"## № {tag}"); st.caption("Цифровой паспорт животного")
        with b:
            st.markdown("#### Основные сведения")
            for k,v in {"Сотрудники":row.get("owner_name"),"Профессии":row.get("profession"),"Порода":row.get("breed"),"Пол":row.get("sex"),"Дата рождения":row.get("birth_date"),"Примечание":row.get("notes")}.items():
                st.write(f"**{k}:** {v if pd.notna(v) and str(v).strip() else '—'}")
        history=works[works.tag.astype(str)==tag] if not works.empty else pd.DataFrame()
        st.markdown("#### История выполненных работ")
        if history.empty: st.info("История пока пустая.")
        else:
            for _,w in history.sort_values("work_date",ascending=False).iterrows():
                with st.expander(f"{w.work_date} · {w.work_type} · {w.employee}"):
                    st.write("**Участники:**",w.get("employee") or "—")
                    st.write("**Профессии / роли:**",w.get("profession") or "—")
                    st.write("**Описание:**",w.get("description") or "—")
                    st.write("**Результат:**",w.get("result") or "—")

elif page=="Добавить животное":
    st.subheader("Создать паспорт")
    with st.form("animal_form"):
        tag=st.text_input("Номер животного / бирки *")
        owner=st.text_input("ФИО сотрудников (если несколько — перечислите через запятую)")
        profession=st.text_input("Профессии сотрудников")
        breed=st.text_input("Порода"); sex=st.selectbox("Пол",["","Самка","Самец"])
        birth=st.date_input("Дата рождения",value=None); notes=st.text_area("Примечание")
        submit=st.form_submit_button("Создать паспорт")
    if submit:
        if not tag.strip(): st.error("Укажите идентификационный номер животного.")
        else:
            try:
                save_animal({"tag":tag.strip(),"owner_name":owner,"profession":profession,"breed":breed,"sex":sex,"birth_date":str(birth) if birth else "","notes":notes})
                st.success(f"Паспорт животного №{tag} сохранён!")
                st.rerun()
            except Exception as e: st.error(f"Не удалось сохранить: {e}")

elif page=="Добавить работу":
    st.subheader("Добавить выполненную работу")
    st.caption("Одна запись может быть добавлена сразу в паспорта нескольких животных.")
    with st.form("work_form"):
        tags=st.multiselect("Выберите одно или несколько животных *",animals.tag.astype(str).tolist() if not animals.empty else [])
        work_date=st.date_input("Дата выполнения",value=date.today())
        work_type=st.selectbox("Тип работы",["Ветеринарный осмотр","Вакцинация","Лечение","Обработка","Кормление / уход","Перемещение","Другое"])
        employee=st.text_area("ФИО участвовавших сотрудников *",placeholder="ФИО через запятую или с новой строки")
        profession=st.text_area("Профессии / роли участников",placeholder="Ветеринар, зоотехник, помощник")
        description=st.text_area("Что было выполнено? *"); result=st.text_area("Результат / комментарий")
        submit=st.form_submit_button("Сохранить для выбранных животных")
    if submit:
        if not tags or not employee.strip() or not description.strip(): st.error("Выберите животных и заполните участников и описание.")
        else:
            try:
                save_work_for_tags(tags,{"work_date":str(work_date),"work_type":work_type,"employee":employee.strip(),"profession":profession.strip(),"description":description.strip(),"result":result.strip()})
                st.success(f"Запись добавлена в паспорта {len(tags)} животных.")
                st.rerun()
            except Exception as e: st.error(f"Не удалось сохранить: {e}")

elif page=="Импорт Excel":
    st.subheader("Импорт данных из Excel")
    st.write("Загрузите .xlsx, .xls или .csv. Система предложит сопоставить столбцы.")
    file=st.file_uploader("Выберите файл",type=["xlsx","xls","csv"])
    if file:
        try:
            df=pd.read_csv(file,dtype=str,keep_default_na=False) if file.name.lower().endswith(".csv") else pd.read_excel(file,dtype=str).fillna("")
            st.write("Предварительный просмотр:",df.head(10))
            cols=["—"]+list(df.columns)
            tag_col=st.selectbox("Столбец с номером животного *",cols)
            owner_col=st.selectbox("Столбец ФИО сотрудников",cols); prof_col=st.selectbox("Столбец профессий",cols)
            breed_col=st.selectbox("Столбец породы",cols); sex_col=st.selectbox("Столбец пола",cols)
            birth_col=st.selectbox("Столбец даты рождения",cols); notes_col=st.selectbox("Столбец примечания",cols)
            if st.button("Импортировать данные",type="primary"):
                if tag_col=="—": st.error("Выберите столбец с номером животного.")
                else:
                    added=skipped=0
                    for _,r in df.iterrows():
                        tag=str(r[tag_col]).strip()
                        if not tag: skipped+=1; continue
                        def val(col): return "" if col=="—" else str(r[col]).strip()
                        try:
                            save_animal({"tag":tag,"owner_name":val(owner_col),"profession":val(prof_col),"breed":val(breed_col),"sex":val(sex_col),"birth_date":val(birth_col),"notes":val(notes_col)})
                            added+=1
                        except Exception: skipped+=1
                    st.success(f"Импорт завершён! Сохранено/обновлено: {added}. Пропущено: {skipped}.")
        except Exception as e: st.error(f"Не удалось прочитать файл: {e}")

st.sidebar.markdown("---")
st.sidebar.caption("Облачная версия · Якорь СК")
