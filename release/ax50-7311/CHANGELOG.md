# RTM.09 / OWC.05 — Linux 7.3.11 (kandydaci)

- Wspólna aktualna seria jądra dla Intel-MIPS i Lantiq, po dwa profile.
- Cały zgodny zestaw kernel/kmod przebudowany na 7.3.11.
- Oba jądra mieszczą się w mniejszych wolumenach fabrycznego układu A/B.
- NexeliaWRT zachowuje Orbit, OWC standardowy LuCI; wspólne poprawki panelu,
  identyfikacji urządzeń, aktualizatora i HA są utrzymywane z jednego źródła.
- Dwa dotychczasowe adresy OTA i ich zaufane podpisy zachowane. Dwa nowe
  profile mają odrębne nazwy kanałów, aby nie pomylić produktu i portu.
- OWC.04: podpisany pakiet zgodności naprawia brakującą ścieżkę klucza
  przez alias istniejącego zaufanego klucza. Nowe obrazy mają prawidłową ścieżkę.
- Instalator 0.3.0: cztery warianty w układzie 2×2, pobieranie wybranego
  pliku i weryfikacja SHA-256, zachowany silnik i autorstwo.

To nie jest raport testu fizycznego ani deklaracja poprawy wydajności.

- Zachowano instalator 0.2.1 jako obecny; nowe OTA nie wymaga jego wymiany.
- Przygotowano własny podpisany kanał OWC, oddzielony od NexeliaWRT.
- Naprawiono PATH narzędzi podczas weryfikacji stagingu OTA.
- Zlecono audyt publicznego kodu Daybreak Xhigh, bez prywatnych konfiguracji.

## Następne RTM — zmiany źródłowe, jeszcze niewydane

- Karta OTA zachowuje nagłówek i opis przy odpowiedziach RPC, zamiast usuwać
  i tworzyć całą zawartość karty. Rozwinięta lista zmian zachowuje swój stan.
- Poprawka UI przeszła test automatyczny i lokalny podgląd Chrome z atrapą
  aktualizatora. Nie zmienia bajtów RTM.09 ani działającego routera.
