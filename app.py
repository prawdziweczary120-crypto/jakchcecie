import streamlit as st
from magazyn import generuj_towary, przyjecie, wydanie

st.set_page_config(page_title="Magazyn części samochodowych", layout="centered")
st.title("Magazyn części samochodowych")

# Generowanie danych tylko raz na sesję użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

# Formularz operacji magazynowych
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

# Sekcja widoku magazynu z wyszukiwarką i filtrem braków
st.subheader("Stan magazynu")
szukaj = st.text_input("Wyszukaj towar", placeholder="Wpisz fragment nazwy, np. filtr...")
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
