# Gesamtprüfung M³GIM, 29. Dezember 2026

Geprüft wurde der Stand `main` bei `0ad766f` mit dem Datenstand vom 12. Dezember 2026. Fünf LLM-Agenten haben je einen Bereich gelesen und ausgezählt, ein sechster ohne Kenntnis ihrer Notizen hat die schweren Befunde gegengeprüft, und die leitende Session hat Fundstellen selbst aufgeschlagen. Programme liefen nur in Kopien außerhalb des Repositorys. Kein Mensch hat die Befunde bisher fachlich geprüft, und kein Original wurde eingesehen. Korrekturen an Quelldaten sind deshalb Vorschläge für das Erschließungsteam.

Zeilennummern zählen die Kopfzeile mit. „Neu“ heißt, dass eine Suche in Übergabeliste, Reconciliation-Register, Journal, Plan, Spezifikation und `data.md` nichts ergab. „Bekannt“ nennt die Stelle. Der Zusatz „Agentenbefund“ steht bei Punkten, die nur der jeweilige Bereichsprüfer gesehen hat.

Kennbuchstaben: D Fehler in den erfassten Daten (Erschließungsteam der Kunstuniversität Graz), C Fehler in Pipeline und Werkzeugen, O Fehler in der Oberfläche, Q Tests, W Wissensdokumente und Webtexte, R Redundanzen, V Verbesserungen.

## Nachtrag zum Stand der Behebung

Die Abschnitte unten beschreiben den geprüften Stand und bleiben unverändert. Mit `461b0e9` sind behoben: C2, C3, C4, C6, C7, aus C5 der Komponist `Q254` und aus C10 die Zählung und die Kodierung. Offen bleiben C1, C9 und das Geburtsjahr von Sophokles, weil sie Skripte mit einer Mailadresse betreffen, und C8, das eine Entscheidung über das Datenmodell braucht. Die Daten sind neu erzeugt. Schubert, Bruckner und Kmett haben ihre geprüften Angaben zurück. Richard Holm hat sie verloren, weil er zweimal im Index steht (D8).

In der Oberfläche sind mit `8871122` behoben: O1 bis O5, O9, O10 und der Kontrast aus O13. Beim Durchspielen der Aufgaben fiel zusätzlich auf, dass die Zeitverteilung die Jahre an den Balkenrändern beschriftete und das Maximum dadurch ein Jahr zu spät gelesen wurde. Das ist mit `e0b2bb3` berichtigt.

Die Testlücken Q1, Q2 und Q4 bis Q8 sind mit `724776e` und `25abbe1` geschlossen. Für Q3 gibt es mit `scripts/check-before-push.py` einen Befehl vor dem Push. Offen sind die Beschreibung dazu in README und testing.md sowie die Regeln in CLAUDE.md, das CHANGELOG und der Eintrag im Journal, die auf eine Entscheidung warten.

## Was zuverlässig funktioniert

- Ein neuer Lauf der Pipeline ergibt bis auf den Zeitstempel dieselbe Datei wie die ausgelieferte. `data/output/m3gim.jsonld` und `docs/data/m3gim.jsonld` sind bytegleich.
- 5314 von 5715 Verknüpfungszeilen mit Inhalt kommen an. Typ, Wert, Rolle und Anmerkung stimmen wörtlich, jede geprüfte Angabe hängt am richtigen Dokument.
- Im Datensatz gibt es keine nicht definierten Begriffe, keine Verweise ins Leere und keine Wikidata-Kennung ohne Freigabe.
- Alle Ansichten laufen ohne Fehlermeldung und ohne Zugriff auf fremde Server. Die nachgezählten Summen in Bestand, Registern, Dashboard und Netzwerk stimmen, mit den Ausnahmen O1 und O2.
- 678 interne Verweise in den Dokumenten und 148 auf den Webseiten sind erreichbar.

## Die Grenze, an der die Forschungsfragen hängen

**G1. Die Anwendung nutzt keine Auftritte, obwohl einige Verträge sie schon verbunden erfassen. Schwere hoch, die Modelllücke ist bekannt (E-125, `data.md`), die Auszählung ist neu.**
Die Spalte `datenpunkt_id` (in Box 6 bis 8 `data_id`), die zusammengehörige Zeilen verbindet, ist in 151 von 5715 Zeilen gefüllt. In vier Verträgen verbindet sie Werk, Partie und Termine, in drei davon auch die Gage:
- NIM_022/1_1, Bayreuth 1952, drei Werke mit 14 Terminen (Box_2 5–31)
- NIM_023/1_1, Bayreuth 1953, vier Werke mit 11 Terminen (Box_2 50–81)
- NIM_023/2, Rheingold und Walküre 1953 mit je einem Termin (Box_2 93–100)
- NIM_023/11, Tristan in Lausanne 1953, zwei Termine (Box_2 201–210)

Das sind zehn Gruppen mit 29 vereinbarten Terminen. Ein eigener Aufführungsort fehlt in allen. In den Bayreuther Verträgen steht der Veranstalter in der übergeordneten Gruppe. NIM_022/3 (Neapel) nennt Ort, Spielzeit, Werke, Partien und Gagen, aber keine einzelnen Tage. Ein Vertrag belegt eine Vereinbarung, ob der Auftritt stattfand, muss eine andere Quelle zeigen.
Folge: Pipeline und Anwendung bewahren die Kennungen, zeigen Werk, Partie und Termin aber nur nebeneinander. FF1, FF3 und FF4 lassen sich deshalb in der Oberfläche nicht verbunden beantworten, für diese Verträge in der Tabelle aber schon.
Vorschlag: mit den vier Verträgen beginnen, weil dafür keine neue Erfassung nötig ist. Danach elf Dokumente binden, die genau einen Aufführungsort, ein Aufführungsdatum und mindestens ein Werk nennen: NIM_011/16, NIM_023/5 und /6, NIM_073/33_1_3, NIM_135/2_25, /13_28 und /14_28, NIM_137/1 und /15_1, NIM_139/104, NIM_142/22_18. Das Erschließungsteam bestätigt jede Bindung.
In der ersten Fassung dieses Berichts stand, es lasse sich kein vollständiger Auftritt bilden. Diese Zählung verlangte genau ein Datum und einen eigenen Ort je Gruppe und übersah dadurch die Verträge.

## D. Fehler in den erfassten Daten

### Schwere hoch

**D1. 271 Besetzungszeilen zu Bayreuth 1953 erreichen kein Dokument.** Verlust bekannt (Journal, M12 handoff), in der Übergabeliste fehlend.
Stelle: `Box_5.csv` Zeilen 441–711, NIM_137 mit den Folios 7_1 (2), 7_29 (55), 8_1 (4), 8_30 (60), 9_1 (4), 9_27 (38), 10_1 (4), 10_27 (56), 11_1 (5) und 11_21 (43). Die Objekttabelle führt nur die Hefte 7 bis 11 (Zeilen 720–724).
Dazu kommen 114 Zeilen auf Folio 11_62 (bekannt, Übergabeliste), 14 auf NIM_168, eine auf NIM_005 Folio `1-29` und eine leere Typzeile in Box 3, zusammen 401. Das Journal zählt 400 unaufgelöste Ziele, weil die Zeile in Box 3 ein gültiges Ziel hat.
Folge: Die Besetzungen der Bayreuther Programmhefte von 1953 fehlen in allen Ansichten.
Vorschlag: am Material klären, ob die Folios eigene Objektzeilen brauchen oder die Verknüpfungen auf die Hefte zeigen sollen, und den Punkt in die Übergabeliste aufnehmen.

**D2. Elf Kennungen im Personenindex stehen für mehrere Einträge.** Neu.
Stelle: `M3GIM-Personenindex.xlsx`, Spalte `m3gim_id`. P286 Krauss (173), Zadek (435). P287 Hartmann (112), Zimmermann (436). P288 Della Casa (54), Zeile ohne Namen (438). P289 Chenier (47), Kmett (167), Röthlisberger (302). P290 Böhme (32), Holm (126), List (198). P291 Günter (103), Krayenbühl (175), Stich-Randall (351). P292 Klebe (160), Moralt (241). P293 Böhm (30), Bruckner (39), Kuen (181). P294 Haydn (114), Köth (171), Kupferberg (187). P295 „Cesare, curzi“ (46), Mendelssohn (229), Schubert (325). P296 Heger (116), Pergolesi (261). Im Werkindex steht W53 zweimal (Zeilen 64 und 69).
Folge: Die Pipeline behandelt gleiche Kennungen als dieselbe Person und behält nur den ersten Namen. Die geprüften Wikidata-Kennungen von Bruckner, Schubert und Kmett gehen verloren, bei Krauss, Heger und Haydn auch die Indexanmerkung. „Lied von der Erde“ bleibt ohne Komponist.
Vorschlag: eigene Kennungen vergeben. Die fehlende Warnung ist C2.

**D3. Vier Dokumente haben das Datum der Zeile darüber.** Neu. Das Archivverzeichnis hat im Datumsfeld denselben Fehler, nennt den richtigen Tag aber im Titel oder in der Beschreibung.
Stelle: `M3GIM-Objekte.csv`, Spalte `entstehungsdatum`.
- Zeile 306, NIM_050 „Salzburg 1956“: 1949/1965, laut Archivverzeichnis 27.07.1956
- Zeile 320, NIM_064: 1953-11-14, der Titel nennt einen Abend am 21.02.1961
- Zeile 395, NIM_092: 1989/1998, der Titel nennt den 06.05.1999
- Zeile 434, NIM_131: 1999-06-01, der Titel nennt den 12./13.08.2000
Dasselbe Muster ohne Gegenbeleg zeigen Zeile 407 (NIM_104) und 435 (NIM_132).
Folge: Die Datierungen in der Objekttabelle sind falsch. Weitere übernommene Fehler sind wahrscheinlich, weil das Muster mehrfach vorkommt.

**D4. Ein Heft hat eine andere Signatur als seine Seiten.** Neu.
Stelle: Zeile 673, „Das Musikleben“, Mai 1952, NIM_135 Folio 100. Die 36 Seiten in den Zeilen 674–709 haben NIM_136, das Archivverzeichnis nennt das Heft ebenfalls bei NIM_136.

**D5. Zwanzig Zeilen haben kein Folio und hängen am ganzen Konvolut.** Neu.
Stelle: `Box_5.csv` 359–376 (Besetzung zu Tristan 1953, vermutlich Folio 13), 344 (Hindemith, vermutlich Folio 1), `Box_1.csv` 644 (Basel).
Folge: Folio 13 zeigt nur Richard Wagner, die Besetzung steht beim Konvolut.

**D6. Daten in Verknüpfung und Objekttabelle widersprechen sich.** Neu, bei Box_1 122 ist das Jahr bekannt.
- Box_1 203 hat 1964-01-08, Objektzeile 50 hat 1954-01-08, die Premiere in Box_1 206 war am 1954-01-07
- Box_2 254 hat 1963-08-29, Objektzeile 220 hat 1962-08-29
- Box_2 346/347 und 355/356 vertauschen Aufführung und Generalprobe am 21. und 22. Juni 1958
- zu prüfen: Box_1 122 gegen Objektzeile 46, Box_1 408 gegen 56, Box_1 436 (Premiere „1956-11“ in einer Besprechung vom 1. Mai 1956), Box_2 382 gegen 233, Box_5 395 gegen 769, Box_5 352 gegen 432 (Beethovens Neunte am 12. und am 11. August 1953)

**D7. Der Name der Nachlassbildnerin ist viermal verschrieben.** In der Übergabeliste fehlend.
Stelle: Box_1 3428 `Malnaiuk`, Box_1 3451 `Maklaniuk`, Box_2 199 `Malaiuk`, Box_6 8 `Malniuk`.
Folge: Vier Aussagen fehlen bei ihr, die Netzwerkansicht führt vier zusätzliche Personen nicht als dieselbe.

### Schwere mittel

**D8. 27 Personen stehen doppelt oder dreifach im Index.** Malaniuk (217/218) und Zimmermann (436/437) bekannt, die übrigen neu.
Stelle: Zeilen 8/9, 31/32, 63/64, 74–76, 77–79, 115/116, 122/123, 125/126, 132–134, 154/155, 182/183, 199–201, 217/218, 240/241, 247/248, 255/256, 270/271, 272–274, 335/336, 352/353, 371/372, 381/382, 389/390, 397/398, 405–407, 428/429, 436/437.
Folge: Bei gleichlautenden Namen ordnet die Pipeline nach E-152 und E-301 absichtlich nichts zu. Dadurch fehlen Malaniuk selbst sowie Appia, Böhme, Orff und Uhde ihre geprüften Kennungen.
Vorschlag: Zeilen zusammenführen, die Zeile mit Kennung behalten.

**D9. Titel und Datum widersprechen sich.** Neu. Objektzeilen 128 (Titel 13.03.1957, Datum 1958), 210 (Titel 18.11.1954, Datum 14.05.1954, Box_1 3461 hat ebenfalls Mai) und 313 (Titel 21.III.61, Zeile 320 nennt den 21.02.1961). Zeile 247 datiert einen Vertrag auf den 12.12.1952, nach Angabe des Prüfers für Auftritte im März und April 1952.

**D10. Konvolute schließen die Daten ihrer eigenen Seiten aus.** Neu. Zeile 215 (NIM_016, 1951, alle Briefe stammen aus 1956 bis 1962), 285 (NIM_043, Juni 1959, Seite 286 von 1952), 242 (NIM_022, 1952, Seite 246 von 1968), 106 (NIM_006, ab 1978, Seite 109 von 1976), 329 (NIM_073, 1956/57, 17 Seiten von 1952/53), 312 (NIM_056).

**D11. Zwei Briefe sind doppelt und verschieden erfasst.** Neu. NIM_016/1 in Box_2 215–222 und Box_7 3–11, NIM_016/2 in Box_2 223–231 und Box_7 12–31. Empfänger, Verfasser und Datum weichen ab, etwa Bayrische Staatsoper (Box_2 222) gegen Bayerischer Rundfunk (Box_7 6). In Box_7 29–31 stehen die Banken des Briefkopfs als Veranstalter.

**D12. Falsche Rollen.** Sophokles bekannt, sonst neu. Box_5 253 Karajan, 345 Richard Wagner und 360 Wieland Wagner als Sänger, Box_1 3213 Sophokles mit „Aufführung“, Box_1 3012 ein Ereignis als Veranstalter. Zu prüfen Box_1 830, Box_4 213/214, Box_6 327, 332, 345, 350.

**D13. Besetzung des Rheingold am 25. Juli 1953.** Für die Migrationsvorlage bekannt (`bayreuth-1953-source-analysis.md`), für die heutigen Zeilen neu. Box_5 470 und 486 nennen Erna Schlüter als Woglinde, 495 Eisenmenger, 490 Gertrud Wagner als Regisseurin. Die dokumentierte Scanprüfung liest Erika Zimmermann, Eisenschmidt und Regieassistenz.

**D14. Falscher Typ.** Teils bekannt. Zwanzig Dokumentgattungen als Person in Box_1 1040–1157, Beethoven unter `datum, werk` (Box_5 61, 154), `New York` als Institution (Box_5 860), Elgar als Partie (Box_1 2098), Sekretariatskürzel als Person (Box_7 28), Radiosendung als Werk (Box_7 19), Personen ohne Namen (Box_1 623, 2965).

**D15. Schreibweisen teilen eine Person oder ein Werk auf.** Überwiegend neu, rund 50 Personenzellen.
- Box_1 43, 75, 95, 117, 153, 165, 339, 425, 426, 429, 448, 514, 613, 2637, 2729, 3023, 3106, 3161, 3210
- Box_4 109, 132, 304
- Box_5 249, 333, 346, 386, 434, 437, 440, 485, 546, 547, 550, 616, 643, 738, 745, 1280, 1293, 1326, 1327, 1330, 1336, 1340, 1343
- Box_6 111, 232, 235, 264, 285, 298, 308, 349, 357, 377
- Werke Box_1 284, 607, Box_4 117 `Lohegerin`, Box_5 273, 405 `Parisfal`, 664 `Trsitan`
- Index gegen Verknüpfungen: Personenindex 25, 59, 160, 305, 459
Die Vorschläge je Zelle entstehen aus dem Vergleich mit den Nachbarzeilen. Bei Namen mit `sic!` gilt der Wortlaut der Quelle.

**D16. Einzelne Zeilen der Indizes.** Überwiegend neu.
- Werkindex 73 hat als Komponist `Requiem`, 15, 80 und 108 haben keinen Komponisten, 135–139 keinen Titel, 64, 69 und 70 führen dasselbe Werk in drei Zeilen
- Personenindex 308 heißt „Sängerin“, 438 hat keinen Namen, 203 hat `K` als Wikidata-Kennung, 170 führt die Königin von Belgien (69) als Sängerin
- Organisationsindex 74 verlegt die Stuttgarter Nachrichten nach Neapel, 108 hat nur den Ort Graz
- Ortsindex 27 und 28 führen Stuttgart zweimal

**D17. Ungültige Daten.** Box_1 2650 `1965-02-29`, Box_6 40–42 `1956-5-13`, `-12`, `-11` fehlen in der Übergabeliste und stehen im Validierungsbericht. 29 Objektzeilen (77–105) schreiben „ohne Datum“, die Anleitung verlangt ein leeres Feld.

**D18. Zeilen ohne Inhalt und Lücken in der Objekttabelle.** Überwiegend neu. Leer sind 235, 236, 273–275, 299, 713, 770–772 und 976. Nur die Signatur haben 712, 714, 718 und 719. Folios fehlen in NIM_135, NIM_136, NIM_137 und NIM_142 (Agentenbefund).

**D19. Bearbeitungsstand.** Vokabular bekannt, Liste neu. 22 verschiedene Schreibungen, 513 leere Felder. Die Zeilen 31, 32 und 38 gelten als zurückgestellt und haben trotzdem Verknüpfungen.

**D20. Sieben Beträge ohne Währung.** Neu. Box_1 3280, 3281, 3283, 3284, 3288, 3402, 3403. Nach E-301 bleibt das Feld offen, wenn die Quelle nichts sagt.

### Schwere niedrig

**D21.** Tippfehler in rund 30 Objekttiteln, etwa Zeilen 113, 144, 145, 199, 202, 248, 260, 262, 263, 287, 359, 575–584, 624–627, 683–687, 1009 (Agentenbefund).
**D22.** Objektzeile 1019 hat als Umfang `1 days 06:00:00`, ein Umwandlungsrest. Leerzeichen am Ende stehen in 31 Namen und 31 Titeln (Agentenbefund).
**D23.** 321 Gruppen wortgleicher Verknüpfungszeilen, meist berechtigte Wiederholungen. Zu prüfen Box_1 691/692, 767/770, 3528/3529, Box_4 10/20, 16/28, 121/122, 151/152, Box_5 507–509 gegen 552–554, 644/646, 852/854, 1376/1378 (Agentenbefund).
**D24.** Indexeinträge ohne wortgleiche Verwendung sind 27 Personen, 20 Institutionen, 2 Orte und 23 Werke (Agentenbefund). Das ist nicht in jedem Fall ein Fehler.

## C. Fehler in Pipeline und Werkzeugen

**C1. Ein neuer Wikidata-Abgleich kann geprüfte Zuordnungen überschreiben. Schwere hoch, neu.**
Stelle: `scripts/reconcile.py`, `load_previous_results` ab Zeile 513. Der Zwischenspeicher unterscheidet Einträge nur nach Typ und Name, der letzte gewinnt. Die Ergebnisdatei enthält Stabat mater einmal für Pergolesi (Q643347) und einmal für Rossini (Q778788), beide freigegeben.
Folge: Der Bereichsprüfer hat mit abgeschalteter Suche gezeigt, dass Pergolesis Werk beim nächsten Lauf Rossinis Kennung erhält und Verdis freigegebene Kennung auf die übrigen Requiem-Zeilen übergeht. Die ausgelieferten Daten sind richtig. Die unabhängige Gegenprüfung war hier nicht möglich, weil eine Datenschutzsperre das Skript nicht öffnen ließ.
Vorschlag: Komponist oder Indexkennung in den Schlüssel aufnehmen, einen Test ergänzen und das Skript bis dahin nicht ausführen.

**C2. Gleiche Kennung mit verschiedenen Namen wird beim Umwandeln still zusammengelegt. Schwere hoch, neu.** `scripts/transform.py:583`, `build_index_lookup`. `validate.py` warnt zwar (W013), nennt aber keine Zeilen und nicht alle Namen. Vorschlag: abbrechen oder eine Meldung mit allen Namen und Zeilen ausgeben. Betrifft D2.

**C3. Freigegebene Zuordnungen verschwinden ohne Meldung. Mittel, neu.** Ist ein Name im Index mehrdeutig (D8), fällt die Freigabe weg, das Protokoll zählt sie trotzdem mit. Vorschlag: nicht angewandte Freigaben auflisten.

**C4. Der Grund „keine Erwähnung Malaniuks“ geht verloren. Mittel, neu.** `scripts/_common.py:328`, `extract_bearbeitungsnotiz` liest nur Text in Klammern, in 266 Objektzeilen steht der Grund nach einem Komma. Auch drei Vermerke „Duplikat“ fallen weg.
Folge: „Geprüft und ohne Bezug“ sieht aus wie „noch nicht bearbeitet“. Für eine Aussage über den Nachlass ist das ein großer Unterschied.

**C5. Falsche Angaben aus Wikidata. Mittel.**
- `wdComposer` lautet bei zehn Nennungen `Q254` statt Mozart. Sichtbar ist das nur im Hinweistext, der erfasste Komponist stimmt. Neu.
- Sophokles erscheint mit 0496–0406, weil das Minuszeichen für „vor Christus“ entfernt wird. Neu.
- Runde Erscheinungsjahre wie 1850 stehen bei 17 Werken. Bekannt als AF-11. Bei elf davon liegt das Jahr vor der Uraufführung und lässt sich ohne Netz bereinigen (Agentenbefund).
- Das Stadttheater Zürich hat das Gründungsjahr 1965 des Opernhauses. Identitätsfrage bekannt, Wirkung neu (Agentenbefund).

**C6. Die Prüfberichte melden falsche Fehler. Mittel, neu.** 466 von 1164 Fehlern in `validate.py` betreffen Werte, welche die Pipeline annimmt, 433 davon bildet sie im Modell ab, 33 bewahrt sie als neutrale Aussage. Vorschlag: Wertelisten aus einer gemeinsamen Quelle lesen.

**C7. Vier Werkzeuge liefern nichts oder das Falsche. Mittel, neu.**
- `audit-data.py:408` liest eine Spalte `datum`, die es nicht gibt, und meldet immer „Alle konform“
- `propose-links.py` bricht ohne Zusatz `--alle` ab, weil eine frühere Arbeitsmappe fehlt. Es liest wie `explore.py` die überholte Objektmappe (`:361`)
- `scout-coverage.py` zeigt zu keinem Ort eine Kennung (Agentenbefund)
- `build-views.py:32` überschreibt mit gesetztem `M3GIM_JSONLD_PATH` die ausgelieferte Datei

**C8. „Ohne Datum“ wird zum leeren Feld. Mittel, neu.** 29 Objektzeilen. Geprüft und undatiert ist danach von nicht erfasst nicht mehr zu unterscheiden.

**C9. Drei Skripte senden eine Mailadresse an Wikidata. Mittel, neu, Agentenbefund.** Betroffen sind `enrich-wikidata.py`, `reconcile.py` und `verify-manual-approvals.py`. Vorschlag: die Projektadresse im Web verwenden.

**C10. Kleinere Punkte. Niedrig, neu, Agentenbefunde.**
- Das Protokoll meldet 410 statt 400 verworfene Zeilen
- Fehlgeschlagene Wikidata-Abrufe bleiben dauerhaft als leer gespeichert, neun Einträge
- `approvedManualMatches` nennt 186 angewandte von 196 Freigaben ohne Erklärung
- Drei Gesamtzahlen (1007 im Datensatz, 1004 in der Anwendung, 997 im Qualitätsbericht) werden nirgends zusammen erklärt
- Boxnummer, Bearbeitungskürzel, Erfassungsdatum und Fertigvermerke erreichen den Datensatz nicht, `data.md` sagt das nicht
- `explore.py` und `validate.py` enthalten falsch kodierten Text

## O. Fehler in der Oberfläche

**O1. Der Länderfilter behauptet mehr, als er zählt. Schwere hoch, Lücke bekannt, Text und Ausmaß neu.**
Stelle: `docs/js/ui/sidebar-facets.js:67`. Der Hinweistext sagt „Dokumente, deren Orte in diesem Land liegen“. Gezählt werden nur Ortsangaben mit geprüfter Länderangabe. Die Schweiz hat 2 Dokumente, obwohl allein Zürich in 42 steht. Auch Stuttgart (22), Brüssel (15), Salzburg, Graz und Paris (je 12), Berlin (10) und Hamburg (9) haben kein Land.
Folge: Aufgabe T3 fragt, welches Land am dünnsten belegt ist. Die Anwendung führt zu einer falschen Antwort.
Vorschlag: „ohne Landangabe“ mit Zahl anzeigen, den Text berichtigen und die häufigsten Städte prüfen (V2).

**O2. Wien hat 40 Dokumente in Orte und 39 nach dem Filtern. Mittel, neu.** `place-evidence.js` fasst `Wien` und `wien` zusammen, der Filter nicht.

**O3. Undatierte Dokumente bleiben im Zeitraum, ohne dass man es sieht. Mittel, Regel bekannt, fehlender Hinweis neu.** 1950 bis 1955 zeigt 128 Dokumente, 46 davon ohne Datum. Bei T4 sind es vier von neun.

**O4. Die Karte zeigt am Material vorbei. Mittel, fehlende Koordinaten bekannt, Darstellung neu.** 19 von 91 Orten haben einen Punkt. Zürich, Stuttgart, Brüssel, Paris und Graz fehlen, obwohl Graz im Zentrum der Studie steht. Beim Öffnen füllen Afrika und Südamerika den größten Teil. Ohne Punkt im Ausschnitt erscheint eine beliebige Weltgegend.

**O5. Fehlerhafte Adressen verhindern den Start. Mittel, neu.** `docs/js/ui/router.js:202` und `:207`. `#bestand/%E0%A4%A` endet mit „Archivdaten konnten nicht geladen werden“.

**O6. „Zurück“ im Browser verlässt die Anwendung. Mittel, bekannt.** Lösung nur auf `ui-variant-r2`.

**O7. Farben ohne Bedeutung. Mittel, neu.** `dashboard-treemap.js:17` berechnet die Farbe aus dem Namen. Presse und Typoskript sind gleich gefärbt, Korrespondenz und Quittung ebenfalls. Größere Flächen bleiben ohne Beschriftung. Das widerspricht der eigenen Regel in `design.md`.

**O8. Personen verschwinden ohne Hinweis. Mittel, neu.** `loader.js:475`, `isJunkName` lässt Namen mit höchstens zwei Zeichen und in eckigen Klammern aus Register, Filter und Netzwerk weg. Betroffen sind „Y.“, „Me“ und „[Organi]“. Am Dokument bleiben sie sichtbar.

**O9. Suche ohne Umlautersatz. Mittel, neu.** `Boehm` und `Zuerich` ergeben nichts, `Bohm` und `Zurich` schon (`utils/normalize.js`).

**O10. Exporte. Mittel, neu.** Der Export der Schnittmengen aus dem Dashboard ist 30 MB groß bei sieben Balken, weil jede Zeile die ganze Dokumentliste wiederholt. BibTeX liest Institutionen als Personennamen und enthält keine Adresse des Dokuments (Agentenbefund).

**O11. Bedienelemente ohne Inhalt. Mittel, Datenlage bekannt.** Die Legende „Beziehung“ im Netzwerk, ein Matrixpaar und eine Exportspalte bleiben immer leer, weil der Datensatz keine formalen Beziehungen enthält.

**O12. Auswahl im Dashboard rutscht aus dem Bild. Mittel, neu, Agentenbefund.** Bei 1280 Pixeln ordnen sich die Felder beim Öffnen der Details untereinander.

**O13. Zugänglichkeit. Mittel, neu, Agentenbefund.** `--color-text-tertiary` erreicht einen Kontrast von 3,2 bis 3,7 zu 1, gefordert sind 4,5. Bis zum ersten Dokument sind es 43 Tabulatorschritte, die Sprungmarke endet vor der Filterspalte. Das Personenregister hat über 2000 Schritte.

**O14. Telefon. Mittel, teils bekannt, Agentenbefund.** Dashboard und Korb sind in der Leiste ohne Hinweis abgeschnitten, die feste Fußzeile braucht drei Zeilen.

**O15. Kleinere Punkte. Niedrig, neu, Agentenbefunde.** Keine Meldung bei leerem Ergebnis oder unbekanntem Dokument. Die Netzwerkansicht nennt 188 von 1004, die Seitenleiste 188 Dokumente. `#chronik` ohne Zusatz verliert den Filter in der Adresse. Der Korb exportiert Daten nur als Text. Das Netzwerk wirkt wie ein Raster.

## Q. Tests

Alle Tests liefen in einer Kopie. 554 Python-Prüfungen, 735 Prüfungen der Oberflächenfunktionen und 204 Browserprüfungen bestanden. Sieben schlugen fehl, alle wegen bekannter Fehler in den Quelldaten. Vier weitere sind absichtlich als noch nicht umgesetzt gekennzeichnet. Um die Güte der Tests zu messen, wurden 15 Fehler absichtlich in Daten und Code der Kopie eingebaut. Verfälschte Quellzeilen, Filter und Exporte wurden meist erkannt. Einige falsche Werte in den ausgelieferten Daten blieben unbemerkt.

**Q1. Niemand vergleicht die ausgelieferten Daten mit einem neuen Lauf der Pipeline. Schwere hoch, neu.** `tests/test_33_frontend_data_fresh.py` vergleicht die beiden gespeicherten Kopien miteinander, `tests/test_10_determinismus.py` zwei neue Läufe miteinander.
Folge: In der Kopie wurde Karajan in beiden Dateien in Karl Böhm umbenannt und München um fünf Breitengrade verschoben, und alle dafür gestarteten Prüfungen blieben grün. Heute stimmen die Daten, das wurde nachgerechnet.
Vorschlag: den vorhandenen neuen Lauf zusätzlich mit `docs/data/m3gim.jsonld` vergleichen.

**Q2. Angezeigte Werte sind schwächer geprüft als die Quellzellen. Hoch, neu.** Name, Rollenbegriff, Komponist und Koordinaten werden nur auf Vorhandensein oder an Stichproben geprüft. Eine Zuordnung, die Regie als Dirigat ausgab, fiel nur einem einzigen Einzeltest auf.
Vorschlag: drei Prüfungen über alle Knoten, Rolle gegen Quellrolle, Name gegen Quelle oder Index, Koordinate gegen die Wikidata-Datei.

**Q3. Kein Test läuft vor der Veröffentlichung. Hoch, als Tatsache bekannt (`architecture.md`).** Ein Push auf `main` stellt die Seite sofort um.
Vorschlag: ein Befehl unter zwei Minuten, der Q1 und alle Prüfungen ohne Browser startet.

**Q4. Die Lage der Punkte auf der Karte ist ungeprüft. Hoch, neu.** Mit vertauschter Länge und Breite in `docs/js/views/karte-map.js:157` blieben alle Python- und Funktionsprüfungen und die 18 Browserprüfungen der Ortsansicht grün.
Vorschlag: im Browser prüfen, dass Köln westlich von München und München westlich von Wien liegt und Köln nördlich von München.

**Q5. Die Browserprüfungen starten auf diesem Rechner nicht. Mittel, neu.** Das installierte Playwright verlangt einen Chromium-Stand, der fehlt. Hier liefen sie mit einem älteren. `requirements-test.txt` nennt keine Version, und der Befehl in der README, der immer grün sein soll, schließt die Browserprüfungen ein.

**Q6. Rund ein Dutzend Prüfungen kann nicht fehlschlagen. Mittel, neu.** `test_25_chronik_mobility_cluster.py:71` sucht einen Typ, den es im Datensatz nicht mehr gibt. Weitere Stellen liegen in `test_06`, `test_13`, `test_18`, `test_19`, `test_22`, `test_30`, `test_38`, `test_49` und `relation-shape.test.mjs:116`. `testing.md` behauptet, jede Prüfung könne fehlschlagen.

**Q7. Feste Zahlen des heutigen Datenstands. Mittel, neu.** Unter anderem in `test_place_role_figure.py:11`, `test_dashboard_coverage.py` und `test_dashboard_map.py`. Jede Korrektur des Erschließungsteams macht Prüfungen rot, ohne dass etwas falsch ist.

**Q8. Die vier Informationsseiten werden nie im Browser geöffnet, Kontraste nie gemessen. Mittel, neu.** Der Schnelltest bemerkt auch eine falsche Dokumentzahl nicht, die ausführlichen Browserprüfungen schon.

**Q9. Aufgaben T1 bis T10.** T4 und T7 sind vollständig automatisch geprüft. Für T2 (Lissabon) und T3 (Belgrad) fehlt je ein Beispiel. Ob die Aufgaben die Forschungsfragen beantworten, können Tests nicht zeigen.

## W. Wissensdokumente und Webtexte

**W1. T5 und T8 sind so nicht lösbar. Schwere hoch, bekannt (Plan, `research-framework.md`), als offene Entscheidung nirgends eingetragen.** T5 verlangt eine erfasste Beziehung, T8 ein Dokumentjahr aus einer Verknüpfung. Beides gibt es seit E-301 nicht. Version 0.9 verlangt trotzdem beide Aufgaben.

**W2. Unklar, wer 0.9 abnimmt. Hoch, neu.** `specification.md:34` nennt die Professur der Kunstuniversität als Projektleitung. In Plan, Journal und `CLAUDE.md` ist nach dem Zusammenhang die technische Leitung gemeint.

**W3. Die Übergabeliste ist teilweise überholt. Hoch, neu.** Vier Daten stehen dort als falsch, obwohl die CSV sie schon richtig führt (NIM_004/34, NIM_073/5, NIM_142/20, NIM_168/2, Objektzeilen 75, 334, 949, 1003). Der verlangte CSV-Export der Objekttabelle existiert. Zugleich fehlen die Punkte aus Abschnitt D. Die Liste ist das Material für T10.

**W4. Zwei Dokumente versprechen Partien im Werkregister. Mittel, neu.** `design.md:83` und `architecture.md:230`. Im Code gibt es sie nicht, die Spezifikation sagt das bei US2.2 richtig.

**W5. Der CHANGELOG beschreibt den Zweig `ui-variant`. Mittel, neu.** Er nennt vorhandene Dateien entfernt und Tests, die es auf `main` nicht gibt. Die Arbeit vom Dezember fehlt.

**W6. README und Plan nennen veröffentlichte Arbeit lokal. Mittel, neu.** M12 liegt seit dem 13. Dezember auf `origin/main`.

**W7. `CLAUDE.md` enthält Regeln einer früheren Sitzung. Mittel, teils bekannt.** Festes LLM für Subagents, Codex als Mitautor und Zeitangaben „this stabilisation session“.

**W8. 17 Entscheidungen im Register widersprechen E-301, ohne es zu nennen. Mittel, neu, Agentenbefund.** E-71, 74, 96, 98, 101, 102, 104, 106, 129, 146, 149, 152, 205, 246, 264, 275, 290.

**W9. Webtexte. Mittel, neu.**
- `projekt.html:281` sagt, das Dashboard zeige den Umfang der Bestandsgruppen. Es zeigt nur die 188 verknüpften Dokumente
- `datenmodell.html` führt Leser zu internen Entscheidungsnummern (15 Stellen) und Arbeitsdateien (9 Stellen), Quelle ist `vocab/m3gim.ttl`. Zeile 274 dort beschreibt zudem eine abgeschaffte Regel
- `impressum.html:223` stellt „die Inhalte“ unter CC BY 4.0, ohne das Archivmaterial auszunehmen. Zu den Serverprotokollen des Anbieters steht nichts. Beides braucht eine Entscheidung

**W10. Anleitung und Werteliste passen nicht zusammen. Mittel, überwiegend neu, Agentenbefund.** `gastspiel` ist in der Anleitung bei Werken erklärt, in der Liste nur bei Ereignissen. Verwendete Mischtypen fehlen in der Liste. 668 Zeilen haben eine Rolle, die für ihren Typ nicht vorgesehen ist.

## R. Redundanzen

**R1. Überholte Zweige.** `hotfix-phone-tabs` ist als `6e250ad` in `main`. `ui-variant` ist vollständig in `ui-variant-r2` enthalten, `ui-variant-sidebar` bis auf einen Versuch, den r2 weiterführt. `facet-multiselect` und `origin/chore/frontmatter-migration` sind überholt. `ui-variant-r2` hat 14 eigene Commits, liegt 37 zurück und ist nicht freigegeben. Zurück-Taste, Telefonleiste und Textprüfung daraus sind einzeln brauchbar. Fünf eingetragene Arbeitskopien verweisen auf gelöschte Ordner.
**R2. Ungenutzter Code.** Ohne Aufruf sind `evidenceInRecords`, `unionEvidence`, `navigateToIndex` und `chartStatus`. Nur Tests rufen `filterEntries`, `aggregateAgentRoles`, `aggregateEntities`, `aggregateStageRoles` und `parse_monetary_value` auf. `views/karte-data.js` leitet nur weiter. Rund 16 Gestaltungsvariablen sind unbenutzt (Agentenbefund).
**R3. Doppelte Hilfsfunktionen.** `ensure_list`, `load_index`, `clean_date` und `normalize_str` stehen in mehreren Skripten, CSV- und GEXF-Ausgabe zweimal in der Oberfläche.
**R4. Alte Skripte.** `scripts/_archive/migrate-v2.py`, `assemble-verknuepfungen.py`, `plot-place-roles.py`.
**R5. Die Objekttabelle liegt als CSV und XLSX vor.** Sie unterscheiden sich in vier Daten, bei denen die XLSX eine Genauigkeit erfindet.
**R6. Alte Datenstände.** `data/migration/` und die Fassungen vom Februar sind im heutigen Stand enthalten, bis auf wenige Namen und Titel. Kein aktives Programm liest sie.
**R7. Einzigartige Dateien ohne Sicherung in Git.** Das Archivverzeichnis unter `data/_archive/archive-export/` belegt D3 und D4, die Bayreuth-Vorlage unter `outputs/` enthält geprüfte Besetzungen. Beide vor jedem Aufräumen sichern. `M3GIM-Fotos.xlsx` verzeichnet 228 Fotografien, die in der Objekttabelle fehlen (Agentenbefund).
**R8. Doppelte Darstellung in den Wissensdokumenten.** Die User Stories stehen in drei Tabellen, die Belege zu T1 bis T10 an drei Orten, der Vertrag aus E-301 in sechs Dokumenten. Das Journal umfasst rund ein Drittel aller Wörter der Wissensbasis.
**R9. `data/curated/curated-biography.json`** liest kein Skript, die README behauptet es.

## V. Verbesserungen

**V1. Auftritte binden** (G1). Größte Wirkung auf die Forschungsfragen.
**V2. 40 Ortsnamen prüfen.** Für 229 Ortsangaben liegt ein ungeprüfter Vorschlag vor (Agentenbefund). Eine Prüfrunde bringt Karte und Länderfilter in Ordnung.
**V3. Ansichten auf Fragen zuschneiden.** Heute wählt man Diagrammarten. Vorschlag für vier Ansichten: Auftritte in Ort und Zeit, Weg einer Partie durch Häuser, wiederkehrende Zusammenarbeit, Formen der Mobilität mit sichtbaren Lücken. Drei davon setzen V1 voraus.
**V4. Schriften als WOFF2.** Sie sind mit etwa 680 von 1500 KB der größte Teil der ersten Übertragung (Agentenbefund). Die Anwendung ist schon jetzt schnell genug.
**V5. Lokaler Server mit größerer Warteschlange,** weil der empfohlene in zwei Starts einzelne Dateien verweigerte (Agentenbefund).

## Weg zu Version 0.9 und zum Abschluss

Version 0.9 verlangt nach `specification.md:228`, dass jede User Story erfüllt ist, soweit die Daten es zulassen, dass die Daten vollständig und richtig ankommen und dass die Projektleitung T1 bis T9 im Browser, T10 an der Übergabeliste und fünf Vergleiche ohne Anleitung löst und abnimmt.

- Kein Mensch hat bisher eine Aufgabe ohne Hilfe gelöst. Belegt sind geführte Teilschritte zu T1, T6, T7 und T9.
- T7 ist klar. T2, T3, T4 und T6 brauchen eine kleine Ergänzung. T1, T9 und T10 müssen umformuliert werden. T5 und T8 sind nicht lösbar.
- Die Aufgaben gibt es nur auf Englisch, ohne Startansicht. Die fünf Vergleiche haben weder Beispiel noch erwartete Antwort.
- Alle 19 User Stories sind Vorschläge von Agenten. Sechs haben keine Aufgabe (US2.3, US3.3, US6.1, US7.2, US7.3, US7.4).

Für das Projektende am 28. Februar 2027 fehlen nach den eigenen Zusagen die Antwort der Pilotstudie, ob RiC-O, die Erweiterung und AgRelOn für dieses Material ausreichen, die Archivierung bei Zenodo samt EAD-Export, die Rechtevermerke je Dokument, die Lizenzentscheidung des Archivs und der Durchlauf mit den Projektpartnern für Version 1.0. Nirgends zugesagt, aber nötig sind eine deutsche Kurzanleitung, eine zitierbare Beschreibung des Datensatzes und eine Regelung, wer die Anwendung nach dem Projektende betreut.

## Vorgeschlagene Reihenfolge

Die Befunde beschreiben den geprüften Stand `0ad766f`. Punkte aus Abschnitt W und die Übergabeliste werden im Anschluss an diese Prüfung in den Dokumenten berichtigt, siehe `knowledge/journal.md`.

1. C1 und C2 beheben, weil sie geprüfte Arbeit zerstören oder verstecken.
2. Die Übergabeliste mit den Punkten aus Abschnitt D dem Erschließungsteam geben, D1 zuerst.
3. Q1, Q3 und Q4 ergänzen, damit kein falscher Datenstand unbemerkt veröffentlicht wird.
4. O1, O3 und O4 beheben, weil sie falsche Antworten nahelegen, zusammen mit V2.
5. T1 bis T10 als deutsches Prüfblatt mit Startansicht und getrennter Lösung fassen, danach der Durchlauf.
6. V1 mit den vier verbundenen Verträgen beginnen, danach V3.

## Zweite Prüfung: Daten, Verarbeitung und Modell

Auf Nachfrage der Projektleitung haben drei LLM-Agenten am 29. Dezember 2026 jede Quellzelle, die Indizes und das Modell geprüft. Ein vierter Durchgang verglich die Online-Tabellen mit den Exporten im Repository. Die Befunde an Code und Daten wurden nachgezählt. Originale lagen nicht vor.

### Verbleib der Quellzellen

Kein Wert einer Verknüpfungszeile geht verloren, wenn die Zeile ein Objekt findet. Verloren sind die 400 bekannten Zeilen ohne Objekt und eine Zelle der Objektzeile 725 ohne Signatur. Kein Wert steht am falschen Dokument. Umgekehrt hat jede Aussage im Datensatz eine Quellzelle, eine Indexzeile, eine Normdatenangabe oder eine beschriebene Ableitung. Nur der Titel des Teilnachlasses steht fest im Code.

### Online-Tabellen

Die Online-Verknüpfungen sind älter als die CSV-Dateien. Box 2 gleicht dem Export vom 22. Juni 2026 vollständig, Box 1 und 5 bis auf sechs Zeilen, die in den CSV-Dateien schon enthalten sind. Der ältere Vergleich vom 12. Dezember zählte die überholten Fassungen als eigene Online-Zeilen. Vermutlich fehlt eine spätere Lieferung zu den Zürcher Junifestwochen 1949, die Belege stehen in der Übergabeliste.

### Behoben

- **P1. Werke in Zeilen mit Datum und Werk ohne Indexangaben.** 61 Aufführungen haben jetzt den Komponisten, 38 die Partie und 29 die Anmerkung aus dem Werkindex. Zwei Mitwirkende haben ihre Indexanmerkung.
- **P2. Exportangaben neben `@graph`.** Ein normgerechtes Programm hätte den ganzen Datensatz in einen namenlosen Teilgraphen gelegt. Die Angaben haben jetzt einen eigenen Knoten.
- **P3. Nennungen als Annotationen.** Das Vokabular erklärte erwähnte Personen, Orte und Werke mittelbar zu Annotationen. Die Festlegung ist entfernt.
- **P4. Belegte Eigenschaft als Text.** `sourceProperty` verweist jetzt auf die Eigenschaft.
- **P5. Schlummernde Fehler ohne heutigen Fall.** Beträge über sechs Stellen wurden gerundet, `12.50 DM` als 1250 gelesen, ein Bereich wie `500-600 DM` als 500, ein Ort wie `1010 Wien` verworfen, eine Objektzeile nur mit Bearbeitungsstand übergangen und eine Zelle mit dem Text `None` oder `NA` geleert.
- **P6. Platzhalter `folio` in Kleinschreibung.** Die Zeile zu NIM_005 zählt nicht mehr als Dokument.

Die Rolle `Aufführung` an zehn reinen Ortszeilen bleibt ohne typisierte Rolle. Das Dashboard hält diese Fälle bewusst getrennt und zeigt den Wortlaut. Die Regel fehlte in `knowledge/data.md` und steht jetzt dort.

### Offen, Entscheidung der Projektleitung

- **M1. Orte am Dokument.** 629 Ortsangaben hängen an `rico:hasOrHadLocation`. Nach RiC-O heißt das, das Dokument befinde sich dort. Vorschlag: erwähnte Orte an `rico:hasOrHadSubject`, die übrigen an eine neutrale Eigenschaft des Projekts.
- **M2. Umgekehrte Namen.** In Zeilen mit Partie und Mitwirkenden steht der Vorname zuerst. Rund 60 Personen erscheinen dadurch doppelt, auch Ira Malaniuk mit 15 Dokumenten. Der Zeilentyp nennt diese Reihenfolge meist ausdrücklich (`Vorname Nachname Sänger*in`). Vorschlag: den Index auch in dieser Reihenfolge abfragen, bei eindeutigem Treffer dieselbe Person zuordnen und den Wortlaut behalten.
- **M3. Auftritt als eigener Knoten.** Kein Knoten verbindet Partie und Werk oder Partie und Datum. 36 Zeilengruppen in elf Dokumenten halten den Zusammenhang aber schon fest. Für Bayreuth 1953 ergeben die Gagen über elf Termine genau die erfasste Gesamtsumme von 8.600 DM. Vorschlag: ein Knoten je Gruppe mit der Angabe vereinbart, angekündigt, berichtet oder nicht erfüllt. Er ist dem vorbereiteten Modell v2 vorzuziehen, weil v2 auch den nicht erfüllten Vertrag von Lausanne als stattgefundene Aktivität ausweisen würde und neue Erfassung braucht.

### Offen, technisch

- 379 Orte stehen doppelt im Datensatz, einmal am Dokument und einmal ohne Klasse an der Annotation.
- 1.412 Aufführungs- und Detailknoten haben anders als die übrigen Annotationen keinen Herkunftsverweis über AgRelOn. Die Quellzelle ist vorhanden.
- Zu den im Index eingetragenen Wikidata-Kennungen, darunter Bayreuther Festspiele und Wolfgang Wagner, fehlen die Normdaten. Der Abruf hängt an C1.
- Ensembles werden nicht im Organisationsindex gesucht, das betrifft zehn Nennungen.
- Stuttgart erscheint wegen der doppelten Indexzeile nicht auf der Karte. Mit Freigaben für Zürich, Brüssel, Salzburg, Graz, Paris, Berlin und Hamburg stiege die Zahl der verorteten Dokumente von 118 auf 135.

### Forschungsfragen

Vollständig abfragbar sind T1, T2 und T4, teilweise T3 und die Frage nach Mobilität. Die Übertragung von Partien zwischen Häusern (FF3) zeigt sich nur als gemeinsames Vorkommen im selben Dokument, dafür fehlt M3. Für Graz (FF1), die ästhetische Frage (FF2) und Beziehungen zwischen Personen (T5) reichen die erfassten Daten nicht.

## Verworfen und nicht geprüft

Verworfen wurde die Meldung, 62 Sängerinnen und Sänger hätten zu niedrige Zahlen im Register. Die Nachzählung ergab sechs Namen mit je einem Dokument, fünf davon wegen abweichender Schreibung.

Nicht geprüft sind Originale und Scans, Wikidata im Netz, die öffentliche Website, Vorleseprogramme, echte Telefone, andere Browser als Chromium sowie die Exporte in Excel, Gephi und Zotero.
