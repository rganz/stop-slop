# Phrasen

Lies diese Datei, wenn du einen deutschen Text gründlich prüfst oder wissen willst, was ein Befund des Slopometers bedeutet. Die Muster sind keine Verbotsliste. Ein Treffer heisst nur, dass du den Satz noch einmal ansiehst. Wer nur das Wort tauscht und die Funktion behält, hat nichts gewonnen.

Grundlage sind der Musterkatalog von LOGINs vermenschlichen 1.3.0 (MIT, siehe [Lizenzen](lizenzen.md)), die Wikipedia-Seiten "Anzeichen für KI-generierte Inhalte" und "Signs of AI writing" (geprüft am 30. November 2026) sowie die Regeln des Nutzers für Schweizer Texte.

## Muster nach Funktion

Die Namen in der ersten Spalte sind die Namen der Befunde im Slopometer.

| Funktion | Beispiele | Besser |
|---|---|---|
| Bedeutung aufgebläht | "spielt eine bedeutende Rolle", "steht als Zeugnis für", "markiert einen Wendepunkt", "Schlüsselmoment", "festigt seinen Ruf", "unterstreicht die Bedeutung" | sagen, was geschah |
| Relevanz angekündigt | "Das ist wichtig, weil …", "Warum X zählt", "X ist mehr als nur ein …", "Mit Blick nach vorn …", "fügt eine weitere Ebene hinzu", "statt einfach nur" | den Grund ohne Ankündigung nennen |
| Werbesprache | "reiches kulturelles Erbe", "eingebettet in", "im Herzen von", "atemberaubend", "unbedingt besuchen", "pulsierend" | neutral beschreiben |
| Helferton | "hilft Ihnen dabei", "macht es leichter", "ermöglicht es Ihnen" | sagen, was passiert |
| Vage Verbindung | "im Zusammenhang mit", "wird mit … in Verbindung gebracht", "ist mit … verbunden" | die Beziehung benennen |
| Debattenrahmung | "löste eine breite Debatte aus", "beteiligte sich an öffentlichen Diskussionen über", "Diese Unterscheidung ist wichtig" | sagen, wer was vertreten hat, oder streichen |
| Bekanntheit behauptet | "fand Beachtung in der Fachpresse", "unterhält eine aktive Präsenz in sozialen Medien" | das Ereignis nennen und belegen |
| Identifikation über Eigenangaben | "Laut seiner Website ist er …", "wird im Register als … geführt" | die Aussage machen, die Quelle als Beleg setzen |
| Selbstkommentar | "Es ist wichtig zu beachten", "Erwähnenswert ist", "Es sei darauf hingewiesen", "Keine Diskussion wäre vollständig ohne" | streichen |
| Schlussformel | "Insgesamt zeigt sich", "Zusammenfassend lässt sich sagen", "Abschliessend lässt sich", "Alles in allem" | streichen oder an den Anfang stellen |
| Absicherungsformel | "ist als … zu verstehen, nicht als …", "belegt für sich genommen nicht", "ist nicht zu verwechseln mit", "nicht umfassend dokumentiert", "basierend auf verfügbaren Informationen" | sagen, was geprüft ist und was offen ist |
| Chatbot-Floskel | "Gerne!", "Natürlich!", "Gute Frage!", "Du hast völlig recht!", "Ich hoffe, das hilft", "Lassen Sie mich wissen", "Gibt es noch etwas", "Hier ist eine detailliertere Aufschlüsselung" | streichen |

Viele Chatbot-Floskeln sind wörtliche Übersetzungen englischer Formeln. In einer Antwort, die ein Mensch an einen Kunden schreibt, ist "Gerne" am Satzanfang normal ("Gerne schicken wir Ihnen …"). Das Muster ist das alleinstehende "Gerne!" vor dem eigentlichen Text.

## Beweis- und Statusvokabular

Sprachmodelle versehen Sätze mit Gerichtsvokabular. In Antworten und Berichten klingt es nach Verhör. Was ungeprüft ist, sagst du trotzdem, aber einmal, an der Stelle, um die es geht, in Alltagssprache.

| Statt | Besser |
|---|---|
| "Die Feststellung ist kein Beweis dafür, dass der Server ausfällt." | "Langsame Antworten können auch am Netz liegen. Ob der Server hängt, zeigt erst das Log." |
| "Das liefert noch keinen Beweis." | "Das reicht noch nicht. Es fehlt …" |
| "Das ist eine Behauptung, die noch nicht überprüft wurde." | "Das sagt der Hersteller. Nachgemessen hat es niemand." |
| "Das ist eine Annahme, kein Messwert." | "Die Zahl ist geschätzt." |
| "Der Beweis:" | gleich die Ausgabe zeigen |
| "Verifiziert: … Nicht verifiziert: …" | "Getestet habe ich …, nicht getestet …" als ein Satz |

## Schlichte Verben

KI-Deutsch greift zur gehobenen Variante. Nimm das Wort, das ein Mensch im Gespräch sagt.

| Steif | Schlicht |
|---|---|
| verfasste | schrieb |
| verstarb | starb |
| siedelte über | zog um |
| bediente sich | nutzte |
| erachtete als | hielt für |
| leistete Unterstützung | half |
| nahm eine Prüfung vor | prüfte |
| gelangte zur Auszahlung | wurde ausbezahlt |
| tätigte einen Kauf | kaufte |
| verfügt über | hat |
| stellt eine Herausforderung dar | ist schwierig |
| dient als, fungiert als | ist |

## Modewörter

"eintauchen", "beleuchten", "facettenreich", "nahtlos", "robust", "ganzheitlich", "spannend" als Füllwort, "Landschaft" als Bild ("die digitale Landschaft"), "entscheidend" und "zentral" als Dauerbetonung. Für deutsche Texte gibt es keine belegte Liste wie die englischen Wortlisten von Kobak. Ein einzelnes Wort sagt wenig. Erst die Häufung leerer Betonung stört.

## Platzhalter und Chatbot-Artefakte

Diese Reste haben nur eine Bedeutung. Der Slopometer meldet sie ohne Kalibrierung als Befund `Platzhalter` oder `Chatbot-Artefakt`.

- Platzhalter: "[Name einfügen]", "[Datum]", "TT.MM.JJJJ", "2025-XX-XX", "hier Details ergänzen". Füll sie aus oder frag nach dem Wert.
- Chatbot-Artefakte: `utm_source=chatgpt.com`, `utm_source=copilot.com`, `referrer=grok.com`, `oaicite`, `:contentReference`, `turn0search0`, `[cite: 1]`, `[web:1]`, `【85†L261-269】`, `:::writing{`. Entfern sie ganz. Ein utm-Anhang zeigt nur, dass ein Chatbot die Quelle gefunden hat. Prüf, ob der Link zum genannten Inhalt führt.

## Varianten

Diese Regeln gelten für die Variante `ch`, also für Leser in der Schweiz. Für Leser in Deutschland (`de`) fallen sie weg. "Hausregel" heisst, dass die Regel über den Schweizer Standard hinausgeht, weil der Nutzer es so will.

### Rechtschreibung

- Kein `ß`, immer "ss", auch nach langem Vokal und in Namen: Strasse, gross, Grüsse, Mass. Code, Pfade, Feldnamen, URLs und wörtlich zitierte Fehlermeldungen bleiben. Befund `Eszett`.
- Gerade Anführungszeichen "so", im Zitat 'so'. Keine Guillemets, keine deutschen und keine typografischen englischen Zeichen. Befund `Anführungszeichen`. (Hausregel)
- Umlaute am Anfang von Schweizer Ortsnamen als Ae, Oe, Ue: Oerlikon, Uetliberg. Bei gewöhnlichen Wörtern nicht: "Öl", nicht "Oel".
- Französische Lehnwörter behalten ihre Schreibung: Glace, Coiffeur, Billett.
- Ableitungen auf -er schreibst du mit dem Nomen zusammen: Genfersee, Baslerstrasse.

### Komma vor "und" und "oder"

Verbindet "und" oder "oder" zwei Hauptsätze, Aufzählungsglieder oder gleichrangige Nebensätze, steht davor kein Komma. Das amtliche Regelwerk stellt dieses Komma frei. KI-Texte setzen es oft, für Schweizer Leser wirkt es wie ein Fehler. (Hausregel)

- "Der Server startet neu und die Daten bleiben erhalten."
- "Backend, Frontend und Datenbank", kein Komma vor dem letzten Glied.
- "weil der Build läuft und die Tests grün sind"

Das Komma bleibt, wenn es einen Nebensatz, eine Infinitivgruppe oder einen Einschub schliesst: "Er sagt, dass der Test grün ist, und schliesst das Ticket." Es bleibt auch vor "und zwar". Liest sich ein Satz ohne Komma zuerst falsch, mach zwei Sätze daraus.

### Zahlen und Geldbeträge

- Tausender mit Hochkomma: 8'419'550, 12'000 Franken. Befund `Tausendertrennzeichen`.
- Franken und Rappen mit Punkt: CHF 12.50, Fr. 1'250.80. Befund `Geldbetrag`.
- Andere Dezimalzahlen meist mit Komma: 3,5 Prozent. Bleib innerhalb eines Texts bei einer Form.

### Wortschatz

Nimm das Schweizer Wort, wenn es in der Schweiz die übliche Standardform ist. Streu keine Helvetismen ein, nur damit der Text schweizerisch klingt. Mundartliche Wörter (Znüni, Büez, Töff) gehören nicht in formelle Texte.

- "Lohn", nie "Salär", auch in Zusammensetzungen: Lohndaten, Lohnabrechnung. Technische Namen wie `lobos4_salary` bleiben. Befund `Salär`. (Hausregel)
- Ein Beispiel leitest du mit "z.B." oder "zum Beispiel" ein, nie mit "etwa". "etwa 20 Personen" im Sinn von "ungefähr" bleibt. Befund `etwa als Beispiel`. (Hausregel)
- Wörter aus Deutschland, für die es eine übliche Schweizer Form gibt, meldet der Slopometer als `Wort aus Deutschland` mit der Schweizer Form. Teile von Namen ("Rudolf-Virchow-Krankenhaus") und deutsche Fachbegriffe in einem Text über Deutschland bleiben.

| Deutschland | Schweiz |
|---|---|
| Entscheidung (Beschluss) | Entscheid |
| Beschreibung | Beschrieb |
| Unterbrechung | Unterbruch |
| Renovierung, Reservierung, Nominierung | Renovation, Reservation, Nomination |
| etwaig | allfällig |
| bisher, bis jetzt | bis anhin |
| binnen, innerhalb | innert |
| zuvor | vorgängig |
| bis einschliesslich | bis und mit |
| Anfang des Jahres | anfangs Jahr |
| Angebot (kommerziell) | Offerte |
| offener Punkt | Pendenz |
| Tagesordnung, Tagesordnungspunkt | Traktandenliste, Traktandum |
| in die Wege leiten | aufgleisen |
| in Rechnung stellen | verrechnen |
| Anlage (zu Brief oder E-Mail) | Beilage |
| Bereitschaftsdienst | Pikettdienst |
| Obergrenze, Limit | Limite |
| Einzelhandel | Detailhandel |
| Tarifvertrag | Gesamtarbeitsvertrag (GAV) |
| Urlaub | Ferien |
| Gehalt | Lohn |
| Leerzeichen | Leerschlag |
| rasch, zügig | speditiv |
| eindrucksvoll | eindrücklich |
| recyceln | rezyklieren |
| letztendlich | schlussendlich |
| Personalausweis | Identitätskarte |
| Führerschein | Führerausweis |
| parken, grillen | parkieren, grillieren |
| Fahrrad | Velo |
| Krankenhaus | Spital |
| Bürgersteig | Trottoir |
| Bahnsteig, Fahrkarte | Perron, Billett |
| Hausmeister | Hauswart |
| Sahne | Rahm |
| Tüte | Sack |

Wörter mit anderer Bedeutung: "Kollege" heisst auch Freund, "Aktion" ist ein Sonderangebot. "Tschüss" und "Ciao" passen nicht in eine Mail, in der man sich siezt. Die Wortliste nach Sachgebiet steht in [Helvetismen](helvetismen.md).

### Grammatik

- Genus: das E-Mail, das SMS, das Tram, der Drittel, die Limite, die Offerte, der Gateway (Hausregel).
- Plural: Konti, Pärke, Departemente.
- "dank" und "trotz" mit Dativ: dank seinen Kenntnissen. "wegen" bleibt beim Genitiv.
- "an" bei Veranstaltungen und Medien: an der Versammlung, am Radio.
- Fugen-s: Zugsverkehr, aber Bahnhofordnung.
- "welche" als Relativpronomen ist normal.

## Befunde des Slopometers

Der Slopometer meldet deutsche Befunde mit dem Namen der Prüfung, dem gefundenen Wort und einem Rat. Eine Prüfung ist entweder exakt (sie meldet ohne Kalibrierung), kalibriert (mindestens 2 von 3 Treffern im Korpus waren echt) oder noch eine Kennzahl unter `german_lookups`, die keinen Befund erzeugt.

| Befund | Art | Was tun |
|---|---|---|
| Eszett | exakt, nur `ch` | "ss" schreiben |
| Anführungszeichen | exakt, nur `ch` | gerade Anführungszeichen setzen |
| Tausendertrennzeichen | exakt, nur `ch` | Hochkomma statt Punkt |
| Geldbetrag | exakt, nur `ch` | Punkt zwischen Franken und Rappen |
| Platzhalter | exakt | ausfüllen |
| Chatbot-Artefakt | exakt | entfernen |
| Konnektor am Satzanfang | kalibriert, 188 von 199 | streichen oder den Zusammenhang nennen ("deshalb", "trotzdem", "danach") |
| etwa als Beispiel | kalibriert, 35 von 36, nur `ch` | "z.B." schreiben |
| Wort aus Deutschland | kalibriert, 88 von 105, nur `ch` | die Schweizer Form nehmen, ausser es ist ein Name |
| Fetter Feldname | Dokumentprüfung | den Satz ohne Feldnamen schreiben |
| Wiederholt Satz | Dokumentprüfung | einmal sagen genügt |
| Kontrastreflex, Kopula umgangen, Bedeutung aufgebläht, Relevanz angekündigt, Werbesprache, Helferton, Debattenrahmung, Bekanntheit behauptet, Selbstkommentar, Schlussformel, Absicherungsformel, Chatbot-Floskel, Salär | Kennzahl | von Hand prüfen, siehe oben |

Ein Befund heisst, dass du den Satz ansiehst. Trägt das Wort einen Fakt, bleibt es. Ein Konnektor, der einen Gegensatz oder eine Bedingung trägt, bleibt auch.
