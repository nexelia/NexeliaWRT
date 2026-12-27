# Weryfikacja publicznego zestawu 0.2.0 / RTM.08 / OWC.04

Stan publikacji: 27 grudnia 2026. Pliki firmware zachowują datę wydania
24 grudnia; nazwa tagu zestawu pozostaje ax50-rtm08-owc04-20261226.

- RTM.08: potwierdzono działający fizyczny AX50 przez SSH, wydanie RTM.08
  i jądro 7.3.7. W tej publikacji nie wykonywano kolejnego flashowania.
- Pierwsza instalacja: wcześniejsze próby na AX50 z RTM.03 i OWC.03
  przeszły przez fabryczny system. Nie przedstawiamy ich jako testu nowych
  plików 08/04 ani nowych pakietów instalatora 0.2.0 na sprzęcie.
- Oba first-install.img: CRC nagłówków uImage i danych, SHA-256, rozmiary
  dla mniejszego banku, identyczność jądra i rootfs z podpisanym sysupgrade.
- Symulacje silnika: 10 scenariuszy, oba kierunki A/B, brak zapisu w dry-run,
  odrzucenie środowiska tylko do odczytu i obsługa chwilowego dostępu SSH.
- Testy panelu instalatora, przenośnego SSH, pobierania i lokalnych obrazów:
  zakończone powodzeniem. Testy flashowania używają atrap.
- Debian 13 amd64: PyInstaller, DEB 0.2.0 i test gotowego programu zakończone
  powodzeniem. Windows x64: natywna budowa windows-2022, testy źródeł
  i gotowego EXE zakończone powodzeniem, ZIP sprawdzony pod kątem integralności.
  [Przebieg CI](https://github.com/nexelia/NexeliaWRT/actions/runs/52076000227).
- Poprzednia weryfikacja RTM.08 obejmowała podpisy firmware/APK, A/B v2,
  backend aktualizacji, testy panelu i rozpoznawania urządzeń, eksport YAML
  oraz 16 odczytów HA w QEMU. Jądro pozostało takie jak w RTM.07.
- OWC.04: zweryfikowano strukturę, podpisy, zachowanie jądra 6.18.67 z OWC.03
  i dodatek HA. Pełny rozruch OWC.04 oraz Wi-Fi/WAN na sprzęcie nadal
  wymagają próby. To wariant eksperymentalny.
- Zrzuty: rzeczywisty rootfs każdego wydania uruchomiony w odizolowanym
  QEMU/Malta na pomocniczym jądrze 7.3.7. To test interfejsu, nie sterowników AX50.
- Kontrola prywatności: brak domowej konfiguracji sieci, haseł i kluczy SSH
  w opublikowanych obrazach i zrzutach. Po instalacji ustaw własne hasło.

Do zgłoszenia testu podaj model i rewizję, wydanie, system komputera,
etap i zanonimizowany błąd. Nie wysyłaj hasła, kopii konfiguracji, kluczy
ani pełnych logów zawierających prywatne adresy i nazwy sieci.

## Instalator 0.2.1 i końcowa publikacja

Pusta pamięć podręczna w gotowym programie 0.2.0 wykazała timeout Nexelia Git.
0.2.1 zachowuje silnik zapisu i obrazy, dodaje zapasowe pobieranie z GitHuba
oraz nie przekazuje tokenów do publicznego pobierania. Testy obejmują timeout
pierwszego źródła, poprawny mirror, uszkodzone pliki i usuwanie pliku tymczasowego.
Gotowy program Debian 0.2.1 pobrał oba obrazy na pustym cache i przeszedł
self-test oraz próbę GUI. Windows CI 52079090659 zakończone powodzeniem.
Źródła aplikacji: commit d32c9aedf98507b2d49542f69a2644fe61eaa977.
Publikacja na forum: wątek 54, przypięty w dziale Poradniki: elektronika,
firmware i IoT. Strona główna pokazuje go jako wyróżniony artykuł.
