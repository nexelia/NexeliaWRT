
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

### Panel po RTM.07 — polskie formularze i urządzenia

- Polskie strony klienta Wi-Fi/relayd, roli portu WAN i wymagań hasła,
  także tytuły i zakładki. Opis AP wyjaśnia zajęte radio 5GHz.
- Spójne przyciski Zapisz / Zapisz i zastosuj; poprawka tła listy rozwijanej.
- Urządzenia wyłącznie w głównym menu; rozpoznawanie nazw DHCP/DNS,
  producentów MAC i trwałe własne nazwy, bez modyfikowania DHCP.
- Usunięty nieistniejący feed intel-mips/xrx500; ogólne pakiety base dostępne.
  Nie zapewnia to repozytorium modułów jądra dla downstreamowego targetu.

### 2026.12.24-RTM.08

Wydanie powyższych poprawek panelu w podpisanym obrazie do aktualizacji online.
Kernel i sterowniki zachowane z RTM.07. Własne nazwy urządzeń są konfiguracją
zachowywaną przy aktualizacji. Pełny rozruch oczekuje na instalację użytkownika.
