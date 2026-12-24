
### Poprawka widoku aktualizacji po RTM.06

- Karta postępu pod przyciskami, cztery etapy i krótka lista zmian zgodna
  z układem zatwierdzonego podglądu; pełny opis rozwijany bez wewnętrznego scrolla.
- Rzeczywisty procent pobranych bajtów; weryfikacja, zapis i oczekiwanie na
  restart nie przedstawiają umownych wartości jako zmierzonego procentu.
- Potwierdzenie zakończenia dopiero po odczycie oczekiwanego wydania po restarcie.

### 2026.12.24-RTM.07

- Ponawianie nieudanego pobierania do trzech prób, z zachowaniem łącznego
  limitu czasu, kontroli TLS, podpisów i zgodności obrazu.
- Nowa karta postępu z czterema etapami; poprawiony procent pobierania.
- Odświeżenie cache zasobów panelu po aktualizacji.
- Jądro, sterowniki, konfiguracja sieci i integracja HA bez zmian względem RTM.06.
