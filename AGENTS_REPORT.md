# Raport z użycia agentów AI

## Zasady

- Za kod odpowiadamy my. Claude pomaga nam go pisać, ale to my decydujemy, co trafia do projektu, i sami robimy commity oraz pull requesty. Zablokowaliśmy mu operacje na gicie, żeby nic nie wrzucił bez naszej wiedzy.
- Klucze API trzymamy tylko w `.env`, którego agent nie czyta.
- Kod agenta sprawdzają testy, ruff i CI, a pull request przegląda druga osoba.

## 2026-12-01: planowanie i pierwsze demo

- **Wykonał:** Karol i Mateusz
- **Narzędzie:** Claude Code, model Claude Sonnet 5.5
- **Do czego:** analiza pomysłu, wybór zakresu i technologii, opis architektury oraz lokalne demo sklepu z zamówieniami, regułami oceny spraw i czatem na przyciskach. Agent przygotował też szkielet projektu i konfigurację, które trafiły do repo później.
- **Co zadziałało:** demo działało lokalnie. Agent zauważył, że reklamacje konsumenta lepiej oprzeć na niezgodności towaru z umową niż na rękojmi (do potwierdzenia w źródłach).
- **Co nie zadziałało:** przepisy w demie pochodzą z wiedzy modelu i nie są zweryfikowane. Agent nie miał narzędzia do zdjęć produktów, więc narysował ilustracje. Pytania w czacie pokazywały się w złym miejscu, co wyszło dopiero przy klikaniu.

## 2026-12-01 do 2026-12-20: szkielet repozytorium (P0)

- **Wykonał:** Mateusz
- **Kiedy:** projekt Python i pre-commit powstały 1 grudnia, CI później. W repo od 20 grudnia.
- **Narzędzie:** Claude Code, model Claude Sonnet 5.5
- **Do czego:** projekt Python z listą bibliotek, endpoint `/health` z testem, `.env.example`, pre-commit, CI w GitHub Actions, szablon pull requesta i CODEOWNERS (PR 1, 3 i 4).
- **Co zadziałało:** CI samo uruchamia ruff i testy przy każdym pull requeście.
- **Co nie zadziałało:** agent zaproponował instalację `uv` przez Homebrew, którego na komputerze nie było.

## 2026-12-01 do 2026-12-20: reguły oceny sprawy i terminy

- **Wykonał:** Karol
- **Kiedy:** kod powstał 1 grudnia razem z demo, w repo od 20 grudnia.
- **Narzędzie:** Claude Code, model Claude Sonnet 5.5
- **Do czego:** `src/ai/rules.py` i `src/ai/terms.py` z testami (PR 2). Terminy liczy kod, a nie model.
- **Ograniczenia:** terminy nie uwzględniają świąt, a podstawy prawne trzeba jeszcze sprawdzić.

## 2026-12-20 do 2026-12-26: ustawienia agentów (P1)

- **Wykonali:** Karol (`CLAUDE.md`, testy hooka, PR 5) i Mateusz (`.claude`, `.agents`, `.codex`, PR 6)
- **Kiedy:** podstawa powstała 1 grudnia, w repo od 26 grudnia.
- **Narzędzie:** Claude Code, model Claude Sonnet 5.6
- **Do czego:** instrukcja projektu dla agenta, blokada operacji git, zakaz czytania `.env` i skill `commit-prep`, który przygotowuje komendy i opis pull requesta.
- **Co zadziałało:** testy hooka przechodzą.
- **Co nie zadziałało:** hook nie wykryje komend ukrytych w skryptach lub zmiennych. W `.codex/hooks.json` jest ścieżka z komputera Karola, więc u Mateusza ten hook nie zadziała i trzeba to poprawić.

## 2026-12-26 do 2026-12-29: mock sklepu, strona i czat (P3)

- **Wykonał:** Karol
- **Kiedy:** mock i pierwsza wersja strony powstały 1 grudnia w demo, czat w Streamlit między 26 a 29 grudnia. W repo od 29 grudnia.
- **Narzędzie:** Claude Code, a zdjęcia produktów wygenerowane w ElevenLabs (model gpt-image-2.5-sunburst)
- **Do czego:** sześć przykładowych zamówień z różnymi datami, zgłoszenia, strona sklepu w React ze zdjęciami produktów i nowy czat w Streamlit (PR 7).
- **Co się zmieniło:** czat przeszedł z React na Streamlit, a przyciski wyboru zastąpiła zwykła rozmowa. Powody są w `docs/decisions.md`.
- **Ograniczenia:** czat to na razie sam interfejs, asystent nie jest podłączony. Zgłoszenia znikają po restarcie.

## Grudzień 2026: kontrakt między agentem a aplikacją (P2)

- **Wykonał:** Mateusz
- **Kiedy:** w repo od 29 grudnia.
- **Narzędzie:** Claude Code, model Claude Opus 5.6
- **Do czego:** format wiadomości i odpowiedzi w `src/ai/schemas.py`, opis w `docs/kontrakt.md` (PR 8).
- **Co zadziałało:** testy sprawdzają przykłady z dokumentacji, więc opis i kod nie mogą się rozjechać.

## 2026-12-31 do 2027-01-02: API z atrapą agenta (P5)

- **Wykonał:** Mateusz
- **Narzędzie:** Claude (aplikacja), model Claude Opus 5.6
- **Do czego:** endpoint `POST /chat`, atrapa agenta z gotowymi odpowiedziami, testy, komendy git i opis pull requesta.
- **Co zadziałało:** przeszło 80 testów. Mateusz uruchomił aplikację u siebie i sprawdził w `/docs` odpowiedź atrapy oraz błąd 404.
- **Co nie zadziałało:** stare lokalne pliki demo kolidowały z `main` i trzeba było odłożyć je przez `git stash`.
- **Ograniczenia:** odpowiedzi są wymyślone, a okno czatu nie korzysta jeszcze z `/chat`.

## 2026-12-15 do 2027-01-02: korpus prawny i zasady sklepu (P4)

- **Wykonał:** Karol
- **Kiedy:** akty pobrane 15 grudnia, zmiany w przepisach sprawdzone 2 stycznia. W repo od 2 stycznia.
- **Narzędzie:** Claude Code, model Claude Sonnet 5.6
- **Do czego:** wybrane przepisy z trzech ustaw, regulamin fikcyjnego sklepu, zasady zwrotów, FAQ i lista źródeł (PR 10).
- **Co zadziałało:** każdy akt ma link i datę pobrania, a test pilnuje formatu plików.
- **Ograniczenia:** trzeba jeszcze sprawdzić, czy artykuły podane w `src/ai/rules.py` pasują do wniosków. Nowych zasad, np. dla firm i spraw powyżej 5000 zł, nie ma jeszcze w kodzie.

## Co zrobił zespół, a nie agent

- Wybraliśmy temat, zakres i technologie. Agent zadawał pytania i proponował, a decyzje podejmowaliśmy my.
- Ustaliliśmy, że najpierw powstanie wariant z jednym agentem, a trzech zostanie tylko wtedy, gdy ewaluacja pokaże poprawę.
- Wymyśliliśmy układ konta klienta: jedno wejście do konta i osobną sekcję zgłoszeń.
- Zdecydowaliśmy o przejściu czatu na Streamlit i o rezygnacji z przycisków na rzecz zwykłej rozmowy.
- Wszystkie commity, branche i pull requesty wykonaliśmy sami.
- Urochomiliśmy całą aplikację u siebie i ręcznie sprawdziliśmy endpoint `/chat`.

## Co poprawiliśmy

- Czat w React zamieniliśmy na Streamlit.
- Zrezygnowaliśmy z przycisków w czacie, bo klient ma pisać własnymi słowami.
- Rysunki produktów zastąpiliśmy zdjęciami wygenerowanymi w ElevenLabs.
- Zmieniliśmy kolory i czcionkę sklepu, żeby pasowały do czatu.
