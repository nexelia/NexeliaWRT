# Grafika i autorstwo

Logo Nexelia: istniejący znak projektu z packages/nexelia-monitor/logo.png
Nexelia OS. Nie zmieniano znaku ani jego kolorów.

ax50.png: render wygenerowany wbudowanym imagegen na podstawie
zatwierdzonego podglądu pulpitu. Polecenie: wyodrębnij/re-renderuj wyłącznie
czarny czteroantenowy TP-Link Archer AX50 widoczny w centrum zaakceptowanego
podglądu; zachowaj kształt, ujęcie lekko z góry, panele w X, otwory
wentylacyjne, mały znak TP-Link i diody; przezroczyste tło, bez orbity,
bez interfejsu i napisów. Jeden plik do wszystkich widoków routera.
To ilustracja urządzenia, nie oznaczenie partnerstwa z producentem.

Szablony nagłówka/stopki i nawigacja pochodzą z luci-theme-bootstrap,
Apache-2.0, Steven Barth, David Menting, Jo-Philipp Wich i zespół LuCI.
Zachowano informacje o autorach w plikach. CSS i panel Nexelia są
rozwijane w Nexelii; informacje o LuCI i bazie OpenWrt są w stopce.

Po korekcie użytkownika zastąpiono uproszczone otoczenie CSS pełnym
renderowanym motywem: router i turkusowo-fioletowa otoczka z podglądu.
Użyto wbudowanego imagegen: zachowaj istniejący router, ujęcie, kulistą
orbitę, wstęgi, znaczniki i poświatę; usuń otaczający interfejs i stały
napis statusu; przezroczyste tło. Wszystkie widoki używają tego samego
pliku ax50.png. Pierścienie CSS na pulpicie są wyłączone.

Finalna korekta: router pozostał pierwotnym oddzielnym ax50.png.
Wyłącznie otoczkę zastąpiono osobnym orbit.png umieszczonym za nim.
Wykresy korzystają z wygładzonych SVG i przezroczystych gradientów,
bez wartości przykładowych. Ikony pochodzą z prostych ścieżek SVG
zapisanych jako kod źródłowy w icons/.
