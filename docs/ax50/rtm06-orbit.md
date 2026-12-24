# Nexelia WRT RTM.06 Orbit

Motyw luci-theme-nexelia obejmuje wszystkie istniejące strony LuCI:
formularze, tabele, komunikaty, okna modalne i stronę logowania. Dodaje
własny pulpit i listę znanych urządzeń, bez zastępowania formularzy
statycznymi obrazami. Oryginalne funkcje, walidacja i ACL pozostają.

Wygląd opiera się na zaakceptowanych renderach. Oddzielny router i orbita
są zasobamiPNG z imagegen; wykresy są dynamicznymi SVG rzeczywistych
pomiarów. Brak danych wyświetla kreskę, brak świeżych pomiarów komunikat.
Informacje o źródłach i grafice: package/nexelia/luci-theme-nexelia/ASSETS.md.

Budowa: scripts/ax50-home-build-rtm06.sh HOST_TOOLS_TREE RTM05_SYSUPGRADE
NOWY_KATALOG PRYWATNY_KATALOG_PODPISUJĄCY. Zachowuje kernel, aktualizuje
pakietHA, dodaje podpisany pakietmotywu, źródła panelu aktualizacji,
weryfikuje układA/B, podpis i zgodność elementów. Rootfs porównać
z pakietami źródłowymi i sprawdzić odczyt HTTP każdego widoku.

Pierwszy start wybiera motywOrbit przez /etc/uci-defaults/90-nexelia-orbit.
Zmiana dotyczy tylko LuCI: mediaurlbase, resourcebase i wpis motywu.
Nie zmienia haseł, ustawień sieci, AP/relayd ani ustawieńHA.
Można wybrać BootstrapDark w System → System → Język i styl.

Wydanie przeznaczone do kontrolowanej próby z działającego NexeliaWRT.
Test interfejsu wykonano na RTM.05 z tymczasowo wdrożonym motywem;
walidacja podpisanego obrazuRTM.06 i sysupgrade -T przeszły. Pełny
rozruch RTM.06 pozostaje do potwierdzenia po instalacji.
