# AX50: kontrola przed pushem i przyczyny failed 1990db0

Przed pushem zmian w profilach, podpisywaniu, pobieraniu i workflow:

```sh
ACTIONLINT=/sciezka/do/actionlint scripts/ci-pre-push.sh
```

Preflight sprawdza realne zachowanie make dla produkcyjnych profili AX50
oraz x86/Malta, brak zależności ogólnych kompilacji od prywatnych kluczy AX50,
odrzucanie niepodpisanego wyjścia AX50, odrzucanie złej sumy pobrania,
ponawianie częściowego transferu i pełne pobranie manifestu przez TLS.
Actionlint sprawdza składnię i wyrażenia workflow. Tanie testy są też
wymaganym etapem przed kosztowną macierzą pakietów GitHub Actions.

## Dowody

- Run 52945184176, commit 1990db0, x86: `package/base-files/compile.txt`
  zawierał `Unsupported package in AX50 profile`. Warunek był globalny.
- Ten sam run, Malta: Cypress i Murata nie zgadzały się z MIRROR_HASH
  po odtworzeniu archiwów z git. Oryginalne archiwa z serwera OpenWrt
  pobrano i sprawdzono bez zmiany obu oczekiwanych SHA.
- Cypress: rozpakowane strumienie tar oryginału i ponownie spakowanego pliku
  są identyczne bajt w bajt. Lokalny zstd 1.5.7 odtwarza dokładnie sumę
  `ea834f9d...` z logu CI, zamiast mirror `cbdd862f...`. To różnica
  skompresowanej reprezentacji; nie zaakceptowano przez to innego MIRROR_HASH.
- Nowszy run 52949771600, x86: `Parse toolchain file`, curl 18 — przerwany
  transfer manifestu przed jakąkolwiek kompilacją. Naprawiono tę ścieżkę:
  jedno pobranie do pliku, ograniczone ponawianie i parsowanie po zakończeniu.
- Downloader źródeł ponawia pełny transfer na każdym mirrorze, odrzucając
  częściowe dane i błędne SHA. Nie łączy stdout kolejnych prób w jeden plik.

## Utrzymanie workflow

`ci-build.yml` i `ci-packages.yml` pochodzą z
`openwrt/actions-shared-workflows` commit
`1c2c7d94c22f74368d678f72696a4d6491cf00c8`.
Lokalne zmiany: obsługa manifestu/powtórzeń i usunięcie nieistniejącego
`matrix.testing` z definicji, która ma wyłącznie target/subtarget.
Pozostałe wspólne workflow są przypięte do tej rewizji. Zachowano budowę
pełnej macierzy x86/Malta, sprawdzanie pakietów, podpisy GPG i SHA toolchainu.
Nie wyłączono wadliwych jobów ani kontroli integralności.

Pełna kompilacja nadal wymaga zakończenia GitHub Actions. Lokalne testy
nie gwarantują dostępności zewnętrznych usług ani wykrycia każdej regresji.

## Dalsze awarie transportu i wznowienie

Run 52969967012 przeszedł preflight i konfigurację, lecz x86 zatrzymał się na
wielokrotnie przerywanym pobieraniu 10 MB manifestu, a Malta otrzymała HTTP 500
podczas pobierania SDK. Te próby nie doszły do kompilacji.

`ci-fetch.sh` wznawia transfer tylko z walidatorem ETag/Last-Modified oraz
If-Range, restartuje po zmianie zasobu i po błędzie zakresu, a po dwóch
próbach dopuszcza drugi oficjalny adres OpenWrt. Po ośmiu próbach kończy
się błędem. HTTPS i kontrole podpisów GPG/SHA-256 pozostają wymagane.
Downloader źródeł używa tej ścieżki dla oficjalnych serwerów źródeł OpenWrt;
pozostałe protokoły i niestandardowe opcje zachowują poprzednią obsługę.

Testy rzeczywistego kroku CI przez lokalny HTTPS obejmują przerwany transfer,
HTTP 500, zmianę ETag i odrzucenie mieszania odpowiedzi. Osobny test potwierdza,
że do potoku sprawdzającego SHA trafia tylko kompletna odpowiedź, jeden raz.
Nowy push zastępuje nieaktualny run tej samej gałęzi, zamiast blokować kolejkę
na starym kodzie. Wynik pełnej kompilacji nadal wymaga zakończenia nowego CI.

Aktualizacja budżetu transportu: pobieranie toolchainu Malta 57 MB po ośmiu
próbach nadal robiło postęp, lecz wyczerpało dawny limit. Helper ma teraz
łączny budżet 45 minut, do 32 prób i do 300 s na transfer. Brak postępu
przez 60 s poniżej 1 KiB/s powoduje ponowienie; postęp jest zachowywany
wyłącznie z walidatorem serwera. Test 10 kolejnych zerwań, następnie pełna
odpowiedź: identyczne bajty, prawidłowe kolejne Range, bez osłabienia TLS/SHA.
Zmiany helperów i lokalnych workflow także wyzwalają macierz CI.
