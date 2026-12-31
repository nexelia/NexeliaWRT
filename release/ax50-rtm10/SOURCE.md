# Źródła i odtworzenie RTM.10 / OWC.06

- Intel-MIPS i wspólne narzędzia: repo `nexelia/NexeliaWRT`, tag
  `ax50-7311-rtm10-owc06-20261231`.
- Pakiety jądra Lantiq i poprawka kalibracji: gałąź
  `codex/ax50-lantiq-7.3.11`, commit `1a737b1afe` w tym samym repo.
- Kompozycja: `release/ax50-7311/compose-variants.py`; profile i budowa
  zestawu w `release/ax50-7311/BUILD.md` i `build-kernel-set.sh`.
- Każdy sysupgrade ma osobny raport validation.json, metadane fwtool,
  manifest komponentów i podpis ucert/usign. Raport z kompozycji jest
  migawką sprzed testu fizycznego; późniejszy wynik jest w TESTING.md.
- Testy: `scripts/ax50-updater-test.py`, `scripts/ax50-updater-ui-test.cjs`,
  `scripts/ax50-image-security.py`, `scripts/ax50-signature-security.py`,
  `scripts/ax50-ha-trust-test.py` i `release/ax50-7311/test-image-userspace.py`.
  Test userspace wymaga QEMU MIPS i narzędzi hosta; AX50_HOST_TOOLS wskazuje
  staging_dir/host/bin. Testy izolowane nie zapisują prawdziwego flasha.

Nie archiwizujemy kluczy podpisu, konfiguracji stanowiska, danych NAND,
certyfikatów urządzenia ani tokenów HA w publicznym repo/załącznikach.
Instalator 0.2.1 pozostaje osobnym, zachowanym wydaniem; nie jest przebudowany
z roboczego kandydata 0.3.1. Podpisy nie zastępują dopasowania modelu i portu.
