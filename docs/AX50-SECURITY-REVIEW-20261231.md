# Przegląd Daybreak przed kolejnym RTM — 2026-12-31

## Aktualny status dystrybucji

Opis zmian instalatora poniżej dotyczy **roboczego kandydata 0.3.1**,
który nie zastępuje udostępnionego instalatora 0.2.1. Użytkownik zachował
wymaganie pierwszej instalacji z fabrycznego firmware i nie zaakceptował
zastąpienia jej ścieżką wymagającą gotowego SSH. Publiczne DEB/EXE 0.2.1
pozostają niezmienione; launcher Linux2 zachowuje jego oryginalne źródła.
Nie należy przedstawiać zgłoszeń dotyczących instalatora stock jako
naprawionych w publicznym 0.2.1 na podstawie testów kandydata 0.3.1.

RTM.09 Intel-MIPS przeszedł fizyczną aktualizację opisaną w raporcie
`release/ax50-7311/PHYSICAL-RTM09-20261231.md`. Cztery nowe obrazy
RTM.10/OWC.06 nadal są prywatnymi kandydatami. Testy źródeł i QEMU nie
zastępują ich rozruchu na sprzęcie ani migracji działającej integracji HA.

Zakres: 18 zgłoszeń z NexeliaWRT, fork OpenWrt i historycznego laboratorium.
Kontrola czterech rzeczywistych rootfs RTM.09/OWC.05: NexeliaWRT/OWC ×
Intel-MIPS/Lantiq 7.3.11. Liczba zgłoszeń dashboardu obejmuje różne repozytoria.
Nie zamknięto zgłoszeń w Daybreak. Poniżej rozróżniono poprawkę źródeł,
wykluczenie składnika i test gotowego obrazu.

| Zgłoszenie | Poziom | Zakres | Wynik / dalsza bramka |
|---|---|---|---|
| [Mutable cache race can replace verified firmware before the installer flashes it](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_679310548b70506d87ff93154e18e35b) | high | Instalator obu systemów | Poprawiono: niezmienna kopia SHA → zapis; test podmiany pliku. |
| [Unauthenticated HTTP key exchange exposes the router administrator password to a LAN MITM](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_99b840cf110811f7b7415f978a1a95b0) | high | Instalator stock | Usunięto klienta stock HTTP i logowanie tym kanałem. Wymagane istniejące uwierzytelnione SSH. |
| [First-install workflow opens an unauthenticated root shell to LAN peers](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_fa36a73716d03d6409430c6133c16d8c) | high | Instalator stock | Usunięto config restore/Telnet i usuwanie hasła root. Test odmowy bez SSH, bez zapisów. |
| [Tampering with Lantiq AES-GCM ESP traffic reports authentication failure as success](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_49f2b8ef423dc4922d130230ab6759d1) | high | Poza czterema obrazami | Brak modułów DEU w pakietach i rootfs; produkcyjna blokada składu. |
| [Sending ESP traffic to Lantiq AES-GCM corrupts kernel memory](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_083ef7e294d71ce39dcc8c3d83dff0f5) | high | Poza czterema obrazami | Brak modułów DEU; nie oznacza naprawienia opcjonalnego sterownika w całym upstream. |
| [Pre-creating sysupgrade temp files replaces validated firmware or restored configuration](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_09a14772d7d024e7ff84cbc27c3d4498) | high | Aktualizacja obrazów | Normalne OTA używa prywatnego katalogu już w RTM.09. Dodatkowo zabezpieczono wyłączne tworzenie failsafe handoff; CONFFILES w stage2 nie ma odbiorcy w ścieżce AX50; restore w preinit zachodzi przed startem usług w nowym tmpfs. Nie deklarujemy testu sprzętowego failsafe. |
| [Supplying unsigned firmware installs persistent attacker-controlled OpenWrt images](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_e786809f9f57a4cc40854a4ffe38c900) | high | Cztery obrazy | Polityka obowiązkowych podpisów obecna. Dla każdego obrazu: poprawny przyjęty, bez podpisu i zmieniony odrzucony. |
| [A crafted RAM image passes offline validation and gains AX50 kernel control](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_28c156e049393e3dfb6ee6c8015f1a01) | high | Prywatne narzędzia RAM | Już poprawione w b364d04: SHA z niezależnego rekordu przed parsowaniem tych samych bajtów. Test brak/poprawny/błędny SHA. |
| [Home Assistant telemetry trusts only a spoofable LAN source address](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_2c7e2076eeabadf0c25db6055f15f549) | medium | HA we wszystkich czterech | Poprawiono źródła: TLS i token, test CGI na 4 rootfs. Prawdziwa migracja HA/TLS pozostaje bramką publikacji. |
| [Verifying an artifact without a pinned key accepts attacker-controlled firmware](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_34fd017936750646744ec3c8e648589d) | medium | Narzędzie pobierania | Obecne źródło wymaga HTTPS i niezależnej sumy SHA; prywatny workspace i brak nadpisania. |
| [Building default APK images silently produces unsigned firmware](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_88dbb949f7512a574c907a11ceccfd15) | medium | Budowanie czterech obrazów | Normalne append-metadata i composer wymagają podpisu, wszystkie 4 obrazy sprawdzone. Opcjonalne append-gl-metadata nie jest ścieżką AX50. |
| [Enabling shipped RADIUS defaults trusts any IPv4 client](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_d4c309d9ff20a07603938636fe4ffca6) | medium | Poza czterema obrazami | Brak serwera RADIUS i plików konfiguracji; kontrola składu. |
| [Restricted unetmsg peers access unauthorized topics](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_7f2e0622b2f913f9088cd1815c24d0f2) | medium | Poza czterema obrazami | Brak unetmsg; kontrola składu. |
| [Sending a truncated jumbo EAD frame corrupts root-daemon heap memory](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_f44f50138cfe77c73075786840ef511a) | medium | Poza czterema obrazami | Brak EAD; kontrola składu. |
| [Unbounded stock backup parsing lets a hostile endpoint exhaust installer resources](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_89456326964ee1b9b3d5cda949421ef2) | low | Instalator stock | Usunięto cały nieograniczony parser kopii stock wraz z niebezpieczną ścieżką bootstrap. |
| [Naming a valid EAD account crashes the daemon through a read-only storage write](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_f99a3279fd379bbe0bb088a705396679) | low | Poza czterema obrazami | Brak EAD; kontrola składu. |
| [Sending EAD username frames terminates active management sessions](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_a860268db950f5bf7bbf004dc103da8d) | low | Poza czterema obrazami | Brak EAD; kontrola składu. |
| [An unprivileged router process can read private Wave600 calibration bytes](https://chatgpt.com/mcp-app/connector_openai_defense_factory/open_defense_factory#/findings/acf_620c5a39291e1c3d2ab095fcb8010901) | low | Oba Lantiq; Intel bez interfejsu | Potwierdzono 0444. Źródło ograniczono do 0400 + CAP_SYS_RAWIO. Przebudowano jądro i APK; test ELF potwierdza 0400 i capable, porównanie kodu/danych potwierdza nowy pakiet w obu kandydatach Lantiq. |

## Wyniki i ograniczenia

- Instalator: test GUI czterech wariantów, 20 scenariuszy A/B i odmów,
  podmiana ścieżki po sprawdzeniu oraz odmowa złego SHA; test portable SSH.
  Symulacje nie stanowią testu fizycznej pierwszej instalacji. Czysty stock
  jest teraz jawnie nieobsługiwany bez bezpiecznego uwierzytelnionego SSH.
- Podpisy: skrypt `ax50-signature-security.py` używa polityki z każdego
  gotowego rootfs i natywnych odpowiedników fwtool/ucert. Nie wykonuje flashowania.
- HA: izolowane wykonanie nowego CGI w MIPS/QEMU na wszystkich 4 userspace;
  16 metryk i opt-in klientów oraz odmowy token/TLS/IP/proxy/metoda/query.
  Nie zmieniono działającego HA. Migracja opisana w AX50-HA-AUTH-MIGRATION.md.
- Kontrola składu włączona do composera. CI może budować opcjonalny pakiet
  bez instalowania go w obrazie; produkcyjny profil zabrania jego instalacji.
- Wariant Lantiq wymaga nowego sterownika. Nie używać poprzednich APK z cal_dump 0444.
- CI: naprawiono zbyt szeroki guard base-files i dodano wyłączenie nowej
  opcji NXPWIFI_SDIO. Pełne CI nadal wymaga sprawdzenia; problemy pobierania
  toolchain/firmware nie są rozwiązane przez zmianę zaufanych hashy.
- Zbudowano i podpisano czterech kandydatów RTM.10/OWC.06. Kontrole struktury, składu, podpisów i userspace/QEMU przeszły. Stable nie zmieniono.
  Publikacja wymaga zamknięcia powyższych bramek i testów nowych artefaktów.

## Dodatkowe ustalenie przeglądu SSH

Oba transporty instalatora wymagały uzupełnienia weryfikacji hosta. Zmieniono
natywny SSH na StrictHostKeyChecking=yes z prywatnym katalogiem control socket;
Paramiko na RejectPolicy i wcześniej znane klucze. Nieznany klucz nie jest
samoczynnie dodawany. Test transportu potwierdza tę politykę. Nie rozszerzono
pierwszej instalacji z czystego stock o nowy mechanizm uzyskiwania dostępu.

## Kandydaci po poprawkach

Prywatne katalogi `kernel-7311/next-*-01` zawierają cztery nowe podpisane
sysupgrade i kontenery first-install. Test `test-image-userspace.py` przeszedł
4/4: rzeczywisty nowy CGI w QEMU/MIPS, 16 metryk, opt-in stacji, odmowy
TLS/token, UI aktualizatora, profile, kanały, klucze i czyste ustawienia.
Backend aktualizatora: 10 testów przeszło. Dotychczasowy fizyczny RTM.09
nie został zmieniony. Instalator 0.3.1 jest kandydatem z katalogiem obrazów
poprzednich kandydatów; finalny katalog i migracja HA wymagają przygotowania
przed publikacją. Windows jest weryfikowany osobnym natywnym workflow.

Instalator 0.3.1: Debian zbudowany i przetestowany jako gotowy program; natywny
Windows [workflow 52950889306](https://github.com/nexelia/NexeliaWRT/actions/runs/52950889306)
zakończył testy źródeł i gotowego EXE wynikiem success. Artefakt jest kandydatem
Actions, bez publicznego wydania. Cache migracji ma 0700, pliki pobierane są
wyłącznie przez exclusive create, z nieprzewidywalną nazwą; dowiązania i pliki
powyżej limitu są odrzucane. Test pobierania artefaktów potwierdził HTTPS,
przypięty SHA, brak nadpisania pliku i sprzątanie workspace.
