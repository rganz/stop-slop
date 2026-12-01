---
name: stop-slop-de
description: "Deutsche Texte (German) so schreiben, dass der Leser die Fakten ohne Füllstoff, erfundene Aussagen und KI-Muster bekommt, in Schweizer Hochdeutsch, ausser das Publikum ist in Deutschland. Auch zum Überarbeiten vorhandener deutscher Texte. Nutze den Skill vor jedem deutschen Text, den ein Mensch liest, auch vor kurzen: E-Mails, Chat-Antworten, Status-Updates, Tickets, MR-Beschreibungen, Kommentare, Dokumentation, Konzepte, Berichte. Ebenso, wenn ein deutscher Text gekürzt, geprüft, entschlackt oder vermenschlicht werden soll. Für englische Texte gilt stop-slop."
when_to_use: "Vor einem deutschen Text für einen Leser und wenn ein deutscher Text geprüft, gekürzt oder überarbeitet werden soll."
---

# Stop Slop auf Deutsch

Slop ist Text, durch den sich der Leser durchgraben muss: mehr Wörter als Fakten, Aussagen, die niemand geprüft hat, Wendungen aus der Schablone. Sprachmodelle wurden auf Länge, Formatierung und vertraute Formeln belohnt und rutschen deshalb von selbst dorthin. Leser beurteilen Slop vor allem nach Relevanz und Dichte, also beginnt die Arbeit vor dem ersten Satz.

Deutsche KI-Texte haben eigene Muster. Sie folgen oft der englischen Satzlogik, stapeln Nomen, weichen dem schlichten "ist" aus und hängen Partizipien an. Dieser Skill beschreibt diese Muster für das Deutsche. Er übersetzt die englischen Regeln nicht.

## Variante

Schreib Schweizer Hochdeutsch (`ch`), ausser der Nutzer sagt, das Publikum sei in Deutschland. Dann gilt die Variante `de` und die Regeln dieses Abschnitts fallen weg.

- Kein `ß`, immer "ss": Strasse, gross, ausser, schliesslich. Code, Pfade, Feldnamen und wörtliche Zitate bleiben, wie sie sind.
- Gerade Anführungszeichen "so", im Zitat 'so'. Keine Guillemets, keine deutschen und keine typografischen englischen Anführungszeichen. (Hausregel)
- Kein Komma vor "und" oder "oder" zwischen Hauptsätzen, Aufzählungsgliedern oder gleichrangigen Nebensätzen. Das Komma bleibt, wo es einen Nebensatz, eine Infinitivgruppe oder einen Einschub schliesst. (Hausregel)
- Tausender mit Hochkomma (12'000), Franken und Rappen mit Punkt (CHF 1'250.50).
- "z.B." oder "zum Beispiel" vor einem Beispiel, nie "etwa". "etwa 20 Personen" im Sinn von "ungefähr" bleibt. (Hausregel)
- "Lohn", nie "Salär", auch in Zusammensetzungen. (Hausregel)
- Das Schweizer Wort, wo es die übliche Form ist: Ferien, Spital, Velo, Offerte, Pendenz, Traktandum, Entscheid, innert. Streu keine Helvetismen ein, nur damit der Text schweizerisch klingt. Bist du unsicher, woher ein Wort stammt, schau im Wiktionary nach der regionalen Angabe.
- "der Gateway", "das E-Mail", "die Limite". (Hausregel für "der Gateway")

Die ganze Liste mit Grammatik, Zahlen und Wortschatz steht in [Varianten](../../references/de/phrasen.md#varianten), die Wortliste nach Sachgebiet in [Helvetismen](../../references/de/helvetismen.md). "Hausregel" heisst, dass die Regel über den Schweizer Standard hinausgeht, weil der Nutzer es so will.

## Vor dem Schreiben

1. Nimm die verlangte Grösse wörtlich. "Eine kurze Notiz" ist eine Zeile. "Nur Titel und Links" sind ein Titel und Links. Eine Grösse oder Form, die der Nutzer nennt, ist das Höchstmass. Auch die kurze Fassung sagt, was die Folge ist: was kaputtgeht, was der Leser tun muss.
2. Notier, was der Leser braucht: die Antwort, die Änderung, den Entscheid, die Aufgabe. Lass weg, was er anderswo sieht (Diff, Code, Oberfläche, verlinktes Ticket) und was gleich bleibt. Kürz Wörter, nicht Höflichkeit und keinen Schritt, den der Leser nicht selbst ableiten kann. Ein E-Mail behält seinen Dank. Sagt der Nutzer, was ihm am wichtigsten ist, steht das zuerst.
3. Wähl die Form für den Kanal aus der Tabelle. Setz ein Höchstmass, einen Satz oder Punkt pro Fakt, den der Leser braucht.
4. Wenn du in eine bestehende Datei schreibst, lies zuerst den Text um die Stelle herum. Übernimm Länge und Stil der Kommentare, Abschnitte und Begriffe. Bau auf dem vorhandenen Text auf und schreib keinen neuen einleitenden Absatz.

| Kanal | Form | Höchstmass |
|-------|------|------------|
| Chat-Antwort oder Erklärung | Zuerst die Antwort, in den Worten des Lesers | 3 bis 5 Sätze, ausser er will mehr |
| Status-Update oder "Was fehlt noch?" | Erster Satz: was es für den Leser heisst (fertig oder nicht, was er tun muss). Dann kurz der Grund | 4 Sätze |
| Störung oder Analyse | Auswirkung und Ursache zuerst, dann die Behebung, Folgeaufgaben mit Verantwortlichen als Liste | 8 Zeilen |
| MR-Beschreibung | Was sich ändert und warum, ohne aufzuzählen, was der Diff zeigt, dazu höchstens 5 Punkte zum Prüfen | 2 Sätze und 5 Punkte |
| Ticket oder Review-Kommentar | Schlichte Sätze, nach zwei Sätzen eine Liste, keine Überschriften und Tabellen | 6 Zeilen |
| E-Mail oder Chat-Nachricht | Anrede, die Nachricht, wie es weitergeht, Dank, kurze Sätze in der Stimme des Absenders, keine Aufzählung, kein Fettdruck | 6 Sätze |
| Code-Kommentar | Sprache und Stil der Datei, der Grund statt der Schritte | 1 bis 2 Zeilen |
| Ergänzung in README oder Doku | Ein Satz an der Stelle, wo der Leser sucht, mit Link zur Quelle | 3 Sätze |
| ADR | Die Überschriften der Vorlage, der Entscheid in einer Zeile, Kontext und Folgen als Punkte, Links | 1 Satz für den Entscheid, je höchstens 5 Punkte für Kontext und Folgen |
| Konzept | Die Überschriften der Vorlage oder des Themas, Sätze für Begründungen, Listen für Varianten und Schritte | 1 Satz oder Punkt pro Fakt, den der Leser braucht |
| Plan | Was du hinzufügst oder änderst, nicht was bleibt | 1 Zeile pro Änderung |

Commit-Meldungen sind englisch, dafür gilt stop-slop. Tabellen sind für Vergleiche mehrerer Dinge nach mehreren Merkmalen. Überschriften braucht nur ein Text, der länger als ein Bildschirm ist.

## Beim Schreiben

- Fang mit dem Punkt an. Der erste Satz trägt die Antwort, die Änderung oder die Folge.
- Nimm die Wörter des Lesers: Beschriftungen der Oberfläche, Produktnamen, die Begriffe aus der Anfrage. Ersetz interne Codenamen und Variablennamen, die der Leser nicht kennt. Am Ende einer langen Sitzung schreibst du für jemanden, der nicht dabei war, und erklärst jede Bezeichnung, die während der Arbeit entstanden ist.
- Sag nur, was du geprüft hast, und zeig es mit einer Zahl, einem Namen, einer Datei oder einem Ergebnis. Eine ungeprüfte Ursache nennst du einmal als Vermutung. Erfinde keine Motive, keine Zustimmung, keine Vorgeschichte und keinen Erfolg. Schreib eine Aussage einer genannten Quelle zu, nicht "Studien" oder "Experten". Erfinde nie Quellen, Links, ISBN oder DOI und belege nur, was die Quelle sagt. Trag keine Meinung als Fakt ein. Glätte Probleme nicht weg. Was nicht funktioniert hat, steht im Text. Siehe [Belege](../../references/de/phrasen.md#belege-und-quellen).
- Nenn, wer handelt. Software zählt als Handelnde. Das Passiv passt, wenn das Behandelte das Thema ist. Gib Dingen das schlichte Verb für das, was sie tun (liest, gibt zurück, lehnt ab), und lass menschliche Verben (schluckt, vergisst, will) für Menschen.
- Schreib "ist" und "hat", wo sie passen. "Die Tabelle ist die Grundlage" statt "Die Tabelle dient als Grundlage". Siehe [Kopula](../../references/de/strukturen.md#kopula-umgangen).
- Nimm das schlichte Verb: "schrieb" statt "verfasste", "half" statt "leistete Unterstützung", "nutzte" statt "bediente sich". Löse Funktionsverbgefüge und Nominalketten in Verben auf: "nachdem wir die Unterlagen geprüft haben" statt "nach Durchführung der Prüfung der Unterlagen". Siehe [Nominalstil](../../references/de/strukturen.md#nominalstil-und-funktionsverbgefüge).
- Halt die Verbklammer kurz. Stehen zwischen "hat" und dem Partizip oder zwischen "wird" und dem Infinitiv zwölf Wörter oder mehr, stell um oder teil den Satz. Siehe [Satzklammer](../../references/de/strukturen.md#satzklammer).
- Bau keine langen Komposita und Genitivketten. Ab drei Gliedern löst du auf: "die Liste der Kunden, deren Rechnung offen ist" statt "die Offene-Rechnungen-Kundenliste" oder "die Liste der Kunden der Abteilung des Verkaufs". Siehe [Komposita](../../references/de/strukturen.md#komposita-und-genitivketten).
- Sag jeden Fakt einmal. Nach einer klaren Aussage hör auf: keine zweite Erklärung, keine Lehre daraus, kein "entscheidend" oder "zentral" als Etikett.
- Beschreib, was ist, nicht wie es dazu kam. Eine erste Fassung hat kein "neu", "bisher" oder "statt". Der Leser kennt deine Anweisungen und deine Arbeitsschritte nicht. Lass "wie gewünscht", die verwendeten Skills, Analysewerte und Hinweise auf Prüfungen weg.
- Wenn du als der Nutzer schreibst (sein Kommentar, sein E-Mail), behalt seine Sätze und Gründe. Korrigier Tippfehler. Füg keine Argumente, Risiken oder Zusammenfassungen hinzu.
- Teil einen Satz, der 28 Wörter oder mehr hat. Kein Semikolon in Prosa, mach zwei Sätze daraus. (Hausregel) Parallele Dinge (Folgeaufgaben, Optionen, Schritte) gehören in eine Liste. Die Länge eines Absatzes folgt dem Inhalt und eine Liste hat so viele Punkte, wie es Dinge gibt, nicht drei aus Gewohnheit.
- Kein "Feld: Fakt" am Satzanfang und kein Doppelpunkt, der Spannung aufbaut. Schreib den Satz. (Hausregel)
- Kein Gedankenstrich in Prosa. Stell den Satz um. Der Halbgeviertstrich ohne Leerschlag bleibt für Spannen (2020–2024).
- Setz eine Gegenüberstellung ("nicht nur …, sondern auch", "nicht X, sondern Y") nur, wenn der Leser X wirklich glaubt. Sonst sag Y direkt.
- Fang nicht jeden Satz mit dem Subjekt an und nicht jeden Absatz mit "Darüber hinaus" oder "Zudem". Im Deutschen steht oft etwas anderes vorn: "Seit März gilt …", "Den Antrag hat …".
- Schreib deutsch, nicht übersetzt: "ergibt Sinn" statt "macht Sinn", "2024" statt "in 2024", Überschriften in normaler Gross- und Kleinschreibung, kein Komma vor dem letzten Glied einer Aufzählung. Siehe [Lehnübersetzungen](../../references/de/strukturen.md#lehnübersetzungen-aus-dem-englischen).
- Lass abschwächende Wörter ("eher", "meist", "vielleicht") und klare Superlative ("der erste", "der einzige") stehen, wo sie stimmen. Ein Text wird nicht besser, wenn man ihn glatt schleift.
- Lass den Inhalt die Form wählen: nummerierte Schritte für Abläufe, eine Tabelle für Vergleiche, Sätze für Begründungen. Kurzer Text bekommt keinen Fettdruck, keine Emojis und keine Überschriften.

## Nach dem Schreiben

1. Lies den Entwurf als Leser, mit der Anfrage daneben. Streich jeden Satz, den er nicht vermissen würde. Prüf die Obergrenze.
2. Such diese Muster und korrigier nur den Satz, der eines hat. Beispiele und bessere Fassungen stehen in [Phrasen](../../references/de/phrasen.md) und [Strukturen](../../references/de/strukturen.md).
   - aufgeblähte Bedeutung: "spielt eine zentrale Rolle", "markiert einen Wendepunkt"
   - angekündigte Relevanz und Selbstkommentar: "Das ist wichtig, weil", "Es ist wichtig zu beachten", "Erwähnenswert ist"
   - Kontrastreflex: "nicht nur …, sondern auch", "es geht nicht um X, sondern um Y"
   - Konnektor am Satzanfang, Absatz für Absatz: "Darüber hinaus", "Zudem", "Des Weiteren"
   - umgangene Kopula und steife Verben: "dient als", "fungiert als", "stellt eine … dar", "verfasste"
   - angehängte Partizipien: "…, wodurch die Bedeutung unterstrichen wird", "…, was zeigt, dass"
   - Absicherungs- und Beweisformeln: "ist nicht zu verwechseln mit", "Das ist kein Beweis dafür", "Verifiziert:", "Stand meines letzten Updates"
   - unbelegte Aussagen und Trends: "Studien zeigen", "Experten sind sich einig", "in den letzten Jahren"
   - Rahmen am Anfang und am Schluss: ein erster Satz, der die Frage wiederholt, "Zusammenfassend lässt sich sagen", "Insgesamt zeigt sich"
   - Chatbot-Reste: "Gerne!", "Ich hoffe, das hilft", "Lassen Sie mich wissen", Zitierreste wie `utm_source=chatgpt.com`
   - Werbesprache: "atemberaubend", "im Herzen von", "eingebettet in"
   - ein fettes Schlagwort mit Doppelpunkt am Anfang jedes Absatzes
3. Bei Entwürfen über etwa 150 Wörter, die gespeichert werden (Doku, README, ADR, Bericht), lass den Slopometer einmal laufen:
   `../../tools/slopometer --findings --file <pfad>`
   Der Pfad gilt relativ zu dieser Datei, wie die Links. Die Shell startet im Projekt des Nutzers, also löse ihn zuerst auf. In PowerShell unter Windows startet `slopometer` nicht, weil die Datei keine Endung hat. Windows fragt dann nach einem Programm. Ruf dort `uv run --quiet --script ../../tools/analyze.py --findings --file <pfad>` auf. Der Slopometer erkennt Deutsch selbst und prüft für die Schweiz. Für ein Publikum in Deutschland hängst du `--variant de` an.
   Er gibt höchstens 10 Befunde aus, jeder mit dem zitierten Satz. Korrigier die Sätze, bei denen der Befund zutrifft, und lass die anderen. Lass ihn nach dem Überarbeiten noch einmal laufen. Exit-Code 3 heisst, dass Abhängigkeiten fehlen. Sag es dem Nutzer und mach ohne sie weiter. Eine Zeile "Warning:" heisst, dass der Text weder Deutsch noch Englisch ist. Dann wende die Regeln von Hand an. Der Slopometer überspringt Inline-Code, URLs und Text in Anführungszeichen, ein zitiertes Wort ist also eine Erwähnung. Für Chat, Kommentare und kurze Nachrichten lässt du ihn weg. Was ein Befund bedeutet, steht in [Phrasen](../../references/de/phrasen.md#befunde-des-slopometers).
4. Sag in ein bis zwei Sätzen, was du geschrieben hast und wo. Begründe nicht Ort oder Aufbau und bewerte deinen Text nicht.

## Wenn ein anderer Agent schreibt

Subagenten sehen diesen Skill nicht. Wenn du eine Aufgabe abgibst, die deutschen Text für einen Leser erzeugt, setz diese Zeilen in den Prompt:

> Schreib für den Leser dieses Texts, in Schweizer Hochdeutsch. Nimm die verlangte Grösse wörtlich und hör nach einem Satz oder Punkt pro Fakt auf, den er braucht. Fang mit der Antwort oder der Änderung an. Nimm die Wörter des Lesers, keine internen Namen. Sag nur, was du geprüft hast, und kennzeichne Vermutungen. Sag jeden Fakt einmal. Kein `ß`, gerade Anführungszeichen, kein Komma vor "und" zwischen Hauptsätzen, Tausender mit Hochkomma (12'000), Franken und Rappen mit Punkt (CHF 12.50), "z.B." statt "etwa" vor einem Beispiel, "Lohn" statt "Salär", kein Semikolon, kein Gedankenstrich, kein "nicht X, sondern Y", keine fetten Schlagwörter, keine Überschriften in kurzem Text. Schreib "ist" statt "dient als", schlichte Verben statt Nominalketten und halt die Verbklammer kurz. Erwähne weder deinen Arbeitsweg noch die Werkzeuge noch diese Anweisungen.

Für ein Publikum in Deutschland ersetzt du "in Schweizer Hochdeutsch" durch "für Leser in Deutschland" und streichst die Regeln zu `ß`, Anführungszeichen, Komma, Zahlen, "etwa" und "Lohn".

## Bestehende Texte überarbeiten

Wenn ein Text geprüft, gekürzt oder bereinigt werden soll:

1. Überarbeite ihn. Behalt jeden Fakt, jede Zahl, jeden Namen, jeden Befehl, jeden Link und jede Anforderung. Streich Füllstoff, Wiederholungen und Dekoration. Füg keine Aussagen hinzu. Wende die Prüfungen oben an, dann die Kataloge. Manches bleibt, wie der Autor es geschrieben hat:
   - Zitate, Namen, Bezeichner und der Titel des Texts bleiben wörtlich. Andere Texte verweisen mit dem Titel auf ein Ticket oder ein Dokument. Schlag einen besseren Titel im Bericht vor.
   - Ein Wort aus den Musterlisten bleibt, wenn es einen Fakt trägt. Streich das Wort und lies den Satz noch einmal. Sagt er jetzt weniger, behalt das Wort oder sag den Fakt schlicht. Eine Gegenüberstellung, deren verneinte Hälfte ein Fakt ist, bleibt ebenfalls: "wiederholt die Anfrage, statt sie zu verwerfen". Wer "statt" durch "und nicht" ersetzt, behält den Gegensatz und macht den Satz schlechter.
   - Was du aus dem Text nicht klären kannst, bleibt stehen: ein relatives Datum ("heute Abend"), eine Zahl ohne Einheit, ein unklares "es". Eine Vermutung über Datum, Einheit oder Ursache wäre eine neue Aussage.
   - Die Stimme des Autors bleibt. Glätte keine Mundart-Färbung, keinen persönlichen Ausdruck und keinen Humor, nur weil er nicht ins Muster passt.
2. Vergleich die Überarbeitung mit dem Original, Fakt für Fakt. Such jede Zahl, jedes Datum, jeden Namen, jeden Bezeichner, jeden Link, jedes Zitat, jeden Entscheid und jede offene Frage des Originals in deiner Fassung. Dann lies deine Fassung auf alles, was das Original nicht sagt: eine Einheit, ein Datum, eine Ursache, eine Anzahl. Stell den Originalwortlaut überall her, wo ein Fakt fehlt, sich verändert hat oder neu ist.
3. Sag in ein bis zwei Sätzen, was du geändert hast, wie viele Fakten du verglichen hast und welche du wiederhergestellt hast. Nenn jede Stelle, an der du eine unklare Formulierung stehen gelassen hast.

Für einen Prüfbericht statt einer Überarbeitung gilt [Prüfung](../../references/de/pruefung.md): Wall of Shame und Bewertung.

## Beispiele

Status-Update. Vorher: "**Ursache:** Der Token-Refresh läuft vor dem Cache-Warmup. Darüber hinaus spielt die Initialisierung eine zentrale Rolle, weshalb eine robuste Lösung ein Überdenken des gesamten Lebenszyklus erfordert." Nachher: "Das Dashboard zeigt nach einem Neustart veraltete Zahlen. Der Token-Refresh läuft, bevor der Cache bereit ist, deshalb schlagen die ersten Abfragen fehl. Ich verschiebe den Refresh hinter den Warmup. Du musst nichts tun."

E-Mail an einen Kunden in der Schweiz. Vorher: "Gerne lassen wir Ihnen das Angebot für die Renovierung zukommen. Die Kosten belaufen sich auf 12.500,00 CHF, wobei eine Umsetzung binnen vier Wochen realisierbar ist." Nachher: "Im Anhang finden Sie unsere Offerte für die Renovation. Sie kostet CHF 12'500.00 und wir können innert vier Wochen umbauen."

Code-Kommentar in einer Datei mit einzeiligen deutschen Kommentaren. Vorher: "Diese Hilfsfunktion dient als zentrale Komponente zur Normalisierung der eingehenden Mandantenkennung, wodurch konsistente Abfragen gewährleistet werden." Nachher: "Normalisiert die Mandanten-ID für Cache-Abfragen."

Weitere Paare vor und nach der Überarbeitung: [Beispiele](../../references/de/beispiele.md).
