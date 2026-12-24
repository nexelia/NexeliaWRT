# Archer AX50 v1 EU — Home Assistant

## 24 grudnia 2026, przed zmianą

Punkt wyjścia to gałąź beta/ax50-6.18. W urządzeniu z czystym systemem
HA wykrył adres w DHCP, ale odczyt REST kończył się HTTP 404. Osobny
wpis OpenWrt ubus nie otrzymał dostępu do stacji. Lokalne obrazy OWC.02
i RTM.02 nie mają dodatkowego CGI ani dedykowanej reguły get_clients.
Nie zmieniono routera, instalacji HA, reguł dostępu ani banków.

Użytkownik wybrał plugin wbudowany w oprogramowanie z przełącznikiem.
Plan obejmuje domyślnie wyłączony dodatek LuCI, jeden dozwolony adres
serwera w sieci lokalnej i zachowanie ścieżki oraz 16 identyfikatorów HA.
Konfiguracja instalacji i materiały podpisujące pozostają poza Git.
Próby wykonujemy w odizolowanym środowisku bez wgrywania oprogramowania
do działającego punktu dostępowego. Obrazy testowe i publikacja stabilna
są osobnymi etapami.
