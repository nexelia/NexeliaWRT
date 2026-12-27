# Źródła i odtworzenie wydania

NexeliaWRT RTM.08 nie jest nową kompilacją całego kernela: skrypt aktualizuje
rootfs podpisanego RTM.07, zachowując jego jądro i sterowniki.

- Dokładny snapshot źródeł poprawek RTM.08:
  [a9d900fae66f9b538cac2c1b6156b337908ed937](https://github.com/nexelia/NexeliaWRT/tree/a9d900fae66f9b538cac2c1b6156b337908ed937),
  dołączony jako NexeliaWRT-RTM.08-build-source.tar.gz.
- Budowa RTM: scripts/ax50-home-build-rtm08.sh HOST_TOOLS_TREE RTM07_SYSUPGRADE
  NEW_DIRECTORY PRIVATE_SIGNING_DIRECTORY. Kolejne skrypty rtm05, rtm06,
  rtm07 i rtm08 opisują łańcuch zmian. Klucze prywatne nie są dystrybuowane;
  własną kompilację podpisz własnym kluczem.
- RTM08-source.patch jest poprawką względem RTM.07, commit 30b02498d5.
- OWC.04: scripts/ax50-home-build.sh w tym samym snapshocie opisuje dodanie
  HA do OWC.03 i zachowanie jego jądra. To przepakowanie istniejącej bazy,
  a nie wykonana teraz pełna kompilacja od zera. Identyfikator bazowego
  firmware w obrazie: r0-a3508f4, Lantiq/xrx500, Linux 6.18.67.
- Pierwsza instalacja: scripts/ax50-fullimage.py w źródłach instalatora
  pakuje oryginalne sekcje sysupgrade bez zmiany ich bajtów.
- Instalator: installer/requirements-build.txt, build_debian.sh i workflow
  .github/workflows/ax50-installer-test.yml. Dołączone źródła 0.2.0 obejmują
  silnik, GUI, katalog, testy i narzędzie pakowania obrazu.

Źródła bazowe, pakiety, feedy, host tools i noty licencyjne Intel-MIPS są
zachowane w [wydaniu RC5](https://github.com/nexelia/NexeliaWRT/releases/tag/ax50-v1-intel-mips-7.3.7-rc5)
oraz [jego kopii Nexelia Git](https://git.nexelia.pl/nexelia/NexeliaWRT/releases/tag/ax50-v1-intel-mips-7.3.7-rc5).
Są to oddzielne pliki *-openwrt-sources.tar.gz, *-package-sources.tar,
*-feed-sources.tar, *-host-sources.tar, *-notices.tar.gz i BUILD.md.
Nie należy utożsamiać samego automatycznego archiwum GitHub ze wszystkimi
źródłami bibliotek i narzędzi użytych w firmware.

Autorstwo i warunki odrębnych programów urządzenia: NOTICE.md.
Prawa do dalszej dystrybucji Wave600 i Ethernet PHY pozostają niepotwierdzone.
