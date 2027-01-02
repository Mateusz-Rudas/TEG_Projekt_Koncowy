# Decyzje projektowe

## 2026-12-01: zakres i stos

Status: przyjęte w sesji planowania; do potwierdzenia przez drugą osobę z zespołu.

### Zakres MVP

- Jeden fikcyjny sklep wyłącznie internetowy, tylko klienci prywatni (konsumenci).
- Rdzeń: wywiad i ustrukturyzowane fakty, mock zamówień (tool calling), terminy liczone w kodzie, odpowiedź z cytowaniem źródeł (RAG), weryfikacja ugruntowania, eskalacja do człowieka.
- Kolejność cięcia przy braku czasu: widok pracownika, potem generowanie gotowego zgłoszenia.
- Widok pracownika powstanie tylko, jeśli starczy czasu.
- Poza zakresem: realne integracje, płatności, logowanie, wysyłka maili, etykiety kurierskie, inne języki.

### Ścieżki klasyfikacji

1. Odstąpienie od umowy.
2. Niezgodność towaru z umową.
3. Dobrowolny zwrot według regulaminu sklepu.
4. Gwarancja producenta (tylko wyjaśnienie i odesłanie).
5. Brak podstaw.
6. Niejasne (dopytanie lub eskalacja).

Do weryfikacji przed budową korpusu (ISAP, UOKiK): dla konsumentów podstawą reklamacji towaru jest niezgodność towaru z umową, a nie rękojmia z Kodeksu cywilnego.

### Przepływ rozmowy

Fakty → zamówienie → terminy → klasyfikacja → źródła → odpowiedź → weryfikacja → zgłoszenie lub eskalacja.

Zmiana względem briefu: klasyfikacja następuje po pobraniu zamówienia i wyliczeniu terminów, bo od nich zależy.

### Stos

Python 3.12 z uv, FastAPI, Pydantic, LangChain, LangGraph, Chroma, React z Vite i TypeScript, modele OpenAI, Langfuse.

- Chroma zamiast FAISS: łatwiejsze przechowywanie metadanych potrzebnych do cytowań.
- React zamiast Streamlit: widget czatu na stronie sklepu. Ograniczenie: jedna strona, bez koszyka i logowania.

### Git

Operacje zmieniające repozytorium wykonują wyłącznie członkowie zespołu. Bez trailera `Co-Authored-By`.

### Agenci (2026-12-01)

Wariant docelowy: analizator, agent procedur i agent decyzyjny, z terminami w kodzie i osobną weryfikacją. Punktem odniesienia jest jeden agent; trzech zostaje, jeśli ewaluacja pokaże poprawę. Szczegóły w [architekturze](architektura.md).

## Otwarte

- Podział ról.
- Liczba godzin tygodniowo.
- Właściciel klucza OpenAI i limit kosztów.
- Mierzalne kryteria przejścia między etapami 1–4.

## 2026-12-26: czat w Streamlit

Status: przyjęte; zmienia decyzję „React zamiast Streamlit” z 2026-12-01 w części dotyczącej czatu.

- Powód: polecenie, żeby czat z agentem korzystał z frontendu w Streamlit.
- Strona sklepu zostaje w React, a czat to osobna aplikacja (`src/chat`) osadzona w ramce pod `/chat`.
- 2026-12-29: interfejs czatu wzięty z oficjalnego [streamlit/demo-ai-assistant](https://github.com/streamlit/demo-ai-assistant) (Apache 2.0, kopia licencji w `src/chat/LICENSE-APACHE`), bez części łączącej się ze Snowflake i modelem. Czat ma domyślny jasny motyw Streamlit, a sklep (`src/ui`, font Source Sans 3) jest dopasowany do niego, nie odwrotnie.
- Backend bez zmian; czat używa istniejących endpointów i tego samego sztywnego scenariusza co wcześniej.
- Ograniczenia: trzeci proces do uruchomienia; wdrożenie na Cloudflare nie obejmie czatu.

## 2026-12-29: czat bez przycisków wyboru

Status: przyjęte.

- Czat to swobodna rozmowa z asystentem AI do zwrotów; usunięte przyciski z zamówieniami i odpowiedziami.
- Na razie sam frontend do zaplanowania przestrzeni: panel „Twoja sprawa”, sekcje na ocenę, źródła i załączniki oraz wyłączony przycisk zgłoszenia.
- Skutek: z czatu nie da się ocenić sprawy ani utworzyć zgłoszenia, dopóki nie będzie agenta. `src/chat/scenario.py` zostaje w repo, ale czat go nie używa.

## 2026-12-15: zasady sklepu i zakres korpusu (dopisane 2027-01-02)

Status: przyjęte.

- Obsługujemy też firmy. Konsumenci i osoby fizyczne, dla których zakup nie ma charakteru zawodowego, mają prawa konsumenta; pozostałe firmy rękojmię, której nie ograniczamy.
- Dobrowolny zwrot do 30 dni przysługuje także firmom; wymaga oryginalnego opakowania.
- Słuchawki są zwrotne; sklep nie powołuje się na wyłączenie higieniczne.
- Za odesłanie płaci klient; sklep przy niezgodności z umową, błędnej wysyłce i uszkodzeniu w transporcie.
- Zachowanie asystenta: uszkodzeń z winy klienta nie rozstrzyga (przekazuje pracownikowi), sprawy powyżej 5000 zł trafiają do człowieka, po odmowie reklamacji w 2–3 zdaniach informuje o pozasądowym rozwiązywaniu sporów.
- Korpus to akty prawne i własna polityka sklepu; treści UOKiK nie kopiujemy.
- Do zrobienia w kodzie: ścieżka dla firm, próg 5000 zł, eskalacja uszkodzeń, święta w terminach.
