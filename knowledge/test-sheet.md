---
title: Prüfblatt für Version 0.9
project:
  name: M³GIM
  repository: https://github.com/DigitalHumanitiesCraft/m3gim
status: draft
language: de
version: 0.9
created: 2026-12-29
updated: 2026-12-29
authors: [Christopher Pollin]
generated-with: Claude Code
method:
  name: Promptotyping
  url: https://lisa.gerda-henkel-stiftung.de/digitale_geschichte_pollin
related: [research-framework, plan, specification]
---

# Prüfblatt für Version 0.9

Mit diesem Blatt prüfen Sie, ob sich mit der Anwendung forschen lässt. Geprüft wird die Anwendung, nicht Ihr Wissen. Wenn Sie an einer Stelle nicht weiterkommen, ist das ein Ergebnis. Notieren Sie, wo es war, und gehen Sie zur nächsten Aufgabe.

Öffnen Sie https://dhcraft.org/m3gim an einem Rechner mit großem Bildschirm. Halten Sie vor dem Beginn das Datum fest, das erscheint, wenn der Mauszeiger auf der Dokumentzahl links oben steht. Die Lösungen stehen getrennt im [Plan](plan.md#source-backed-task-samples), bitte erst danach lesen.

Drei Dinge gelten für alle Aufgaben. Die Anwendung zeigt nur Dokumente, zu denen schon Verknüpfungen erfasst sind. Stehen ein Ort, eine Person und ein Werk im selben Dokument, belegt das noch keinen gemeinsamen Auftritt. Dokumente ohne Datum bleiben bei einer Zeitauswahl sichtbar.

Notieren Sie zu jeder Aufgabe Ihre Antwort, das Dokument als Beleg und ob Sie sie ohne Hilfe, mit Umwegen oder nicht gelöst haben.

## Aufgaben

1. Zeitraum und Orte. Beginnen Sie im Bestand und wählen Sie die Jahre 1950 bis 1955. Wie viele Dokumente sind es, und wie viele davon haben kein Datum? Setzen Sie den Filter zurück und öffnen Sie NIM_023, Folio 5. Welcher Ort steht dort mit welcher Rolle? Belegt das Dokument, dass die Sängerin an einem bestimmten Tag dort auftrat?
2. Gastspiele. Wählen Sie links unter Verknüpfung beim Ort die Rolle Gastspiel und wechseln Sie zu Orte. Welche Orte sind es? Warum zeigt der Bestand für dieselbe Auswahl weitere Orte? Welche andere Rolle hat ein Ort in einem dieser Dokumente?
3. Länder. Welche Länder bietet der Filter an, und welches hat die wenigsten Dokumente? Können Sie daraus schließen, dass dieses Land im Nachlass am seltensten vorkommt? Begründen Sie das am Beispiel Zürich.
4. Bayreuth, Tristan und 1954. Wählen Sie Dokumente, die Bayreuth und „Tristan und Isolde“ nennen, im Jahr 1954. Wie viele sind es? Öffnen Sie NIM_011, Folio 3. Welche Personen stehen dort mit welcher Rolle? Belegt das Dokument eine gemeinsame Aufführung?
5. Zwei Personen in einem Dokument. Öffnen Sie NIM_016, Folio 13. Welche Rolle haben die beiden Personen in diesem Brief? Warum ist das noch keine erfasste Beziehung zwischen ihnen?
6. Repertoire. Nennen Sie drei Werke aus NIM_022, Folio 1_1. Welche Partien nennt das Dokument? Zeigt die Anwendung, welche Partie zu welchem Werk gehört?
7. Blättern. Öffnen Sie im Bestand NIM_007, dann Folio 5 und dessen erste Seite 5_1. Gehen Sie zur nächsten Seite, ohne das Dokument zu schließen. Laden Sie die Seite im Browser neu. Sind Sie noch an derselben Stelle?
8. Zwei Daten. Öffnen Sie NIM_007, Folio 11. Wann entstand das Dokument, und welche früheste Aufführung nennt es? Suchen Sie beide Daten in der Chronik.
9. Ein Dokument in mehreren Ansichten. Nehmen Sie noch einmal NIM_023, Folio 5.
   - Welche Personen und Institutionen dieses Dokuments zeigt das Netzwerk, und wer fehlt?
   - Hat der Ort des Dokuments einen Punkt auf der Karte?
   - Bleibt Ihr Filter erhalten, wenn Sie in Orte einen Beleg öffnen?
10. Fehlerliste. Öffnen Sie die [Fehlerliste für die Erfassung](../data/reports/source-errors-handover-2026-09-01.md). Welche Angabe fehlt in Zeile 725 der Objekttabelle vor allem, und welche Folge hat das? Was ist an dieser Zeile noch unbewiesen?

## Vergleiche im Dashboard

Das Dashboard zeigt zwei Ansichten nebeneinander. Nennen Sie jedes Mal, was gezählt wird, also Dokumente oder einzelne Angaben.

11. Dokumenttypen und Werke. Stellen Sie eine Seite auf „Dokumenttypen-Treemap“ und die andere auf „Matrix“ mit „Dokumenttyp × Werk“. Welche Dokumente stehen hinter einem Feld für „Tristan und Isolde“?
12. Zeit und Werke. Stellen Sie „Zeitverteilung“ neben „Matrix“ mit „Zeit × Werk“ und wählen Sie 1950 bis 1955. Was geschieht mit den Dokumenten ohne Datum?
13. Rolle und Karte. Stellen Sie „Ortsrollen“ neben „Ortskarte“ und wählen Sie das Gastspiel. Wie viele Angaben und wie viele Dokumente sind es? Welche der Gastspielorte haben keinen Punkt auf der Karte? Sind alle Punkte, die nach der Auswahl auf der Karte stehen, Gastspielorte?
14. Schnittmenge und Zeit. Stellen Sie „Mengenschnitte (UpSet)“ neben „Zeitverteilung“. Wie viele Dokumente nennen zugleich eine Person, eine Institution und ein Werk? Wie verteilen sie sich über die Jahre, und wie viele haben kein genaues Jahr? Zeitspannen zählen dabei als ungenau.
15. Zwei Auswahlen. Nutzen Sie den „A/B-Vergleich“. Wählen Sie Bayreuth, merken Sie die Auswahl als A, entfernen Sie Bayreuth wieder und wählen Sie Zürich. Wie groß sind beide Mengen, und wie viele Dokumente gehören zu beiden?

## Zum Schluss

- Wo haben Sie eine Zahl zuerst falsch verstanden?
- Welche Frage aus Ihrer Forschung konnten Sie nicht stellen?
- Nehmen Sie Version 0.9 an, mit welchen Einschränkungen?
