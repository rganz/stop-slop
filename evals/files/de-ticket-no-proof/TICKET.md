Titel: Cache-Service startet lokal nicht

Der Cache-Service stürzt beim Start ab (`ConnectionRefused 127.0.0.1:6379`), weil in der lokalen Compose-Datei der Hostname fehlt. Auf Staging und Produktion ist er gesetzt.

Lösung: `CACHE_HOST=cache` in der lokalen Compose-Datei ergänzen.

Lokal getestet (develop): Mit dieser Einstellung startet der Service und ist healthy. Ich habe den Stack dreimal neu aufgesetzt, alle 27 Container liefen. Verifiziert mit `docker compose ps` am 18. November.

Akzeptanzkriterien:
- Nach `docker compose up -d` läuft der Cache-Service ohne Fehler.
