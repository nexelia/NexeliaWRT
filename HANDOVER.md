# AX50 — aktualizacja Linux 7.3.11

Użytkownik zlecił aktualizację jądra i projektu. Wydanie kernel.org 7.3.11
z 23 grudnia 2026 potwierdzone w oficjalnym indeksie i ChangeLog.
Izolowana gałąź codex/ax50-kernel-7.3.11 bazuje na źródłach rzeczywiście
użytego Intel-MIPS RC5: tag ax50-v1-intel-mips-7.3.7-rc5,
commit 02389b361eef27eb168afffcda83b37e788904ac.

Publiczny RTM.08 i instalator 0.2.1 pozostają bieżącym wydaniem do czasu
walidacji następcy. Nie nadpisywać istniejących plików wydania. Nie flashować
routera ani nie zmieniać kanału stable w ramach przygotowania kompilacji.

Plan: docs/AX50-LINUX-7.3.11.md. Zachować panel Orbit, funkcje RTM.08,
OTA i format A/B v2. Kernel oraz wszystkie moduły muszą pochodzić z tej
samej nowej kompilacji; nie mieszać kmod z 7.3.7 i 7.3.11. Klucze istniejącej
serii są poza repozytorium i nie mogą trafiać do źródeł ani logów.
