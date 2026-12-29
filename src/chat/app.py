"""Okno czatu z asystentem AI do zwrotów i reklamacji, osadzane w sklepie (iframe).

Uruchomienie: uv run streamlit run src/chat/app.py

Interfejs oparty na https://github.com/streamlit/demo-ai-assistant
(Copyright 2025 Snowflake Inc., licencja Apache 2.0, kopia w LICENSE-APACHE obok).
Zmiany: usunięte podpowiedzi oraz połączenie ze Snowflake i modelem, teksty po polsku.

Model AI nie jest jeszcze podłączony: odpowiedzi daje `get_response`.
"""

from collections.abc import Iterator

import httpx
import streamlit as st

from chat import api_client as api

TITLE = "Asystent AI ds. zwrotów"
INTRO = "Opisz własnymi słowami, co chcesz zwrócić lub zareklamować i co się stało."
NOT_CONNECTED = (
    "Asystent AI nie jest jeszcze podłączony, więc nie potrafię ocenić tej sprawy. "
    "To na razie sam interfejs rozmowy."
)


def get_response(messages: list[dict], order: dict | None) -> Iterator[str]:
    """Miejsce na agenta: dostaje historię rozmowy i zamówienie, oddaje odpowiedź po kawałku."""
    yield NOT_CONNECTED


def find_order(order_id: str | None) -> dict | None:
    if not order_id:
        return None
    try:
        return next((o for o in api.get_orders() if o["id"] == order_id), None)
    except httpx.HTTPError:
        return None


def show_case_panel(order: dict | None) -> None:
    """Układ panelu sprawy. Pola są puste, dopóki nie ma asystenta."""
    with st.container(border=True):
        st.markdown("**Twoja sprawa**")
        columns = st.columns(3)
        columns[0].caption("Zamówienie")
        columns[0].write(f"{order['product']} ({order['id']})" if order else "—")
        columns[1].caption("Rodzaj sprawy")
        columns[1].write("—")
        columns[2].caption("Termin")
        columns[2].write("—")


def show_planned_sections() -> None:
    """Miejsca na wynik rozmowy: ocena, źródła, zdjęcia i zgłoszenie."""
    with st.expander("Co Ci przysługuje", icon=":material/fact_check:"):
        st.caption("Tu pojawi się ocena sprawy.")
    with st.expander("Podstawa prawna i źródła", icon=":material/menu_book:"):
        st.caption("Tu pojawią się przepisy i punkty regulaminu z datą.")
    with st.expander("Zdjęcia i załączniki", icon=":material/attach_file:"):
        st.caption("Tu będzie można dodać zdjęcie usterki lub dowód zakupu.")
    st.button("Utwórz zgłoszenie", type="primary", disabled=True)


def clear_conversation() -> None:
    st.session_state.messages = []


def show_feedback_controls(message_index: int) -> None:
    """Kontrolka „Jak mi poszło?” pod odpowiedzią asystenta."""
    st.write("")

    with st.popover("Jak mi poszło?"):
        with st.form(key=f"feedback-{message_index}", border=False):
            with st.container(gap=None):
                st.markdown(":small[Ocena]")
                st.feedback(options="stars", key=f"rating-{message_index}")

            st.text_area("Więcej informacji (opcjonalnie)", key=f"details-{message_index}")
            st.checkbox("Dołącz historię rozmowy", True, key=f"history-{message_index}")

            ""  # odstęp

            if st.form_submit_button("Wyślij opinię"):
                st.caption("Demo nie zapisuje opinii.")


@st.dialog("Zastrzeżenie prawne")
def show_disclaimer_dialog() -> None:
    st.caption(
        "Wersja demonstracyjna projektu studenckiego. Sklep i zamówienia są fikcyjne. "
        "Asystent nie udziela porad prawnych. Nie wpisuj prywatnych ani wrażliwych danych."
    )


def main() -> None:
    st.set_page_config(page_title=TITLE, page_icon="✨")
    messages = st.session_state.setdefault("messages", [])
    order = find_order(st.query_params.get("order"))

    st.html('<div style="font-size: 5rem; line-height: 1">❉</div>')

    title_row = st.container(horizontal=True, vertical_alignment="bottom")
    with title_row:
        st.title(TITLE, anchor=False, width="stretch")

    show_case_panel(order)

    first = st.chat_input("Dopytaj…" if messages else "Opisz, co się stało…", max_chars=1000)

    if not messages and not first:
        st.markdown(INTRO)
        show_planned_sections()
        st.button(
            "&nbsp;:small[:gray[:material/balance: Zastrzeżenie prawne]]",
            type="tertiary",
            on_click=show_disclaimer_dialog,
        )
        return

    with title_row:
        st.button("Restart", icon=":material/refresh:", on_click=clear_conversation)

    for index, message in enumerate(messages):
        with st.chat_message(message["role"]):
            if message["role"] == "assistant":
                st.container()  # jak w oryginale: zapobiega „duchom” wiadomości
                st.markdown(message["content"])
                show_feedback_controls(index)
            else:
                st.text(message["content"])

    if first:
        with st.chat_message("user"):
            st.text(first)
        messages.append({"role": "user", "content": first})
        with st.chat_message("assistant"):
            with st.spinner("Myślę…"):
                chunks = get_response(messages, order)
            response = st.write_stream(chunks)
            messages.append({"role": "assistant", "content": response})
            show_feedback_controls(len(messages) - 1)

    show_planned_sections()


main()
