# Nexelia AX50 — trzeci format: Linux z terminala

Paczka zawiera niezmieniony instalator 0.2.1, dodatkowy skrypt startowy i
biblioteki wskazane w jego publicznym wydaniu. DEB i wersja Windows pozostają
bez zmian. Obrazy firmware są pobierane przez dotychczasowy instalator.

## Uruchomienie

Rozpakuj archiwum i w terminalu przejdź do jego katalogu:

```sh
tar -xzf NexeliaAX50-0.2.1-linux2-x86_64-python.tar.gz
cd NexeliaAX50-0.2.1-linux2
./run-linux.sh --check
./run-linux.sh
```

Wymagany jest pulpit graficzny, Python 3.10 lub nowszy z venv/pip oraz Linux
x86_64 z glibc >= 2.34. To obejmuje wiele współczesnych dystrybucji; sam format
nie jest ograniczony do Debiana. Nie deklarujemy testów na każdej dystrybucji.
Alpine/musl, starsze glibc i ARM nie są objęte tym wariantem.

Pierwszy start potrzebuje internetu do pobrania wskazanych bibliotek z PyPI.
Skrypt tworzy środowisko w `~/.local/share/nexelia-ax50-linux/0.2.1-linux2`.
Nie wymaga sudo, nie instaluje pakietów do systemowego Pythona i nie uruchamia
operacji na routerze podczas `--check`. Następne starty korzystają z tego
samego środowiska. Usunięcie powyższego katalogu usuwa biblioteki launchera.

Uruchomienie z terminala otwiera okno dotychczasowego programu. Nie jest to
nowy tekstowy kreator ani nowy silnik instalacji. Przed wgrywaniem przeczytaj
oryginalne `installer/README.md` i `installer/NOTICE.md`.

Jeżeli Qt zgłosi brak biblioteki platformy xcb/Wayland, uzupełnij wymagane
biblioteki pulpitu z menedżera pakietów swojej dystrybucji. Launcher nie zmienia
sterowników ani ustawień sesji.

Wariant linux2 ma zgodne zależności także dla Pythona 3.10. Na Ubuntu 22.04
w teście CI wymagane biblioteki pulpitu przygotowuje się poleceniem:

```sh
sudo apt install libegl1 libgl1 libxkbcommon0 libdbus-1-3 libfontconfig1 libxcb-cursor0
```

W innych dystrybucjach nazwy pakietów mogą się różnić. Instalator jest
uruchamiany bez sudo; uprawnienia administratora dotyczą wyłącznie
uzupełnienia brakujących bibliotek systemowych przez menedżer pakietów.
