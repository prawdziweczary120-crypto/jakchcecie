import streamlit as st
from magazyn import generuj_towary, przyjecie, wydanie, inwentaryzacja

st.set_page_config(page_title="Magazyn części samochodowych", layout="centered")
st.title("Magazyn części samochodowych")

# Generowanie danych tylko raz na sesję użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

# Podział interfejsu na dwie zakładki
zakladka_magazyn, zakladka_inwentaryzacja = st.tabs(
    ["Operacje i stan", "Inwentaryzacja"]
)

with zakladka_magazyn:
    with st.form("formularz_operacji"):
        nazwa_towaru = st.text_input("Towar", placeholder="np. Filtr oleju")
        ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
        operacja = st.radio("Operacja", ["Przyjęcie", "Wydanie"], horizontal=True)
        zatwierdz = st.form_submit_button("Wykonaj operację")

    if zatwierdz:
        try:
            if operacja == "Przyjęcie":
                st.session_state["towary"] = przyjecie(
                    st.session_state["towary"], nazwa_towaru, int(ilosc)
                )
                st.success(f"Przyjęto {int(ilosc)} szt. towaru: {nazwa_towaru.strip()}.")
            else:
                st.session_state["towary"] = wydanie(
                    st.session_state["towary"], nazwa_towaru, int(ilosc)
                )
                st.success(f"Wydano {int(ilosc)} szt. towaru: {nazwa_towaru.strip()}.")
        except ValueError as blad:
            st.error(str(blad))

    st.subheader("Stan magazynu")
    szukaj = st.text_input(
        "Wyszukaj towar", placeholder="Wpisz fragment nazwy, np. filtr..."
    )
    tylko_braki = st.checkbox("Pokaż tylko niski stan (mniej niż 5 szt.)")

    df_widok = st.session_state["towary"]

    if szukaj.strip():
        df_widok = df_widok[
            df_widok["nazwa"].str.contains(
                szukaj.strip(), case=False, na=False, regex=False
            )
        ]

    if tylko_braki:
        df_widok = df_widok[df_widok["liczba"] < 5]

    st.dataframe(df_widok, use_container_width=True, hide_index=True)

with zakladka_inwentaryzacja:
    st.subheader("Spis z natury")
    lista_towarow = st.session_state["towary"]["nazwa"].tolist()

    with st.form("formularz_inwentaryzacji"):
        wybrany_towar = st.selectbox("Wybierz towar z magazynu", lista_towarow)
        stan_rzeczywisty = st.number_input(
            "Stan rzeczywisty (policzony na półce)", min_value=0, step=1, value=0
        )
        zatwierdz_inw = st.form_submit_button("Zatwierdź stan")

    if zatwierdz_inw:
        try:
            nowy_df, roznica = inwentaryzacja(
                st.session_state["towary"], wybrany_towar, int(stan_rzeczywisty)
            )
            st.session_state["towary"] = nowy_df

            if roznica == 0:
                st.info(f"Towar '{wybrany_towar}': stan zgodny z ewidencją (różnica: 0).")
            elif roznica > 0:
                st.success(
                    f"Zaktualizowano '{wybrany_towar}'. Wykryto nadwyżkę: +{roznica} szt."
                )
            else:
                st.warning(
                    f"Zaktualizowano '{wybrany_towar}'. Wykryto niedobór: {roznica} szt."
                )
        except ValueError as blad:
            st.error(str(blad))

    st.dataframe(st.session_state["towary"], use_container_width=True, hide_index=True)
