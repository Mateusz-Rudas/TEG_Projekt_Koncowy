# Źródła korpusu

Akty pobrano 2026-12-15 z API ELI Sejmu, a zmiany sprawdzono 2027-01-02. Korpus (`data/corpus/`) zawiera wybrane przepisy, porównane automatycznie z tekstem PDF. Przed prezentacją warto potwierdzić brzmienie w ISAP.

## Akty prawne (w korpusie)

| Akt | Wersja | Link | Artykuły i po co | Zmiany po tej wersji |
|---|---|---|---|---|
| Ustawa o prawach konsumenta | Dz.U. 2026 poz. 1244 | https://api.sejm.gov.pl/eli/acts/DU/2026/1244/text/O/D20261244.pdf | 7a (odpowiedź na reklamację), 7aa (działalność niezawodowa), 12 ust. 1 pkt 10 i 27–38 (odstąpienie), 43a–43g (niezgodność z umową) | Dz.U. 2026 poz. 1353, od 27.09.2027 |
| Kodeks cywilny | Dz.U. 2026 poz. 795 | https://api.sejm.gov.pl/eli/acts/DU/2026/795/text/O/D20260795.pdf | 22¹ (konsument), 111–118 (terminy), 556–568¹ (rękojmia dla firm), 577–581 (gwarancja) | Dz.U. 2026 poz. 507, od 1.11.2028 |
| Ustawa o pozasądowym rozwiązywaniu sporów konsumenckich | Dz.U. 2016 poz. 1823 | https://api.sejm.gov.pl/eli/acts/DU/2016/1823/text/O/D20161823.pdf | 31–32 (oświadczenie po reklamacji) | API nie wykazuje zmian; potwierdzić w ISAP |

Warunki użycia: akty prawne nie są przedmiotem prawa autorskiego (art. 4 pkt 1 ustawy o prawie autorskim i prawach pokrewnych).

## Materiały UOKiK (tylko linki, nie ma ich w korpusie)

Serwis ma stopkę „© UOKiK", a zasad wykorzystania treści nie znaleziono, więc ich nie kopiujemy.

- https://prawakonsumenta.uokik.gov.pl/prawo-odstapienia-od-umowy/
- https://prawakonsumenta.uokik.gov.pl/prawo-odstapienia-od-umowy/wylaczenia/
- https://prawakonsumenta.uokik.gov.pl/reklamacja/niezgodnosc/
- https://prawakonsumenta.uokik.gov.pl/zmiany-2023/

Data dostępu: 2026-12-15. Stanowisko w sprawie zwrotu słuchawek znamy tylko ze źródeł wtórnych (prasa, lipiec 2026).

## Polityka sklepu

`data/policy/`: regulamin, zasady zwrotów i FAQ. Dokumenty fikcyjne, napisane przez zespół.

## Otwarte

- Druga osoba powinna przejrzeć tę listę.
- Sprawdzić w `src/ai/rules.py`, czy cytowane artykuły odpowiadają wnioskom.
