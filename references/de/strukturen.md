# Strukturen

Lies diese Datei, wenn ein deutscher Satz schwer zu lesen ist und du wissen willst, warum. Die Muster betreffen den Bau von Sätzen und Texten, nicht einzelne Wörter. Für Wörter und Wendungen gilt [Phrasen](phrasen.md).

Der Slopometer meldet die Satzklammer, lange Sätze und Funktionsverbgefüge. Lange Komposita, Genitivketten, Nominalstil und angehängte Deutungen zählt er nur als Kennzahl, weil auf dem Korpus zu wenige ihrer Funde echt waren. Die übrigen Muster prüft er nicht.

## Satzklammer

Im Deutschen steht das Hilfsverb vorn und das Partizip oder der Infinitiv am Ende des Satzes. Alles dazwischen muss der Leser im Kopf behalten, bis das Verb kommt. Je länger das Mittelfeld, desto später versteht er den Satz.

- Statt: "Wir haben die Konfiguration der Schnittstelle zum Lohnsystem nach den Rückmeldungen aus dem Test mit den drei Pilotkunden im Oktober angepasst."
- Besser: "Nach dem Test mit drei Pilotkunden im Oktober haben wir die Schnittstelle zum Lohnsystem angepasst."

Hat die Klammer zwölf Wörter oder mehr, stell eine Zeitangabe oder einen Grund ins Vorfeld, zieh einen Teil hinter das Verb ("Wir haben angepasst, was die Pilotkunden gemeldet haben") oder mach zwei Sätze daraus. Befund `Satzklammer`. Eine Klammer mit einer Aufzählung von Namen liest sich auch lang gut.

## Lange Sätze

Ein Satz mit 28 Wörtern oder mehr ist meist schwer in einem Zug zu lesen. Fang beim zweiten Verb einen neuen Satz an. Befund `Langer Satz`. Eine lange Aufzählung darf bleiben, wenn sie sich leicht liest, oder sie wird eine Liste.

## Komposita und Genitivketten

Deutsch kann Nomen beliebig zusammensetzen. Ab etwa drei Gliedern muss der Leser das Wort zerlegen, bevor er es versteht. Dasselbe gilt für Ketten von Genitiven.

- Statt: "Mandantenkonfigurationsänderungsprotokoll"
- Besser: "Protokoll der Änderungen an der Mandantenkonfiguration" oder "Änderungsprotokoll pro Mandant"
- Statt: "die Prüfung der Einhaltung der Vorgaben des Datenschutzes"
- Besser: "prüfen, ob wir den Datenschutz einhalten"

Fachbegriffe, die der Leser kennt, bleiben ("Lohnabrechnung", "Pikettdienst"). Neue Zusammensetzungen, die du während der Arbeit gebildet hast, löst du auf.

Der Slopometer kann ein Wort nicht in seine Glieder zerlegen. Er zählt Nomen mit mehr als 20 Buchstaben und Zusammensetzungen aus drei Teilen mit Bindestrich als `Langes Kompositum`, Ketten aus zwei Genitiven als `Genitivkette`. Beides sind Kennzahlen. Die meisten langen Wörter im Korpus waren Fachbegriffe, Amtsnamen oder Titel. Die meisten Genitivketten waren Namen, Titel oder kurze Ketten, die sich gut lesen.

## Nominalstil und Funktionsverbgefüge

Sprachmodelle schreiben deutlich mehr Nominalisierungen als Menschen (Reinhart u. a., PNAS 2025). Wörter auf -ung, -heit, -keit und -tion verstecken das Verb. Funktionsverbgefüge verteilen eine Handlung auf ein blasses Verb und ein Nomen.

| Statt | Besser |
|---|---|
| eine Prüfung durchführen | prüfen |
| zur Anwendung kommen | angewendet werden |
| in Erwägung ziehen | erwägen, überlegen |
| eine Entscheidung treffen | entscheiden |
| Unterstützung leisten | helfen |
| zur Kenntnis nehmen | beachten, lesen |
| nach Durchführung der Prüfung der Unterlagen | nachdem wir die Unterlagen geprüft haben |
| die Sicherstellung der Verfügbarkeit | dafür sorgen, dass es läuft |
| Die Auszahlung erfolgt am Monatsende. | Wir zahlen am Monatsende aus. |

Der Slopometer meldet solche Paare als `Funktionsverbgefüge`, auch "erfolgen", "durchführen" und "vornehmen" mit einem Nomen auf -ung, -tion, -nahme oder -yse. "zur Verfügung stellen", "in Betrieb nehmen" und "Massnahmen treffen" bleiben, weil sie feste Wendungen sind. Sätze mit drei oder mehr Wörtern auf -ung, -heit, -keit oder -tion zählt er als `Nominalstil` (noch eine Kennzahl).

Das Passiv tilgst du nicht pauschal. Menschen nutzen Passivsätze ohne Handelnden sogar häufiger als Modelle. Nenn den Handelnden, wenn er für den Leser zählt.

## Kopula umgangen

KI-Texte weichen dem schlichten "ist", "sind" und "hat" aus. Befund `Kopula umgangen` (noch eine Kennzahl).

- Statt: "Das Gebäude fungiert als Ausstellungshaus."
- Besser: "Das Gebäude ist das Ausstellungshaus."
- Statt: "Die Migration stellt eine grosse Herausforderung dar."
- Besser: "Die Migration ist schwierig, weil …"
- Statt: "Das Modul verfügt über eine Exportfunktion."
- Besser: "Das Modul hat einen Export."

"dient als" bleibt, wenn es eine vorübergehende Rolle beschreibt ("Die Turnhalle diente als Notunterkunft"). "stellt dar" bleibt, wenn ein Bild etwas zeigt ("Das Diagramm stellt den Ablauf dar").

## Angehängte Partizipien

Ein Satz endet mit einer Deutung, die nichts hinzufügt: "…, wodurch die Bedeutung unterstrichen wird", "…, was seine Rolle hervorhebt", "…, was zeigt, dass …". Das englische Vorbild ist ", highlighting …" oder ", ensuring …". Im Deutschen fallen diese Anhängsel besonders auf, weil sie seltener sind. Befund `Angehängte Deutung` (noch eine Kennzahl).

- Statt: "Der Job läuft nachts, wodurch eine hohe Verfügbarkeit gewährleistet wird."
- Besser: "Der Job läuft nachts, wenn niemand im System arbeitet."

Streich die Deutung oder mach einen eigenen Satz mit einem Fakt daraus.

## Kontrastreflex

"nicht nur …, sondern auch", "es geht nicht um X, sondern um Y", "es ist kein X, sondern ein Y", "Y statt X". Sprachmodelle setzen diese Figuren um ein Vielfaches häufiger als Menschen, meist ohne Anlass (Peng u. a., 2026). Befund `Kontrastreflex` (noch eine Kennzahl, auf dem Korpus waren nur 2 von 12 Funden echt).

Frag zweimal. Hat jemand X behauptet oder glaubt der Leser X? Bringt die Korrektur das Argument weiter? Wenn nicht, sag Y direkt.

- Statt: "Das System ist nicht nur schnell, sondern auch zuverlässig."
- Besser: "Das System antwortet in 200 Millisekunden und lief im letzten Jahr ohne Ausfall."
- Bleibt: "Betroffen sind nicht alle Server, sondern nur die mit Exchange 2016." Hier korrigiert der Satz eine Annahme des Lesers.

## Konnektor am Satzanfang

"Darüber hinaus", "Zudem", "Des Weiteren", "Ferner", "Überdies", "Nichtsdestotrotz", "Ausserdem", "Zusätzlich" reihen sich in KI-Texten Satz für Satz aneinander. Befund `Konnektor am Satzanfang` (kalibriert, 188 von 199 Funden echt).

- Statt: "Das Modul exportiert die Rechnungen. Zudem prüft es die Beträge. Darüber hinaus versendet es eine Bestätigung."
- Besser: "Das Modul prüft die Beträge, exportiert die Rechnungen und versendet eine Bestätigung."

Der Konnektor bleibt, wenn er etwas trägt, das der Leser sonst verpasst: eine zweite Bedingung, eine Strafe, die zur ersten dazukommt, einen Gegensatz. Nenn dann lieber die echte Beziehung: "deshalb", "trotzdem", "danach", "dafür".

## Erweiterte Partizipialattribute

Zwischen Artikel und Nomen steht eine ganze Partizipgruppe: "die von der Geschäftsleitung nach langer Diskussion im Herbst beschlossene Reorganisation". Der Leser trägt alles bis zum Nomen mit, ohne zu wissen, worum es geht. Ein Relativsatz nennt zuerst das Nomen und dann, was dazugehört.

- Statt: "Die vom Support seit der Umstellung auf das neue Ticketsystem gesammelten Rückmeldungen werten wir im Januar aus."
- Besser: "Im Januar werten wir die Rückmeldungen aus, die der Support seit der Umstellung auf das neue Ticketsystem gesammelt hat."

Hat das Partizip mehr als eine Ergänzung (wer, seit wann, wodurch), mach einen Relativsatz oder einen eigenen Satz daraus. Kurze Attribute wie "die geänderte Datei" oder "die gestern geänderte Datei" bleiben.

## Vorfeld

KI-Deutsch beginnt auffallend oft mit dem Subjekt und folgt der englischen Satzlogik (Valentinelli, AI-Linguistica 2026). Im Deutschen steht häufig etwas anderes vorn: eine Zeit, ein Ort, ein Objekt, ein Grund.

- Statt: "Das neue Formular gilt seit März. Das Formular ersetzt den Antrag auf Papier."
- Besser: "Seit März gilt das neue Formular. Den Antrag auf Papier braucht es nicht mehr."

## Lehnübersetzungen aus dem Englischen

| Statt | Besser |
|---|---|
| macht Sinn | ergibt Sinn, ist sinnvoll |
| in 2024 | 2024, im Jahr 2024 |
| am Ende des Tages | schliesslich, letztlich |
| Die Wichtigsten Vorteile Im Überblick (Titel-Grossschreibung) | Die wichtigsten Vorteile |
| Backend, Frontend, und Datenbank (Komma vor dem letzten Glied) | Backend, Frontend und Datenbank |
| realisieren (für bemerken) | merken |
| erinnern (ohne "sich", für "sich erinnern an") | sich erinnern an |

## Dreierreihen

Drei Adjektive oder Kurzphrasen zur Betonung ("schnell, zuverlässig und elegant") sind Rhetorik ohne Information. Eine Liste hat so viele Punkte, wie es Dinge gibt.

## Synonym-Rotation

"die Stadt … die Metropole … der urbane Raum". Die Schule lehrt das Ausweichen bis heute, aber es schadet dem Verständnis: Der Leser fragt sich, ob drei Dinge gemeint sind. Wiederhol das richtige Wort.

## Unechte Spannen

"von der Antike bis zur Moderne, von Kunst bis Wissenschaft" reiht Beispiele aneinander und tut so, als wären es Spannen. Echte Spannen in Zeit und Raum sind in Ordnung: "von Montag bis Freitag". Bei Zahlen und Jahren steht "bis" oder der Halbgeviertstrich ohne Leerschlag, nicht der Bindestrich: "2020 bis 2024" oder "2020–2024", nicht "2020-2024".

## Unbelegte Aussagen

"Studien zeigen", "Experten sind sich einig", "Beobachter meinen", "es wird oft gesagt", "in den letzten Jahren stark gewachsen". Nenn, wer etwas sagt, und gib dem Trend seine Zahl. Sonst streich die Aussage.

- Statt: "Studien zeigen, dass Homeoffice die Produktivität steigert."
- Besser: "In unserer Umfrage vom März sagten 41 von 60 Mitarbeitenden, dass sie zu Hause mehr erledigen."

## Fazit und Ausblick

Ein erster Satz, der die Frage wiederholt. Am Schluss "Insgesamt zeigt sich …", "Zusammenfassend lässt sich sagen …" oder ein Abschnitt "Fazit" oder "Herausforderungen und Ausblick". Fang mit der Antwort an und hör mit dem letzten neuen Fakt auf. Eine Zusammenfassung gehört an den Anfang, wenn überhaupt. Konkrete Probleme erwähnst du dort, wo sie hingehören.

## Formatierung

- Fettdruck nur für einzelne Begriffe, die der Leser finden muss. Kein fettes Schlagwort mit Doppelpunkt am Anfang jedes Punkts ("**Flexibilität:** Das System erlaubt …"). Befund `Fetter Feldname`.
- Überschriften benennen, sie preisen nicht an. Keine "X und Y"-Paare wie "Herausforderungen und Chancen", keine Überschrift ohne eigenen Text darunter.
- Halt die Hierarchie der Überschriften ein und überspring keine Ebene. Wiederhol den Titel nicht als erste Überschrift.
- Nimm die Listen des Zielsystems, keine kopierten Zeichen wie • am Zeilenanfang. Keine Mini-Tabelle für etwas, das in einen Satz passt.
- Keine Emojis in sachlichen Texten, keine Trennlinien zwischen Abschnitten.
- Kein Gedankenstrich in Prosa. Stell den Satz um.

## Was kein Muster ist

Diese Merkmale sagen nichts darüber, wer einen Text geschrieben hat. Wer sie vermeidet, macht den Text schlechter.

- Fehlerfreie Rechtschreibung und ein förmlicher Ton.
- Gute Lesbarkeit und Kürze.
- Ein einzelnes Verbindungswort. Erst die Häufung fällt auf.
- Abschwächende Wörter ("eher", "meist", "vielleicht") und klare Superlative ("der erste", "der einzige").
- Markdown an sich.
- Texte von vor dem 30. November 2022. Wer dort ein Muster findet, hat einen menschlichen Text mit diesem Muster gefunden.

Ein Text ohne diese Muster kann trotzdem von einer Maschine stammen. Überarbeite für den Leser, nicht für einen Detektor.
