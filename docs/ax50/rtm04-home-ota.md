# Aktualizacja NexeliaWRT RTM.03 do RTM.04

W LuCI: System → Aktualizacje NexeliaWRT → Sprawdź → Pobierz.
Po weryfikacji wybierz Zainstaluj. Zachowana zostaje konfiguracja; zapis
dotyczy aktualnego banku, drugi pozostaje bez zmian. Nie odłączaj zasilania.
Po restarcie sprawdź wersję RTM.04, następnie System → Home Assistant.
Włącz dodatek i podaj aktualny adres IPv4 HA, po czym Zapisz i zastosuj.
Opcjonalne udostępnianie klientów Wi-Fi jest osobnym przełącznikiem.
Pobierz YAML w tym panelu; nie duplikuj istniejących sensorów HA.

Źródła dodatku i skryptów: gałąź codex/ax50-rtm04-home-ota NexeliaWRT.
Zmiana względem RTM.03 dotyczy dodatku i etykiet wydania.
Informacje o składnikach producentów pozostają takie jak w bazowym RTM.03.
