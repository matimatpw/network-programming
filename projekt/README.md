# Uruchomienie
1. `./root_key_generation.sh` - Generuje klucz i certyfikaty Self Signed CA i 
kopiuje je do katalogów aplikacji.
2. `docker compose build`
3. `docker compose up`

### Uruchomienie scenariusza testowego
1. `docker compose down`
2. `docker compose -f test-[nazwa-scenariusza].yml up`
3. `docker compose -f test-[nazwa-scenariusza].yml down`
