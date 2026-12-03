# Rozwój NexeliaWRT

Gałąź `nexelia-wrt` to wspólna linia projektu Nexelia. Gałąź
`ax50-next-functions-published` dokumentuje opublikowany build, natomiast
gałęzie tematyczne `ax50-*` są podstawą PR-ów do autora portu.
Historia OpenWrt, portu AX50 i podpisy autorów pozostają zachowane.

## Przygotowanie środowiska

Użyj linuksowego systemu plików rozróżniającego wielkość liter, także przy WSL.
Nie kompiluj bezpośrednio w katalogu Windows montowanym przez `/mnt/c` lub
`/mnt/f`. Narzędzia i ogólny proces opisuje
[oryginalny README](../ax50/OPENWRT_README.md).

```sh
git clone --branch nexelia-wrt https://github.com/zohan85/NexeliaWRT.git
cd NexeliaWRT
./scripts/feeds update -a
./scripts/feeds install -a
make menuconfig
```

Wybierz target Lantiq, podtarget xrx500 i profil Archer AX50 v1 EU. Dobierz
pakiety do wolnego miejsca, zapisz konfigurację i wersje feedów. Kompilację
można uruchomić przez `make -j6`; przy błędzie zbierz czytelny log przez
`make -j1 V=s`. Nie uruchamiaj dwóch niezależnych make w tym samym SDK.

## Odtwarzalność wydania

Powyższe polecenia przygotowują zwykły build OpenWrt; nie gwarantują odtworzenia
bajt w bajt naszego gotowego wydania. Zmienne feedy należy przypiąć do commitów,
a pakowanie obrazu i lokalnego repozytorium jest osobnym etapem.

Wydanie `next-functions-20261203` bazuje na commicie
`969844e5d5425629b23f807d98978855f503c100`, Linux 6.12.112,
ABI `6458693b59685e81022e5ec7ae1cec28`. W zasobach wydania są `source.json`,
`packages.manifest`, sumy obrazów i jawny lokalny hook `99-ax50-local-feed`.
Obraz zawiera polskie słowniki i podpisany lokalny feed pakietów. Prywatnego
klucza podpisującego nie publikujemy; własne wydania wymagają własnego klucza.

Późniejsze commity prezentacji Nexelia nie przebudowują opublikowanego obrazu.
Zmiana kernela wymaga ponownego zbudowania pasujących kmodów i repozytorium.
Domyślny kontener z generic builda nie staje się automatycznie zgodnym obrazem
`ax50-a-v1`; patrz [dokumentacja aktualizatora](../ax50/bank-a-sysupgrade.md).

## Przekazywanie zmian

Oddzielaj poprawki sterownika i sprzętu od prezentacji Nexelia. Opisuj
konkretny błąd, zmianę zachowania, model, obraz i zakres wykonanych testów.
Zachowuj `Signed-off-by`. Do publicznych logów nie dodawaj haseł, kluczy,
kopii konfiguracji ani plików kalibracji użytkownika.
