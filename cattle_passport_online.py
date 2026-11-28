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
        selected=st.multiselect("Выберите одно или несколько животных *",tags_list); work_date=st.date_input("Дата выполнения",value=date.today()); work_type=st.selectbox("Тип работы",["Ветеринарный осмотр","Вакцинация","Лечение","Обработка","Кормление / уход","Перемещение","Другое"])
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
    st.write("Загрузите .xlsx, .xls или .csv. Система предложит сопоставить столбцы.")
    file=st.file_uploader("Выберите файл",type=["xlsx","xls","csv"])
    if file:
        try:
            df=pd.read_csv(file,dtype=str,keep_default_na=False) if file.name.lower().endswith(".csv") else pd.read_excel(file,dtype=str).fillna("")
            st.write("Предварительный просмотр:",df.head(10)); cols=["—"]+list(df.columns)
            tag_col=st.selectbox("Столбец с номером животного *",cols); owner_col=st.selectbox("Столбец ФИО сотрудников",cols); prof_col=st.selectbox("Столбец профессий",cols); breed_col=st.selectbox("Столбец породы",cols); sex_col=st.selectbox("Столбец пола",cols); birth_col=st.selectbox("Столбец даты рождения",cols); notes_col=st.selectbox("Столбец примечания",cols)
            if st.button("Импортировать данные",type="primary"):
                if tag_col=="—": st.error("Выберите столбец с номером животного.")
                else:
                    added=skipped=0
                    for _,r in df.iterrows():
                        tag=str(r[tag_col]).strip()
                        if not tag: skipped+=1; continue
                        val=lambda col: "" if col=="—" else str(r[col]).strip()
                        try: save_animal({"tag":tag,"owner_name":val(owner_col),"profession":val(prof_col),"breed":val(breed_col),"sex":val(sex_col),"birth_date":val(birth_col),"notes":val(notes_col)}); added+=1
                        except Exception: skipped+=1
                    st.success(f"Импорт завершён! Сохранено/обновлено: {added}. Пропущено: {skipped}.")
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
