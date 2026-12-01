# Beispiele

Paare vor und nach der Überarbeitung, nach Kanal. Die Paare sind konstruiert und zeigen typische Muster deutscher KI-Entwürfe. Echte Paare aus Korrekturen des Nutzers kommen dazu, sobald die deutschen Eval-Fälle stehen.

## Ticket-Kommentar

Vorher:

> Nach eingehender Analyse des Sachverhalts lässt sich festhalten, dass das Problem nicht nur im Frontend, sondern auch im Backend verortet ist. Darüber hinaus spielt die Konfiguration des Caches eine zentrale Rolle. Zusammenfassend ist eine Anpassung beider Komponenten erforderlich.

Nachher:

> Der Fehler liegt im Backend: Der Cache liefert nach einem Deployment eine Stunde lang alte Preise. Das Frontend zeigt sie nur an. Ich setze die Cache-Dauer auf fünf Minuten.

Der Kontrastreflex behauptete einen Fehler im Frontend, den es nicht gibt. Die Schlussformel wiederholte nur. Der Kommentar nennt jetzt die Ursache, ihre Folge und den nächsten Schritt.

## MR-Beschreibung

Vorher:

> ## Zusammenfassung
> Dieser Merge Request implementiert eine robuste und skalierbare Lösung zur Validierung von Zeiteinträgen.
> ## Änderungen
> - **Validierung:** Es wurde eine neue Validierung hinzugefügt.
> - **Tests:** Es wurden Tests hinzugefügt.
> - **Dokumentation:** Die Dokumentation wurde aktualisiert.

Nachher:

> Zeiteinträge, die sich mit einem bestehenden Eintrag derselben Person überschneiden, lehnt die API jetzt mit 409 ab. Bisher hat sie beide gespeichert und die Lohnabrechnung hat die Stunden doppelt gezählt.
>
> Zum Prüfen: die Grenzfälle in `TimeEntryValidatorTests` (Eintrag endet genau, wenn der nächste beginnt).

Überschriften, Feldnamen und die Dreierliste fielen weg. Die Beschreibung sagt, was sich für wen ändert, und zeigt, wo der Prüfer hinschauen soll. "Bisher" steht hier, weil eine MR-Beschreibung eine Änderung beschreibt.

## E-Mail an einen Kunden

Vorher:

> Sehr geehrte Frau Meier
>
> Gerne lassen wir Ihnen nachfolgend unser Angebot zukommen. Es ist wichtig zu beachten, dass die Umsetzung binnen vier Wochen erfolgen kann, wobei sich die Kosten auf 12.500,00 CHF belaufen. Lassen Sie uns gerne wissen, falls Sie weitere Fragen haben.

Nachher:

> Sehr geehrte Frau Meier
>
> Im Anhang finden Sie unsere Offerte. Sie kostet CHF 12'500.00 und wir können innert vier Wochen umstellen. Haben Sie Fragen, rufen Sie mich an.
>
> Freundliche Grüsse

Die Fassung nimmt Schweizer Wörter (Offerte, innert) und Schweizer Zahlen und lässt den Selbstkommentar weg. Das E-Mail behält Anrede und Gruss.

## Chat-Antwort

Vorher:

> Gute Frage! Die Ursache für dieses Verhalten ist nicht umfassend dokumentiert. Basierend auf den verfügbaren Informationen dürfte es sich jedoch wahrscheinlich um ein Problem mit der Zeitzone handeln, was die beobachteten Abweichungen erklären würde. Ich hoffe, das hilft!

Nachher:

> Die Einträge sind um genau eine Stunde verschoben. Das passt zu einer Zeitzone: Der Server speichert UTC, der Export rechnet nicht um. Ob es das ist, zeigt ein Eintrag von vor und einer von nach der Umstellung auf die Sommerzeit.

Chatbot-Floskeln und Absicherungsformeln fielen weg. Die Antwort sagt, was man sieht, was es erklären würde und wie man es prüft.

## Dokumentation

Vorher:

> Die Mandantenkonfigurationsverwaltungskomponente dient als zentrale Schnittstelle für die Verwaltung sämtlicher mandantenspezifischer Einstellungen, wodurch eine konsistente Konfiguration über alle Umgebungen hinweg gewährleistet wird.

Nachher:

> Pro Mandant liegen die Einstellungen in der Tabelle `tenant_settings`. Die Klasse `TenantSettings` liest sie beim Start und hält sie im Speicher.

Das Kompositum aus fünf Gliedern, "dient als" und das angehängte "wodurch … gewährleistet wird" fielen weg. Der Text sagt, wo die Einstellungen liegen und wer sie liest.

## Status-Update

Vorher:

> **Status:** In Bearbeitung
> **Fortschritt:** Die Migration der Daten wurde zu 80 % durchgeführt. Des Weiteren wurden die Schnittstellen angepasst. Zudem erfolgte eine Abstimmung mit dem Fachbereich.

Nachher:

> Die Migration ist am Freitag fertig. 80 Prozent der Daten sind drüben, die Schnittstellen laufen schon auf dem neuen System. Der Fachbereich hat die Testdaten abgenommen.

Feldnamen, Passiv ohne Handelnden und die Konnektoren am Satzanfang fielen weg. Der erste Satz sagt, was es für den Leser heisst.

Vorher:

> **Ursache:** Der Token-Refresh läuft vor dem Cache-Warmup. Darüber hinaus spielt die Initialisierung eine zentrale Rolle, weshalb eine robuste Lösung ein Überdenken des gesamten Lebenszyklus erfordert.

Nachher:

> Das Dashboard zeigt nach einem Neustart veraltete Zahlen. Der Token-Refresh läuft, bevor der Cache bereit ist, deshalb schlagen die ersten Abfragen fehl. Ich verschiebe den Refresh hinter den Warmup. Du musst nichts tun.

Der erste Satz nennt die Folge für den Leser, der letzte sagt, dass er nichts tun muss. Feldname, Konnektor und "zentrale Rolle" fielen weg.

## Code-Kommentar

Vorher, in einer Datei mit einzeiligen deutschen Kommentaren:

> Diese Hilfsfunktion dient als zentrale Komponente zur Normalisierung der eingehenden Mandantenkennung, wodurch konsistente Abfragen gewährleistet werden.

Nachher:

> Normalisiert die Mandanten-ID für Cache-Abfragen.

Der Kommentar hat die Länge der anderen Kommentare in der Datei. "dient als" und das angehängte "wodurch … gewährleistet werden" fielen weg.

## Für Leser in Deutschland

Mit der Variante `de` bleiben `ß`, deutsche Anführungszeichen und die Wörter aus Deutschland. Alle anderen Regeln gelten.

Vorher:

> Darüber hinaus stellt die Anpassung der Tarifverträge eine erhebliche Herausforderung dar.

Nachher:

> Schwierig wird auch die Anpassung der Tarifverträge, weil jede Gewerkschaft einzeln verhandelt.
