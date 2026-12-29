# Quellbefunde und Korrekturprüfungen für die Erfassung

Diese Liste nennt Stellen in den Erfassungstabellen, die zu prüfen oder zu berichtigen sind. Sie richtet sich an alle, die in den Tabellen erfassen. Programmierkenntnisse sind nicht nötig.

## So arbeiten Sie mit dieser Liste

Jeder Punkt nennt die Fundstelle, den heutigen Wert und das, was zu tun ist. Die Vorschläge beruhen auf einem Vergleich der Tabellen. Am Original entscheidet sich, ob sie stimmen. Wo die Vorlage selbst so schreibt, bleibt der Wert stehen, und ein kurzer Vermerk in der Anmerkung genügt.

Die Zeilennummern zählen die Kopfzeile mit. In den Online-Tabellen können sie sich verschoben haben. Suchen Sie dort nach Signatur, Folio und dem heutigen Wert.

Beginnen Sie mit diesen sechs Punkten, weil an ihnen die meisten Angaben hängen.

1. Die Hefte 7 bis 11 in `UAKUG/NIM_137`. 271 Zeilen zu Bayreuth 1953 zeigen auf Folios, die in der Objekttabelle fehlen. In zwei dieser Zeilen (Box 5 Zeilen 500 und 501) fehlt auch die Signatur. Die Besetzungen erscheinen deshalb nicht in der Anwendung.
2. Folio 11_62, Objekttabelle Zeile 725. Die Signatur fehlt. In Box 5 stehen 114 Zeilen zu `UAKUG/NIM_137` Folio 11_62. Ob Zeile 725 dieses Folio meint, zeigt nur das Original.
3. Die Kennungen P286 bis P296 im Personenindex und W53 im Werkindex. Sie stehen jeweils bei mehreren Einträgen.
4. Personen, die im Personenindex in mehreren Zeilen stehen, darunter Ira Malaniuk. Solange das so ist, bekommen sie in der Anwendung keine Angaben aus dem Index.
5. Vier Signaturen mit demselben Datum wie die Zeile darüber, obwohl Titel oder Beschreibung einen anderen oder genaueren Tag nennen, nämlich `UAKUG/NIM_050`, `NIM_064`, `NIM_092` und `NIM_131`.
6. Die Verknüpfungen zu drei Besetzungslisten der Zürcher Junifestwochen 1949, `UAKUG/NIM_134` Folios 4_31, 4_33 und 4_35. Online sind sie als erledigt geführt, in keiner vorliegenden Tabelle stehen Zeilen dazu.

Die Einzelheiten stehen unter [Gesamtprüfung](#gesamtprüfung-vom-29-dezember-2026). Folio 11_62 steht unter Objekttabelle, die beiden Zeilen zu Ira Malaniuk stehen unter Personenindex. Danach lässt sich die Liste Tabelle für Tabelle durcharbeiten. Mit **[Kopfzeile]** markierte Punkte betreffen fehlende oder überschriebene Kopfzeilen und kommen innerhalb ihrer Tabelle zuerst.

Ein Punkt ist erledigt, wenn der Wert in der Tabelle berichtigt oder am Original bestätigt ist. Ob die Berichtigung angekommen ist, zeigt sich nach dem nächsten Einlesen der Tabellen.

## Objekttabelle (`M3GIM-Objekte.csv`)

| Fundstelle | Feld | Ist-Wert | Zu tun |
|---|---|---|---|
| Kopfzeile, erste Spalte **[Kopfzeile]** | Spaltentitel | `1` statt `box_nr` | Kopfzelle auf den Spaltennamen setzen |
| `UAKUG/NIM_004` Folio 5 | entstehungsdatum | `1963` | Prüfen, ob 1963 gemeint ist oder 1953. Es ist der einzige 196x-Wert im Konvolut. Betrifft eine Orpheus-Rezension der Süddeutschen Zeitung, nicht ein Bayreuth-Objekt |
| `UAKUG/NIM/PL_07` | ganze Zeile | zwei Zeilen, die zweite bis auf die Signatur leer | Die leere Doppelzeile entfernen |
| `UAKUG/NIM_138` | ganze Zeile | nur Signatur, sonst leer | Zeile befüllen oder entfernen |
| Objekttabelle Zeile 725, Folio 11_62 | ganze Zeile | Die Zeile trägt nur die Folio-Nummer. Signatur, Titel und Typ fehlen. Daneben adressieren 114 Verknüpfungszeilen `UAKUG/NIM_137` Folio 11_62, ohne ein vorhandenes Objekt zu treffen | Ohne Signatur kann die Anwendung Zeile 725 keinem Objekt zuordnen. Anhand der Quelle prüfen, zu welcher Signatur das Folio gehört. Erst danach die Signatur und die übrigen belegten Felder nachtragen. Die Nachbarschaft zu den 114 Verknüpfungszeilen allein belegt die Zuordnung zu `UAKUG/NIM_137` nicht |
| Zeile 75, `UAKUG/NIM_004` Folio 34 | entstehungsdatum | `06-09` | Das Jahr fehlt. Am Original prüfen, sonst das Feld leeren und die Angabe in der Anmerkung festhalten |
| `UAKUG/NIM_005` Folio-Zeile, Zeile 76 | folio nr | `folio` klein; in der Objekttabelle entsteht daraus ein eigenes Objekt `UAKUG/NIM_005 folio`, in den Verknüpfungen gilt `Folio` dagegen als Verweis auf das ganze Konvolut | An der Quelle prüfen, ob die Zeile das gesamte Konvolut oder ein eigenes Folio beschreibt. Die belegte Granularität einheitlich erfassen; Groß- und Kleinschreibung allein lösen den semantischen Unterschied nicht |
| `UAKUG/NIM_137` Folio 7 | titel | `... "das Reihngold" ...` | Tippfehler auf `Rheingold` korrigieren |
| `UAKUG/NIM_137` Folio 9 | titel | `... "Siegfreid" ...` | Tippfehler auf `Siegfried` korrigieren |
| `UAKUG/NIM_137` Folios 12_1 bis 12_11 (Zeilen 726 bis 736; 12_12 bis 12_42 haben nur Signatur und Folio) | dokumenttyp | `presse`; die Titel beschreiben Spielplan, Besetzungen und Personal eines Festivalhefts | Dokumenttyp am Original prüfen. Bei einem belegten Programmheft auf `programm` setzen; die Inhaltsbeschreibung allein entscheidet den Dokumenttyp nicht |
| `UAKUG/NIM_137` Folio 12_1 | titel | offenes Anführungszeichen `"Die Mitwirkenden ...` | Anführungszeichen schließen |
| `UAKUG/NIM_137` Heft 12 | fehlende Folios | endet bei Folio 12_42 | Folios 12_43 bis 12_45 ergänzen, sie stehen physisch im Heft (Technik, Verwaltung, Anzeigen, Bildrechte) |
| `UAKUG/NIM_168` | fehlende Folios | nur Folios 1 und 2 erfasst | Die Verknüpfungen adressieren Sub-Folios 2_1 bis 2_3. Entweder die Sub-Folios hier anlegen oder in den Verknüpfungen auf 2 vereinheitlichen |

Die Objekttabelle liegt seit dem 1. September 2026 als CSV vor. Damit ist die Autokonvertierung der Datumsspalte behoben, die in der Excel-Fassung Monatsangaben zum Monatsersten machte.

### Jahreszahlen als Konvolut-Titel (2026-09-03)

Mehrere Objekte haben als Titel nur eine Jahresangabe, darunter die Zeilen 523, 671, 779, 937, 938, 979 bis 991 und 993. Im Bestand steht das Datum damit zweimal in der Kopfzeile, einmal als Titel und einmal als Zeitspanne, und ein beschreibender Titel fehlt.

| Fundstelle | Feld | Ist-Wert | Zu tun |
|---|---|---|---|
| Zeile 437, `UAKUG/NIM_134` Konvolutzeile | titel | `1949 - / 1950` bei entstehungsdatum `1949-01-01/1950-12-31` | Beschreibenden Titel nach dem Muster der übrigen Konvolute nachtragen |
| Zeile 523, `UAKUG/NIM_135` Konvolutzeile | titel | `1951` bei entstehungsdatum `1950-01-01/1951-12-31` | wie vor |
| Zeile 671, `UAKUG/NIM_136` Konvolutzeile | titel | `1952` bei entstehungsdatum `1951-01-01/1953-12-31` | wie vor |
| Zeile 670, `UAKUG/NIM_135` Folio 20 | entstehungsdatum | `1991` an `Gondroms Festspielmagazin, hg. von Buchhandlung Gondrom Bayreuth 1991` | Prüfen, ob das Objekt in dieses Konvolut gehört oder das Jahr ein Tippfehler ist. Der Konvoluttitel nennt 1951, und die Kopfzeile des Bestands zieht die Spanne dadurch bis 1991 |

## Verknüpfungstabelle (CSV je Box)

| Fundstelle | Feld | Ist-Wert | Zu tun |
|---|---|---|---|
| Box 1, `UAKUG/NIM_007` Folio 20 | zielort | `Zürich` am Umschlag an die Deutsche Oper Berlin | Zielort prüfen, er widerspricht dem Titel |
| Box 1, `UAKUG/NIM_007` Folio 16 | rolle | Sophokles trägt `Aufführung` | Sein Werk wurde aufgeführt, nicht er. Auf `Vorlage` oder `Verfasser` setzen |
| Box 1, Signatur `UAKUG/NIM_11` | Signatur | 260 Zeilen mit zweistelliger Konvolutnummer `NIM_11` statt dreistellig `NIM_011` | Die Pipeline gleicht die Schreibung an und ordnet die Zeilen dem Konvolut `NIM_011` zu, es geht nichts verloren. Zur Einheitlichkeit die Signatur an der Quelle auf `UAKUG/NIM_011` korrigieren. Sollte inhaltlich ein anderes Konvolut gemeint sein, bitte melden, dann wäre die Angleichung falsch |
| Box 1, `UAKUG/NIM_11` Folio 7, Tabellenzeile 3424 einschließlich Kopfzeile | Datum (Erstelldatum) | `1055-08-24` | Das Jahr 1055 erscheint so in der Chronik. Die Objekttabelle nennt für dasselbe Blatt `1955-08-24`. Das Original auf das gemeinte Jahrhundert prüfen und die Verknüpfungszeile nur bei Quellenbeleg korrigieren |
| Box 1, `UAKUG/NIM_11` Folio 7 | rolle | Ausgabe `15,00 DM` trägt `interpret:in` | Eine Finanzrolle eintragen, keine Personenrolle |
| Box 1, `UAKUG/NIM_005` Folio 16 | Datum | `1951-02-29` | 1951 ist kein Schaltjahr, korrektes Datum eintragen |
| Box 1, `UAKUG/NIM_005` Folio 21 | Datum | `1959-31-08` | Tag und Monat vertauscht, auf `1959-08-31` |
| Box 1, `UAKUG/NIM_005` Folio 22 | Datum | `1959-02-30` | Kein 30. Februar, korrektes Datum eintragen |
| Box 1, `UAKUG/NIM_005` Kopfzeile der Tätigkeitslisten (Zeile 875) | Folio | Folio-Wert `1-29`, name `Tätigkeitslisten`; der Spannenwert trifft keinen Objektsatz | An der Quelle prüfen, ob die Zeile eine belegte Sammelaussage oder ein einzelnes Folio beschreibt. Für eine Sammelaussage eine dafür vorgesehene Granularität verwenden; eine einzelne Folio-Nummer nur mit Quellenbeleg vergeben |
| Box 1, `UAKUG/NIM_005` Folio 16 (Teatro Dell Opera Zeile 1119, Stadttheater Zürich Zeile 1126), Folio 18 (Theatre Royal de la Monnaie Zeile 1391) | rolle | Institutionszeilen tragen die Rolle `v` statt eines gültigen Wertes | Der Rollenwert ist abgeschnitten, gemeint ist vermutlich `veranstalter:in`. Ausschreiben, das Dropdown erzwingt sonst keinen gültigen Wert |
| Box 1, `UAKUG/NIM_005` Folio 16 (Solistin Zeile 1174), Folio 18 (Brangäne Zeile 1389), Folio 19 (Venus Zeile 1474) | rolle | Partiezeilen tragen `re` beziehungsweise `r` statt eines gültigen Wertes | Der Rollenwert ist abgeschnitten, gemeint ist vermutlich `repertoire`. Ausschreiben, das Dropdown erzwingt sonst keinen gültigen Wert |
| Box 1, `UAKUG/NIM_005` Folios 16 bis 28 und die Kopfzeile mit Folio `1-29`, Box 5, `UAKUG/NIM_136` | typ | Der Lauf vom 2026-09-01 fand in der neuen NIM_005-Erschließung 228 Zeilen mit Name und Rolle, aber ohne Typ, darunter 226 Bezeichnungen von Dokumentgattungen. Die aktuelle Pipeline erhält eine typfehlende Angabe als neutrale Aussage, wenn Signatur und Folio ein vorhandenes Objekt auflösen. Die Zeile mit Folio `1-29` fehlt in der Anwendung, weil es kein Objekt mit diesem Folio gibt. In NIM_136 (Box 5) bestand der Befund ebenfalls | Den Typ anhand der jeweiligen Quelle ergänzen. Die Pipeline erhält `dokument` als neutralen aufgezeichneten Typ. Eine Ergänzung der Werteliste ist mit der Erfassung abzugleichen. Bei `Brief` auf Folio 16, Zeile 1034, steht `dokument` in der Anmerkungsspalte; weitere Zeilen führen `person`. Vor dem Verschieben oder Ändern prüfen, welchen Typ die jeweilige Angabe beschreibt |
| Box 2, `UAKUG/NIM_016` Folio 13 | werk / anmerkung | Werk `Requiem`, Komponist `Mozart` nur in der Anmerkung | Komponist in eine auswertbare Spalte bringen, sonst bleibt der Titel mehrdeutig |
| Box 5, `UAKUG/NIM_137` | Folio | `15-1` und `15-2` mit Bindestrich; die Objekttabelle schreibt `15_1` und `15_2` mit Unterstrich | Die Pipeline verbindet diese Zeilen deterministisch mit den vorhandenen Unterstrich-Objekten. Die Quellschreibung anhand der realen Folio-Notation prüfen und anschließend vereinheitlichen; aktuell geht dadurch keine Verknüpfung verloren |
| Box 1, `UAKUG/NIM_004` Folio 34, Zeile 867 | typ / name | Typ `ort, datum` mit Wert `06-09`, Rolle erscheinungsdatum, Anmerkung „ohne Jahr" | Die aktuelle Pipeline erhält den vollständigen Wert als neutrale Aussage und erzeugt daraus keinen Ort. An der Quelle prüfen, ob `06-09` einen Datumsrest bezeichnet. Bei bestätigter Datumsbedeutung als reine Datumsangabe mit der belegten Präzision erfassen |
| Box 5, `UAKUG/NIM_137` Folios 15_1 und 15_2 | typ / rolle | Partien stehen einmal als Kompositzeile `rolle, Vorname Nachname Sänger*in`, etwa `Froh, Gerhard Stolze`, und einmal als reine Rollenzeile, etwa `Froh` | Die aktuelle Pipeline erhält beide Quellzeilen als getrennte Aussagen. An der Vorlage prüfen, ob beide Zeilen verschiedene Aussagen tragen oder eine Erfassungsdublette bilden. Eine Zeile erst nach belegter Dublettenentscheidung entfernen |
| Box 2 | datenpunkt_id | Einstellige Kennungen `1.1` bis `1.4` in 63 Zeilen | Zweistellig schreiben, also `1.01`, sonst ist Beteiligung 01 nicht von 10 zu unterscheiden |
| Verknüpfungstabelle | Name | `Teatro Colon` ohne Akzent | Der Index führt `Teatro Colón` mit Akzent. Schreibung angleichen, sonst greift die Normdaten-Verknüpfung nicht |
| Verknüpfungstabelle | Ortsname | `bayreuth` (klein) und `Bayeuth` (Tippfehler, Box 5 Zeile 44 im Komposit `Bayeuth, 1951-08-04`) | Auf `Bayreuth` vereinheitlichen. `Bayeuth` steht heute als eigener Eintrag im Ortsregister der Anwendung |
| Box 3, `UAKUG/NIM_024`, Zeile 2, am 2026-09-09 bereitgestellter Export | name / rolle / anmerkung | Nur Signatur und Typ `dokument` sind ausgefüllt | Den gemeinten Dokumentwert anhand der Quelle ergänzen, falls eine Aussage erfasst werden soll. Die Rohzeile bleibt erhalten; die Pipeline meldet die unvollständige Erfassung und erzeugt daraus keinen Detailknoten oder zusätzlichen Treffer |
| Box 8, Zeile 2, am 2026-09-09 bereitgestellter Export | Signatur / Inhalt | Nur der unvollständige Signaturpräfix `UAKUG/NIM_` ist eingetragen | Als Erfassungsgerüst behandeln, bis Signatur und Inhalt belegt sind. Die Rohzeile bleibt erhalten und erzeugt keine Aussage |

### Werktitel in Kurzform, Dubletten im Werke-Register und fehlende Komponisten (2026-09-04)

Die Verknüpfungstabelle führt ähnliche Werktitel in mehreren Schreibungen, häufig einmal ausgeschrieben und einmal als Kurzform. Jede Schreibung bleibt im Werke-Register als eigene Quellnennung sichtbar. Eine Kurzform ohne eindeutigen Treffer im Werkindex erhält daraus keinen Komponisten und keine Wikidata-Kennung. Der Lauf vom 2026-09-04 zählte 188 Werknamen im damaligen Datensatz, davon 94 ohne Komponisten. Zehn dieser 94 trafen einen Indexeintrag ohne Komponisten, 84 trafen keinen Indexeintrag. Titelähnlichkeit belegt keine Werkidentität. Die folgenden Paare sind Prüfkandidaten für die Redaktion.

Die Kurzformen häufen sich in der Erschließung von `UAKUG/NIM_005` (Box 1, Zeilen 1006 bis 2904) und in einem Zeilenlauf zu `UAKUG/NIM_004` Folio 30 (Box 1, Zeilen 722 bis 738, dort Troubadour, Cosi fan Tutte, Zauberflöte, Tannhäuser, Meistersinger, Walküre). Zwei dieser Zeilen tragen in der Anmerkung `sic!` (Box 1, Zeilen 1280 und 1287), die Kurzform ist dort also bewusst nach dem Wortlaut der Vorlage erfasst.

| Kurzform (Belegstelle) | Ausgeschriebene Form (Belegstelle) | Ist-Wert | Zu prüfen |
|---|---|---|---|
| `Walküre`, 12 Dokumente, Box 1 Zeilen 737, 1273, 1433, Box 5 Zeilen 323, 1372 | `Die Walküre`, 6 Dokumente, Box 1 Zeile 3562, Box 2 Zeilen 44, 71 | zwei Registereinträge, die Kurzform ohne Komponisten | Werkidentität und Quellwortlaut prüfen |
| `Tristan`, 11 Dokumente, Box 1 Zeilen 1280, 1330, 1384 und weitere in NIM_005 | `Tristan und Isolde`, 44 Dokumente, Box 1 Zeilen 208, 248, 496 | wie vor | Werkidentität prüfen; die `sic!`-Schreibung in Zeile 1280 erhalten |
| `Rheingold`, 5 Dokumente, Box 1 Zeilen 1271, 1432, 1587 | `Das Rheingold`, 9 Dokumente, Box 2 Zeilen 24, 43, 70 | wie vor | Werkidentität und Quellwortlaut prüfen |
| `Meistersinger`, 6 Dokumente, Box 1 Zeilen 736, 1287, 1404 | `Die Meistersinger von Nürnberg`, 9 Dokumente, Box 1 Zeilen 349, 2992, 3242 | dazu `Die Meistersinger vin Nürnberg` in Box 5 Zeile 273 | Werkidentität prüfen; die `sic!`-Schreibung in Zeile 1287 erhalten |
| `Rosenkavalier`, 3 Dokumente, Box 1 Zeilen 1755, 1845, 2315 | `Der Rosenkavalier`, 2 Dokumente, Box 1 Zeile 804, Box 5 Zeile 897 | dazu `Der Rosenkawalier` | Werkidentität und mögliche Verschreibung prüfen |
| `Ring des Nibelungen`, 2 Dokumente, Box 1 Zeile 1777, Box 5 Zeile 402 | `Der Ring des Nibelungen`, 7 Dokumente, Box 4 Zeilen 41, 96, 169 | dazu `Der Ring des Niebelungen` | Werkidentität und mögliche Verschreibung prüfen |
| `Zauberflöte`, 2 Dokumente, Box 1 Zeilen 324, 731 | `Die Zauberflöte`, 1 Dokument, Box 1 Zeile 2993 | wie vor | Werkidentität und Quellwortlaut prüfen |
| `Junge Magd`, 1 Dokument, Box 1 Zeile 2627 | `Die junge Magd`, 1 Dokument, Box 1 Zeile 3518 | wie vor | Werkidentität und Quellwortlaut prüfen |
| `Cosi Fan Tutte` und drei weitere Schreibungen, 9 Dokumente, Box 1 Zeilen 326, 730, 1182, Box 2 Zeile 193 | `Così fan tutte`, 1 Dokument, Box 1 Zeilen 3362, 3363 | fünf Registereinträge; nur die Indexform trägt einen Komponisten | Werkidentität, Quellschreibungen und mögliche Verschreibungen prüfen |
| `Stabat Mater` Box 1 Zeile 1695, `Stabat mater` Box 1 Zeilen 859, 3528, 3529 | drei Werke gleichen Titels im Index | zwei Registereinträge, keiner auflösbar | Werkidentität über den jeweiligen Komponisten und die Quelle klären |
| `Elias`, 3 Dokumente, Box 1 Zeilen 1006, 2147, 2383 | `Elias, op. 70, MWV A 25`, 2 Dokumente, Box 1 Zeile 3523, Box 2 Zeile 295 | Kurzform trifft den Indextitel nicht | Werkidentität und Ansetzungsform anhand der Quelle klären |
| `Orpheus`, 2 Dokumente, Box 1 Zeilen 1516, 1727 | `Orpheus und Eurydike`, 5 Dokumente, Box 1 Zeilen 124, 136, 181 | wie vor | Werkidentität und Quellwortlaut prüfen |
| `Troubadour`, 4 Dokumente, Box 1 Zeilen 722, 1233, 1240 | `Der Troubadour`, 2 Dokumente, Box 2 Zeilen 157, 170 | beide Formen fehlen im Werkindex | Werkidentität und Komponist anhand der Quelle klären |
| `Tannhäuser`, 6 Dokumente, Box 1 Zeilen 410, 735, 1118 | Index führt `Tannhäuser und der Sängerkrieg auf Wartburg` | Kurzform trifft den Indextitel nicht | Werkidentität und Quellwortlaut prüfen |
| `Der Wildschütz`, 6 Dokumente, Box 1 Zeilen 3122, 3147, 3172 | Index führt `Der Wildschütz oder Die Stimme der Natur` | wie vor | Werkidentität und Quellwortlaut prüfen |

Ohne Entsprechung im Werkindex stehen daneben unter anderem `Figaro` (5 Dokumente), `IX. Beethoven` (5), `Don Carlos` (3), `Missa Solemnis` (3), `Titus` (3) sowie die Verschreibungen `Fallstaff`, `Lohegerin`, `Parisfal`, `Mozarts Requium`, `Howantschina` und `Bluebarts Castle` neben dem vorhandenen `Herzog Blaubart's Burg`.

Eine explizit erfasste Werkkennung `m3gim_id` kann belegte Identitäten verbinden. Vor jeder Zusammenführung ist zu prüfen, ob Kurzform und Indexform dasselbe Werk bezeichnen und ob der Komponist zur Quellnennung gehört. Bewusste Wiedergaben des Vorlagenwortlauts, darunter die beiden mit `sic!` gekennzeichneten Zeilen, bleiben unverändert erhalten. Eine zusätzliche redaktionelle Ansetzung braucht ein eigenes Feld oder eine explizite Kennung mit Quellenbeleg.

### Weitere Titeldubletten im Werke-Register (2026-09-05)

Zwei Dubletten zeigt das Werke-Register der Anwendung unmittelbar, und bei der ersten liegt die Dublette bereits im Werkindex selbst.

| Fundstelle | Feld | Ist-Wert | Zu tun |
|---|---|---|---|
| Werkindex Zeilen 27 und 48 | titel | `die Götterdämmerung` (W125) und `Götterdämmerung` (W40), beide Wagner, beide mit einer Waltraute-Partie | Identität anhand der Indexquelle prüfen. Bei bestätigter Dublette eine Ansetzung festlegen und beide Quellzeugen erhalten. Beide Zeilen tragen bisher keine Wikidata-Kennung |
| Verknüpfungstabelle, `Götterdämmerung` in 13 Zeilen (Box 1 Zeilen 247, 738, 1195 und weitere in NIM_005) gegen `Die Götterdämmerung` in 4 Zeilen (Box 2 Zeilen 72 und 122, Box 5 Zeilen 15 und 407) | name | zwei Schreibungen, die auf zwei Registereinträge laufen | Werkidentität und Quellwortlaut prüfen. Bei bestätigter Identität eine explizite Kennung ergänzen und beide Quellschreibungen erhalten |
| Verknüpfungstabelle, `Herzog Blaubarts Burg` in 8 Zeilen (Box 1 Zeilen 746, 1132, 1316 und weitere, Box 5 Zeile 880) gegen `Herzog Blaubart's Burg` in 3 Zeilen (Box 2 Zeilen 379, 386, 395) | name | zwei Registereinträge; nur die Apostrophform trifft den Werkindex, Zeile 50, W42, Bartók | Werkidentität und Quellwortlaut prüfen. Eine gemeinsame Indexkennung erst nach dieser Prüfung vergeben |

### Adresse als Ort im Ortsregister (2026-09-05)

Die Anwendung baut ihr Ortsregister aus den Ortsnamen der Verknüpfungstabelle. Eine Adresse steht dort deshalb als eigener Ort neben der Stadt, und die Belege verteilen sich auf zwei Einträge.

| Fundstelle | Feld | Ist-Wert | Zu tun |
|---|---|---|---|
| Box 1, `UAKUG/NIM_004` Folios 1 und 30 sowie `UAKUG/NIM_007` Folios 9 und 10, Box 2, `UAKUG/NIM_016` mit fünfzehn Zeilen | name | `Zürich, Zürichbergstrasse 104` in 19 Zeilen vom Typ `ort`, in den Rollen zielort, absendeort, empfangsort und erwähnt | Ortsnamen auf `Zürich` setzen und die Adresse in die Anmerkungsspalte nehmen. Eine Adresse ist eine Angabe am Dokument und kein Eintrag des Ortsindex |

### Rollen ohne Werkbezug und abweichende Partienschreibung (2026-09-04)

Bei Objekten mit mehreren Werken stehen Werke und Bühnenrollen als zwei getrennte Zeilenläufe, sodass keine Rolle einem Werk zuzuordnen ist. `UAKUG/NIM_004` Folio 10 führt in Box 1 zwei Werke (Zeilen 247 und 248) und fünfundzwanzig Rollenzeilen (Zeilen 249 bis 273), deren Partien aus mehreren Opern stammen. Dass es anders geht, zeigt `UAKUG/NIM_022` Folio 1_1. Dort verbindet `datenpunkt_id` in Box 2 jedes Werk mit Partie, Terminen und Gage (Zeilen 6 bis 30), die Anwendung wertet das noch nicht aus. Die Rollenspalte nennt nur die Partie der Sängerin und nie die übrige Besetzung, und die Anwendung zeigt solche Rollen deshalb als Chips ohne Werk. Zu tun ist ein Werkbezug je Rollenzeile, etwa über die Beteiligungskennung `datenpunkt_id`, die dafür bereits vorgesehen ist.

| Fundstelle | Feld | Ist-Wert | Zu tun |
|---|---|---|---|
| Box 2, `UAKUG/NIM_022` Folio 1_1, Zeile 25, gegen Werkindex Zeile 31 | name | Rollenzeile `Magdalena` zum Werk `Die Meistersinger von Nürnberg`, dessen Indexzeile die Partie `Magdalene` schreibt | Eine Schreibung wählen. Die Verarbeitung gleicht nicht unscharf ab, die Abweichung bleibt als zwei Partien stehen. Der Werkindex führt beide Formen selbst, Zeile 31 `Magdalene` und Zeile 80 `Magdalena` am Kurztitel `Meistersinger` |

### Veranstaltung als Person geführt (2026-09-03)

| Fundstelle | Feld | Ist-Wert | Zu tun |
|---|---|---|---|
| Box 1, `UAKUG/NIM_003` Folio 1_1, Zeile 2 | typ / name | Typ `person` für `Sommerkurse Deutsches Musikinstitut für Ausländer`, Rolle `adressat:in` | Der Akteur ist eine Veranstaltung. In den Organisationsindex überführen und den Typ auf `institution` setzen. Solange er im Personenindex steht, erscheint er im Bestand mit dem Personensymbol. Sobald das Modell eine Veranstaltung kennt, gehört er dorthin |

### Verknüpfungszeilen mit dem Typ `Aktivität` (2026-09-03)

Sechs Zeilen tragen den Typ `Aktivität`, ihre Rollenspalte ist leer. Sie erreichen die Anwendung als Angaben ohne nähere Zuordnung, mit dem erfassten Typ und Wert. Dasselbe gilt für den Typ `dokument`. Eine fachliche Untergliederung oder Bündelung nimmt die Pipeline nicht vor.

| Fundstelle | Feld | Ist-Wert | Zu tun |
|---|---|---|---|
| Box 2, `UAKUG/NIM_022` Folio 1_1 Zeile 20 und Folio 3 Zeile 39, `UAKUG/NIM_023` Folio 1_1 Zeile 50, Folio 2 Zeile 288, Folio 4 Zeile 116 und Folio 11 Zeile 210 | typ | `Aktivität` mit den Namen `Bayreuther Festspiele`, `Auftrittsreihe in Neapel`, `Bayreuther Festspiele 1953`, `Rundfunkaufnahme Radio Italiana Rom`, `Engagement Teatro di San Carlo` und `Engagement Theatre Municipale de Lausanne` | Die sechs Angaben sind als neutrale Aussagen erhalten. Für eine strukturierte Nutzung ist anhand der Quelle zu entscheiden, ob sie Aktivitäten, Auftrittsbündel oder einen anderen Gegenstand bezeichnen. Eine Umstellung auf einen bestehenden Typ setzt diese Entscheidung voraus |

### Datum in der Ortsspalte (2026-09-05)

Das Komposit `ort, datum` verlangt getrennt erkennbare Orts- und Datumsbestandteile. Ein untrennbarer Einzelwert bleibt als Angabe ohne nähere Zuordnung erhalten. Ein Wert, der nur ein Datum enthält, erzeugt keinen Ortsnamen und geht in keine Ortszählung ein. Der jahrlose Fall auf Folio 34 steht bereits oben in der Tabelle, hier folgt der zweite.

| Fundstelle | Feld | Ist-Wert | Zu tun |
|---|---|---|---|
| Box 1, `UAKUG/NIM_004` Folio 15, Zeile 408 | typ / name | Typ `ort, datum` mit Wert `1956-11-21`, Rolle erscheinungsdatum | Die aktuelle Pipeline erhält den Wert als neutrale Aussage und erzeugt keinen Ort. An der Quelle prüfen, ob ausschließlich das Datum gemeint ist. Bei Bestätigung auf eine reine Datumszeile umstellen |

### Spielstätten und Regionen als Ort erfasst (2026-09-05)

Der Ortsindex führt Städte. Die Verknüpfungstabelle trägt daneben Spielstätten, Häuser und Regionen im Typ `ort`, und die Anwendung baut ihr Ortsregister aus dieser Spalte. Beide Klassen erscheinen dort deshalb als eigenständige Orte, keine von ihnen löst gegen den Ortsindex auf, und keine trägt Koordinaten, sodass sie auf der Karte in der Sektion „Ohne Kartenpunkt" stehen statt auf ihr. Die Belege verteilen sich zugleich auf zwei Einträge, einmal auf die Stadt und einmal auf das Haus. Der Befund entspricht dem Adressfall `Zürich, Zürichbergstrasse 104` weiter oben.

| Fundstelle | Feld | Ist-Wert | Zu tun |
|---|---|---|---|
| Box 1, `UAKUG/NIM_007` Folio 1 (Zeile 2929) | typ / name | `Bayerische Staatsoper` als Typ `ort`, Rolle erwähnt | An der Quelle prüfen, ob Haus, Betrieb oder Ortsangabe gemeint ist. Eine zusätzliche Stadtangabe braucht einen eigenen Quellenbeleg |
| Box 1, `UAKUG/NIM_004` Folio 6 (Zeile 135) | typ / name | `Prinzregententheater` als Typ `ort`, Rolle auffuehrungsort | An der Quelle prüfen, ob Spielstätte und Stadt getrennt erfasst werden können. Box 7 Zeile 15 führt die Form `München, Prinzregententheater`; diese andere Zeile belegt keine Ergänzung für Zeile 135 |
| Box 6, `UAKUG/NIM_142` Folio 28 (Zeile 392) | typ / name | `Theatre de la Monnaie` als Typ `ort`, Rolle Empfang | An der Quelle prüfen, ob Haus, Betrieb oder Ortsangabe gemeint ist. Der Organisationsindex führt `Theatre Royal de la Monnaie`; Namensähnlichkeit allein belegt keine Identität |
| Box 1, `UAKUG/NIM_007` Folio 8 (Zeilen 3013 bis 3019) | typ / name | `Palais Pallavicini`, `Palais Schwarzenberg`, `Palais Auersberg`, `Palais Palffy`, `Palais Lobkowitz`, `Palais Rasumofsky` und `Hofburg` als Typ `ort` | Die Granularität anhand der Quelle prüfen. Gebäudeangaben erhalten; eine zusätzliche Stadtangabe nur mit Quellenbeleg erfassen |
| Box 1, `UAKUG/NIM_004` Folio 9 (Zeile 205) | typ / name | `Italien` als Typ `ort`, Rolle auffuehrungsort | Ein Land ist kein Ort des Ortsindex. Die konkrete Stadt eintragen oder die Angabe in die Anmerkung nehmen |
| Box 7, `UAKUG/NIM_016` Folio 2 (Zeilen 20 und 21) | typ / name | `Südfrankreich` und `Norditalien` als Typ `ort`, Rolle auffuehrungsort, Anmerkung „Erwähntes Sendegebiet der Radiosendung" | Regionen sind keine Orte des Ortsindex. Das Sendegebiet gehört in die Anmerkung, der Ort bleibt der Sendeort |
| Box 1, `UAKUG/NIM_005` Folio 23 (Zeile 2155) | typ / name | `Vertrag` als Typ `ort`, Rolle vertragsort | Kein Ortsname. Zeile korrigieren oder leeren |

### Schreibdublette Ottobeuern und Ottobeuren (2026-09-05)

| Fundstelle | Feld | Ist-Wert | Zu tun |
|---|---|---|---|
| Box 1, `UAKUG/NIM_005` Folio 21 (Zeile 1911) und Box 2, `UAKUG/NIM_016` Folio 14 (Zeile 340) | Ortsname | `Ottobeuern` gegen `Ottobeuren` in Box 2 Zeilen 344 und 358 | Auf `Ottobeuren` vereinheitlichen, das ist die Form des Ortsindex. Die beiden Schreibungen stehen heute als zwei Einträge im Ortsregister, und `Ottobeuern` trägt weder Kennung noch Koordinaten |

### Namensformen und Rollen aus der Abnahmelektüre vom 2026-11-18 (geprüft 2026-12-09)

| Fundstelle | Feld | Ist-Wert | Zu tun |
|---|---|---|---|
| Box 1, `UAKUG/NIM_007` Folio 2 (Zeile 2946), `UAKUG/NIM_11` Folio 13 (Zeile 3536); Folio 18 und 19 (Zeilen 3582, 3592) | name | `Taubmann, Martin Hugo` und `Taubman, Martin` neben der Indexform `Taubman, Martin Hugo` (Personenindex P241, „Agent Wien“, etwa Box 1 Zeilen 2985, 3351, Box 2 Zeile 353) | Auf die Indexform vereinheitlichen, sofern die Quelle dieselbe Person nennt. Die Zeilen 3582 und 3592 tragen die Rolle `agent:in` wie P241. Jede Schreibform erscheint heute als eigene Person im Register |
| Box 1, `UAKUG/NIM_007` Folio 2 (Zeile 2955) | name | `Taubmann, Frau` gegen die Indexform `Taubman, Frau` (P240) | Auf die Indexform vereinheitlichen |
| Box 1, `UAKUG/NIM_004` Folio 22 (Zeile 534) und Folio 23 (Zeile 542); Personenindex P268 | name | `Cox, Warren` gegen `Warren, Cox`; der Index führt nur `Warren, Cox` („Agent?“). Die Objekttitel (Objekttabelle Zeilen 63 und 64) nennen den Adressaten `Cox` | Namensfolge anhand der Briefe prüfen. Ist `Cox` der Nachname, Index und Zeile 542 auf `Cox, Warren` setzen |
| Box 1, `UAKUG/NIM_004` Folio 23 (Zeile 541) | rolle | `Malaniuk, Ira` als `adressat:in`, der Objekttitel lautet „Brief von Ira Malaniuk an Cox“ | Rolle am Brief prüfen, vermutlich `verfasser:in` wie in Folio 22 (Zeile 533) |
| Box 5, `UAKUG/NIM_137` Folio 12_9 (Zeile 853) | typ | `institution` mit dem Namen `Bayreuth` | Prüfen, ob der Ort oder die Festspiele gemeint sind, und Typ oder Namen entsprechend setzen. Der Eintrag steht heute als Institution `Bayreuth` neben dem Ort |

Die Kurzform `Tristan` neben `Tristan und Isolde` ist oben unter den Werktiteln in Kurzform geführt; die Abnahmelektüre bestätigt diesen Punkt.

### Prüfung der Verknüpfungen am 12.12.2026

Die Zeilennummern beziehen sich auf die importierten CSV-Dateien. Die Live-Tabelle hat stellenweise eine andere Reihenfolge und einen anderen Umfang.

| Fundstelle | Feld | Befund und Prüfung |
|---|---|---|
| Box 1, Zeile 3352, `UAKUG/NIM_11`, Folio 1 | name | Das Namensfeld endet mit Komma und Leerzeichen. Am Brief prüfen, ob ein Vorname belegt ist. |
| Box 4, Zeile 310, `UAKUG/NIM_073`, Folio 33_1_3 | name | Der Vorname beginnt mit zwei Großbuchstaben. Schreibweise prüfen. Die längere Namensform in Zeile 88 allein belegt keine Personenidentität. |
| Box 6, Zeile 2, `UAKUG/NIM_139`, Folio 104 | rolle | Bei gleicher Person steht im Import `Komponist:in`, im Google Sheet `sänger:in`. Die Rolle am Dokument prüfen. |

## Personenindex (`M3GIM-Personenindex.xlsx`)

| Fundstelle | Feld | Ist-Wert | Zu tun |
|---|---|---|---|
| Kopfzeile, Namensspalte **[Kopfzeile]** | Spaltentitel | leer | Kopftitel für die Namensspalte setzen |
| Zeilen 217 und 218 | ganze Zeile | `Malaniuk, Ira` zweimal, Zeile 218 ohne Kennung | Anhand der Indexquelle prüfen, ob beide Zeilen dieselbe Person bezeichnen. Zeile 218 darf P139 und Q94208 nur bei belegter Identität übernehmen |
| Zeilen 436 und 437 | ganze Zeile | `Zimmermann, Erika` zweimal, Zeile 437 ohne Kennung | Identität anhand der Indexquelle prüfen und erst bei bestätigter Dublette zusammenführen |
| (entfallene Zeile) | ganze Zeile | `Zimmermann, Wolfram` fehlt gegenüber dem Vorexport | Prüfen, ob die Streichung beabsichtigt war |
| Zeile 456 | m3gim_id | `Weber, Ludwig` ohne Kennung | Kennung nachtragen, im Vorexport war es P269 |
| Zeilen 226 und 216 | ganze Zeile | `Maykut, Erich` (P146) und `Majkut, Erich` (P138) als zwei Personen | Identität und Namensform anhand der Quelle prüfen. Erst bei bestätigter Identität zusammenführen |
| Zeile 56 | name | `Dermotas, Anton` | Genitiv-s aus dem Fließtext, auf `Dermota, Anton` |
| Zeile 80 | name | `Felberma-Yers, Anny` | auf `Felbermayer, Anny` prüfen und korrigieren |
| Zeile 139 | name | `Hurshells, Edmund` | Genitiv-s entfernen, auf `Hurshell` prüfen |
| Zeile 212 | name | `Lustigs, Rudolf` | auf `Lustig, Rudolf` |
| Zeile 276 | name | `Preys, Hermann` | auf `Prey, Hermann` |
| Zeile 45 | name | `Caridis, Militades` | auf `Caridis, Miltiades` |
| Zeile 113 | name | `Hasse, Johann Asolph` | auf `Adolph` |
| Zeile 314 | name | `Scheenerger, Hansheinz` | auf `Schneeberger, Hansheinz` |
| Zeile 257 | name | `Otto van Rohr` | auf `Rohr, Otto von`, Ansetzungsform Nachname zuerst |
| Zeile 46 | name | `Cesare, curzi` | Namensfolge vertauscht, auf `Curzi, Cesare` |
| Zeile 189 | name | `Kurt, Kuhlmann` | Namensfolge vertauscht, auf `Kuhlmann, Kurt` |

Die Genitiv-s-Namen der Zeilen 56, 80, 139, 212 und 276 stammen aus einer Tannhäuser- und einer Capriccio-Rezension, in der die flektierte Fließtextform als Ansetzung übernommen wurde.

## Organisationsindex (`M3GIM-Organisationsindex.xlsx`)

| Fundstelle | Feld | Ist-Wert | Zu tun |
|---|---|---|---|
| Kopfzeile, Namensspalte **[Kopfzeile]** | Spaltentitel | `Claredon` statt eines Titels | Die Organisation `Claredon` in eine Datenzeile setzen, Kopftitel eintragen |
| Zeile 59 | name | `Plattenevrlag Decca` | auf `Plattenverlag Decca` |
| Zeile 60 | name | `Plattenverlag Philipps` | auf `Philips` |
| Zeile 91 | name | `Wiener Staatopernchor` | auf `Wiener Staatsopernchor` |
| Zeilen 42 und 43 | ganze Zeile | `Musikverein für Steiermark` (O68) und `Musikverein Graz` (O27) | Identität anhand der Indexquelle prüfen und erst bei bestätigter Dublette zusammenführen |
| Zeilen 55 und 73 | ganze Zeile | `Opernhaus Zürich` (O36) und `Stadttheater Zürich` (O49) | Institution, Gebäude und historischen Zeitraum prüfen; nur belegte Identitäten zusammenführen |
| Zeilen 44 und 45 | ganze Zeile | `National Artists Corporation` zweimal (O28, O29) | Identität anhand der Indexquelle prüfen und erst bei bestätigter Dublette zusammenführen |
| (weitere Paare) | ganze Zeile | `Staatsoper Wien` und `Wiener Staatsoper`, `Stadttheater Graz` und `Oper Graz`, `Staatsoper München` und `Bayerische Staatsoper` | Je Paar Institution, Gebäude und historischen Zeitraum prüfen. Nur belegte Identitäten zusammenführen |

## Ortsindex (`M3GIM-Ortsindex.xlsx`)

| Fundstelle | Feld | Ist-Wert | Zu tun |
|---|---|---|---|
| Kopfzeile, erste Spalte **[Kopfzeile]** | Spaltentitel | `Turin` statt `m3gim_id` | Turin steht zusätzlich als eigene Datenzeile (Zeile 40), ist also doppelt. Kopftitel setzen, Dublette prüfen |

## Werkindex (`M3GIM-Werkindex.xlsx`)

| Fundstelle | Feld | Ist-Wert | Zu tun |
|---|---|---|---|
| Kopfzeile **[Kopfzeile]** | Spaltentitel | `Rossini, Gioachino` und `Barber, Samuel` stehen in der Kopfzeile | Zwei Komponisten sind in der Kopfzeile gefangen. Kopftitel setzen, die Werke als Datenzeilen anlegen |
| Zeile 31 | wikidata_id | `Die Meistersinger von Nürnberg` trägt `Q190891` (eine Zahl) | Prüfen und auf die Oper setzen, belegt wäre `Q465540` |
| Zeile 57 | wikidata_id | `Julius Cäsar` trägt `Q729645` (ein Musikalbum) | Händels Giulio Cesare, belegt wäre `Q875563` |
| Zeile 91 | wikidata_id | `Orfeo ed Euridice` trägt `Q309823` (ein Konzept) | belegt wäre `Q723776` |
| Zeile 85 | titel | `Missa in angustijs` | auf `Missa in angustiis` |
| Zeile 8 | titel | `Apparebit reppentina Dies` | auf `repentina` |
| Zeile 98 | titel | `Quintett für Klavier und Schteichquartett` | auf `Streichquartett` |
| mehrere Zeilen | komponist | `Beethoven, Ludwig van` und `Beethoven, Ludwig von` als zwei Schreibweisen, die 9. Sinfonie unter beiden | Auf `van` vereinheitlichen |
| Zeilen zu W97, W113, W124 | titel / komponist | `Requiem` dreimal (Mozart, Hindemith, Verdi) | Kein Fehler an sich, aber eine Verknüpfung nur über den Titel ist nicht auflösbar. Komponist stets mitführen |
| Zeilen zu W80, W120, W121 | titel / komponist | `Stabat mater` dreimal (ohne Angabe, Pergolesi, Rossini) | wie vor, dem titellosen Eintrag den Komponisten geben |
| Zeilen zu W64, W73, W93 | komponist | leer, Anmerkung `Ukrainisches Lied` | Komponist ergänzen, sonst nicht identifizierbar |

## Gesamtprüfung vom 29. Dezember 2026

LLM-Agenten haben alle Tabellen vollständig ausgezählt und die Fundstellen verglichen. Kein Original wurde eingesehen, die Vorschläge sind am Dokument zu prüfen. Die Zeilennummern gelten für die CSV-Fassung vom 12. Dezember 2026 im Repository und zählen die Kopfzeile mit. In den Online-Tabellen können sie abweichen, dort hilft die Suche nach Signatur, Folio und Ist-Wert. Zu Box 7 gab es im Dezember kein Online-Blatt. Schreibvarianten einzelner Namen und die Punkte mit niedriger Schwere stehen in [full-review-2026-12-29.md](full-review-2026-12-29.md), Abschnitt D.

### Zuerst zu klären

| Fundstelle | Feld | Ist-Wert | Zu tun |
|---|---|---|---|
| Verknüpfungen zu `UAKUG/NIM_134` Folios 4_31, 4_33, 4_35 | ganze Zeilen | Die Online-Objekttabelle führt die drei Folios seit dem Herbst 2026 samt Verknüpfungen als `erledigt`. Weder die Online-Verknüpfungen noch die gelieferten CSV-Dateien enthalten Zeilen dazu. Der Online-Personenindex hat 47 neue Einträge, die in keiner Verknüpfung vorkommen, viele davon Mitwirkende dieser Festwochen | Die Tabelle suchen, in der diese Zeilen erfasst wurden, und liefern |
| Online-Tabelle `M3GIM-Verknüpfungen` | Fassung | Box 1, 2 und 5 zeigen im Wesentlichen den Stand vom Juni 2026. Die CSV-Dateien vom August und September sind neuer und umfangreicher | Festlegen, in welcher Tabelle künftig erfasst wird |
| Ortsindex Zeilen 27 und 28, `Stuttgart` | Zeile | Zweimal eingetragen (L26 und L27) | Eine Zeile behalten. Solange beide stehen, erscheint Stuttgart nicht auf der Karte, auch wenn die Wikidata-Zuordnung freigegeben ist |
| Box 5, Zeilen 441 bis 711, `UAKUG/NIM_137` Folios 7_1, 7_29, 8_1, 8_30, 9_1, 9_27, 10_1, 10_27, 11_1, 11_21 | Folio | 271 Zeilen zu Bayreuth 1953, überwiegend Besetzungen. Die Objekttabelle führt nur die Hefte 7 bis 11 (Zeilen 720 bis 724) | Prüfen, ob die Folios eigene Objektzeilen brauchen oder die Verknüpfungen auf die Hefte zeigen sollen, und danach ergänzen oder berichtigen. Bis dahin fehlen die Besetzungen in der Anwendung |
| Personenindex, Kennungen P286 bis P296 | m3gim_id | Jede Kennung steht bei zwei oder drei Einträgen. P286 Zeilen 173, 435. P287 Zeilen 112, 436. P288 Zeilen 54, 438. P289 Zeilen 47, 167, 302. P290 Zeilen 32, 126, 198. P291 Zeilen 103, 175, 351. P292 Zeilen 160, 241. P293 Zeilen 30, 39, 181. P294 Zeilen 114, 171, 187. P295 Zeilen 46, 229, 325. P296 Zeilen 116, 261 | Jeder Person eine eigene Kennung geben |
| Werkindex, Zeilen 64 und 69 | m3gim_id | W53 zweimal, `Le chant de la Terre` und `Lied von der Erde`. Zeile 70 führt `Lieder von der Erde` als W126 | Prüfen, ob dasselbe Werk gemeint ist, dann eine Zeile behalten |
| Objekttabelle Zeile 306, `UAKUG/NIM_050` | entstehungsdatum | `1949-01-01/1965-12-31` wie Zeile 305 | Die Beschreibung im Archivverzeichnis nennt den 27.07.1956 |
| Objekttabelle Zeile 320, `UAKUG/NIM_064` | entstehungsdatum | `1953-11-14` wie Zeile 319 | Titel nennt einen Abend am 21.02.1961 |
| Objekttabelle Zeile 395, `UAKUG/NIM_092` | entstehungsdatum | `1989-12-19/1998-08-25` wie Zeile 394 | Titel nennt den 06.05.1999 |
| Objekttabelle Zeile 434, `UAKUG/NIM_131` | entstehungsdatum | `1999-06-01` wie Zeile 433 | Titel nennt den 12./13.08.2000 |
| Objekttabelle Zeilen 407 und 435, `UAKUG/NIM_104` und `UAKUG/NIM_132` | entstehungsdatum | gleich der Vorzeile | Am Dokument prüfen. Bei den vier Fällen darüber ist schon das Datumsfeld des Archivverzeichnisses falsch |
| Objekttabelle Zeile 673, Folio 100 | archivsignatur | `UAKUG/NIM_135`, die 36 Seiten in den Zeilen 674 bis 709 haben `UAKUG/NIM_136` | Signatur auf `UAKUG/NIM_136` prüfen, das Archivverzeichnis nennt das Heft dort |
| Box 5 Zeilen 358 bis 376 und 344, Box 1 Zeile 644 | Signatur und Folio | In Zeile 358 fehlt die Signatur, in den Zeilen 359 bis 376 fehlen Signatur und Folio, in den beiden anderen fehlt das Folio. Die Angaben hängen dadurch am ganzen Konvolut | Vermutlich Folio 13, Folio 1 und ein Folio von `UAKUG/NIM_004` |
| Box 1 Zeilen 3428 und 3451, Box 2 Zeile 199, Box 6 Zeile 8 | name | `Malnaiuk`, `Maklaniuk`, `Malaiuk`, `Malniuk` | Auf `Malaniuk, Ira`, sofern nicht die Vorlage so schreibt |

### Daten, die sich widersprechen

| Fundstelle | Ist-Wert | Zu tun |
|---|---|---|
| Box 1 Zeile 203 gegen Objekttabelle Zeile 50 | `1964-01-08` gegen `1954-01-08`, Premiere in Zeile 206 am `1954-01-07` | vermutlich 1954 |
| Box 2 Zeile 254 gegen Objekttabelle Zeile 220 | `1963-08-29` gegen `1962-08-29` | vermutlich 1962 |
| Box 2 Zeilen 346, 347 gegen 355, 356 | Aufführung und Generalprobe am 21. und 22. Juni 1958 vertauscht | an beiden Briefen prüfen |
| Box 1 Zeilen 408 und 436, Box 2 Zeile 382, Box 5 Zeilen 352, 395, 432 | weichen von der Objekttabelle oder voneinander ab | am Dokument prüfen |
| Box 1 Zeile 2650 | `1965-02-29` gibt es nicht | korrektes Datum eintragen |
| Box 6 Zeilen 40 bis 42 | `1956-5-13`, `1956-5-12`, `1956-5-11` | Monat zweistellig schreiben |
| Objekttabelle Zeilen 128, 210, 313 | Titel und Datum passen nicht zusammen | am Dokument prüfen |
| Objekttabelle Zeilen 106, 215, 242, 285, 329 | Zeitraum des Konvoluts schließt eigene Seiten aus | Zeitraum anpassen |

### Personen, Rollen und doppelte Erfassung

| Fundstelle | Ist-Wert | Zu tun |
|---|---|---|
| Box 2 Zeilen 215 bis 231 und Box 7 Zeilen 3 bis 31 | `UAKUG/NIM_016` Folio 1 und 2 zweimal mit abweichendem Inhalt | Eine Erfassung behalten |
| Box 5 Zeilen 253, 345, 360 | Karajan, Richard Wagner und Wieland Wagner als `sänger:in` | Rollen prüfen |
| Box 5 Zeilen 470, 486, 490, 495 | Besetzung des Rheingold vom 25. Juli 1953 weicht von der dokumentierten Scanprüfung ab | am Programm prüfen, siehe [bayreuth-1953-source-analysis.md](bayreuth-1953-source-analysis.md) |
| Box 1 Zeilen 623 und 2965 | Person ohne Namen | Namen ergänzen oder Zeile entfernen |
| Personenindex Zeilen 8/9, 31/32, 63/64, 74 bis 76, 77 bis 79, 115/116, 122/123, 125/126, 132 bis 134, 154/155, 182/183, 199 bis 201, 240/241, 247/248, 255/256, 270/271, 272 bis 274, 335/336, 352/353, 371/372, 381/382, 389/390, 397/398, 405 bis 407, 428/429 | gleicher Name in mehreren Zeilen | Bei bestätigter Identität zusammenführen, die Zeile mit Kennung behalten |
| Personenindex Zeilen 170, 203, 308, 438 | Königin von Belgien als Sängerin, `K` als Wikidata-Kennung, `Sängerin` als Name, kein Name | Zeilen berichtigen |
| Werkindex Zeilen 73, 108, 135 bis 139 | Komponist `Requiem`, kein Komponist, kein Titel | Zeilen berichtigen |
| Organisationsindex Zeilen 74 und 108, Ortsindex Zeilen 27 und 28 | Stuttgarter Nachrichten in Neapel, Zeile ohne Namen, Stuttgart zweimal | Zeilen berichtigen |

## Als bearbeitet geführte Objekte ohne Verknüpfung (2026-09-03)

Diese Objekte sind als `abgeschlossen` oder `begonnen` geführt, haben aber keine Verknüpfung. Die Anwendung zeigt nur verknüpfte Dokumente, deshalb fehlen sie in jeder Ansicht. Zu entscheiden ist je Signatur, ob Verknüpfungen nachzutragen sind oder der Bearbeitungsstand auf `zurueckgestellt` gehört. Stand der Liste ist der 29. Dezember 2026.

- `UAKUG/NIM_001` und `UAKUG/NIM_002`
- `UAKUG/NIM_005` Zeile mit dem Folio-Wert `folio`
- `UAKUG/NIM_007` Folio 5. Die acht Seiten 5_1 bis 5_8 sind verknüpft und erscheinen, nur das Blatt selbst hat keine Angaben.
- `UAKUG/NIM_022` Folio 1_2
- `UAKUG/NIM_023` Folios 1_2 und 1_3
- `UAKUG/NIM_043` Folio 2
- `UAKUG/NIM_073` Folio 30_2
- `UAKUG/NIM_134` Folios 3, 4_31, 4_33 und 4_35
- `UAKUG/NIM_135` Folios 2 und 100
- `UAKUG/NIM_137` Folios 3, 12_2, 12_3 und 12_11
- `UAKUG/NIM_137` Folios 7 bis 11. Hier gibt es Verknüpfungen, sie zeigen aber auf fehlende Unterfolios.
- `UAKUG/NIM_139` Folio 109
- `UAKUG/NIM_168` Folio 2. Auch hier zeigen die Verknüpfungen auf fehlende Unterfolios, nämlich 2_1 bis 2_3.

## Strukturelle Formatprüfungen (einmalig, betreffen die Tabellenstruktur)

Diese Punkte betreffen das Tabellenformat, nicht einzelne Fehlwerte. Jeder erledigte Punkt erlaubt den Abbau einer defensiven Sonderbehandlung in der Verarbeitung.

- Saubere Kopfzeilen in Organisations-, Orts- und Werkindex einfügen (heute wird die erste Datenzeile als Kopf gelesen, die vier oben unter [Kopfzeile] genannten Datenwerte gehen dabei verloren). Der Schaden im Ortsindex lässt außerdem eine Zuordnung als geprüft erscheinen, die es nicht ist, weil beim Eintrag `Frankfurt` eine Erfassungsnotiz als Wikidata-Spalte gelesen wird; belegt wäre Q1794.
- Namensspalten-Kopfzeile im Personenindex einfügen.
- Bearbeitungsstand als Dropdown mit den kanonischen Werten `abgeschlossen`, `begonnen`, `zurueckgestellt` konfigurieren.
- Datumsangaben mit ihrer belegten Präzision in den unterstützten Formen erfassen, darunter `YYYY`, `YYYY-MM`, `YYYY-MM-DD` und `YYYY/YYYY`. Gemischte Orts- und Datumswerte nach Quellenprüfung in getrennte Aussagen überführen; der ursprüngliche Wortlaut bleibt als Quellwert erhalten.
- Bei Komposit-Einträgen `ort, datum` anhand der Quelle prüfen, welchen Bestandteil die Rolle beschreibt. Eine Datumsrolle nur dann dem Datum zuordnen, wenn diese Bedeutung belegt ist.
- Stabilen Folio-Spaltennamen in der Objekttabelle festlegen (aktuell `folio nr`).
- Sammel-Zeilen anhand der Quelle als Aussagen zum Konvolut oder zu einem einzelnen Folio klassifizieren. Belegte Sammelaussagen erhalten und eine Folio-Nummer nur für ein tatsächlich bezeichnetes Folio vergeben.
- `Beethoven, Ludwig von` im Werkindex auf `van` vereinheitlichen (siehe oben).
- Zellen mit dem Literalwert `Folio` anhand der Quelle auf ihre Granularität prüfen. Eine konkrete Folio-Nummer nur bei vorhandenem Beleg eintragen; Sammelaussagen auf der dafür vorgesehenen Ebene erhalten.
- Eine einheitliche Kopfzeile mit benannter `archivsignatur`-Spalte über alle Box-Blätter, oder die Boxen zu einem Verknüpfungs-Blatt zusammenführen (die Verarbeitung liest sie ohnehin als Einheit).
- Organisations- und Ortsnennungen nach geprüfter Identitätsentscheidung über die Index-Kennung `m3gim_id` führen. Die ausgeschriebene Quellform bleibt erhalten. Eine Kennung verbindet nur belegte Identitäten; gleiche oder ähnliche Namen reichen dafür nicht aus.

## Bereits behoben, nicht mehr zu bearbeiten

- Der Tippfehler `Requium` im Werkindex ist korrigiert, alle Requiem-Zeilen sind sauber geschrieben.
- In Box 5 steht kein Datum mehr in der Folio-Spalte.
- `UAKUG/NIM_073` Folio 5, `UAKUG/NIM_142` Folio 20 und `UAKUG/NIM_168` Folio 2 führen in der CSV die Monatsangaben `1956-10`, `1954-12` und `1990-12` (geprüft am 29. Dezember 2026).

## Nicht auf dieser Liste

Fehler des automatischen Wikidata-Abgleichs werden nicht in der Erfassung behoben, sondern in einem Abgleichlauf. Behoben sind dort bereits New York als Stadt statt Bundesstaat, mehrere Personen-Fehlzuordnungen und die nullwertigen Datumsangaben. Offen bleiben dort unter anderem die Granularität bei Perchtoldsdorf und Madrid und Hindemiths Requiem, das auf die liturgische Gattung statt auf das Werk zeigt.

## Zur Herkunft der Befunde

Stand der ersten Prüfung 2026-09-01, gegen den Datenstand vom 2026-08-31 plus den CSV-Export vom 2026-09-01. Ergänzt am 29. Dezember 2026 um die Ergebnisse der [Gesamtprüfung](#gesamtprüfung-vom-29-dezember-2026).

Wirkungsangaben zur Pipeline wurden am 2026-09-09 gegen den E-301-Datenstand geprüft. Historische Bestandszahlen in dieser Liste beziehen sich weiterhin auf den jeweils genannten älteren Datenstand. Korrekturen an Namen, Typen und Zuordnungen setzen einen Quellen- oder Identitätsbeleg voraus. Der aktuelle Datenstand bewahrt auch nicht modellierte Angaben als neutrale Aussagen, sofern ihre Signatur und ihr Folio ein vorhandenes Objekt auflösen.

Diese Liste führt nur Fehler, die in den Erfassungstabellen selbst zu beheben sind. Fehler des automatischen Wikidata-Abgleichs stehen nicht hier, sie werden in einem eigenen Abgleichlauf korrigiert.
