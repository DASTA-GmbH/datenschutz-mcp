# Sensible Texte lokal in n8n maskieren

[English](README.md) · [Workflow als JSON](DASTA-n8n-Masking.json) · [Erwartete Ausgabe](results.json) · [Testdatensatz](https://huggingface.co/datasets/Dasta-GmbH/german-business-text-masking)

Testen Sie vor einer möglichen KI-Nutzung, was in einer Nachricht sichtbar bleibt. Sie benötigen ein selbst gehostetes n8n mit aktivierten JavaScript-Code-Knoten. Die Vorlage wurde offline unter n8n 3.5.6 getestet. Sie läuft ohne API-Schlüssel, KI-Modell, MCP-Server oder zusätzliche Knoten. Sie startet nur manuell und versendet nichts.

1. Importieren Sie die JSON-Datei in einen leeren Testworkflow und starten Sie ihn manuell.
2. Öffnen Sie **Prepare manual review** in der JSON-Ansicht. Vergleichen Sie die ersten beiden Ergebnisse mit den fiktiven Eingaben in **Six sample messages**.
3. Ergänzen Sie in **Mask local text** die Liste `terms` um `'Kim Testfall'`. Starten Sie erneut. Der vierte Fall zeigt nun `Freigabe durch [CUSTOM_1] aus dem Lager.`.

| Eingabe | Ergebnis vor der Änderung |
|---|---|
| 1 · DE-09 | Dieselbe E-Mail-Adresse wird zweimal durch `[EMAIL_1]` ersetzt |
| 2 · DE-13 | Ein hinterlegter Name und eine E-Mail-Adresse werden ersetzt |
| 3 · DE-18 | Der Projektname verschwindet, Fehler E48 bleibt sichtbar |
| 4 · DE-23 | Kein bekanntes Muster, daher HOLD ohne Text |
| 5 · DE-07 | Die beschriftete Kundennummer wird zu `[ID_1]` |
| 6 · DE-29 | Eine E-Mail-Adresse und eine IPv4-Adresse werden maskiert |

## Was die Ausgabe bedeutet

Fünf Prüffassungen, acht Ersetzungen und eine zurückgehaltene Nachricht. Alle Ergebnisse enthalten `approved: false`. Bei REVIEW muss ein Mensch den gesamten Entwurf prüfen. HOLD liefert bei fehlenden Treffern, ungültigen Eingaben oder einem Fehler in der Erkennung keinen Text. Die Vorlage enthält keine Freigabefunktion. Leiten Sie die Ausgabe niemals automatisch an einen KI-Dienst weiter. Neben einer maskierten E-Mail-Adresse kann ein unbekannter Name stehen bleiben. Ein Projektbegriff kann einen Teil eines öffentlichen Produktnamens entfernen.

Die Vorlage nutzt angepasste JavaScript-Regeln aus dem Benchmark und läuft unabhängig vom Python-Filter und der Freigabelogik des MCP-Servers. Sie prüft typische Muster für E-Mail, Telefon, IP und IBAN aus Deutschland, Österreich und der Schweiz sowie beschriftete Felder und eigene Begriffe. Gleiche Treffer eines Typs erhalten innerhalb einer Nachricht denselben Platzhalter. Die Nummerierung beginnt pro Nachricht von vorn. Die Zuordnungstabelle wird nicht ausgegeben.

[Einen eigenen Begriff ergänzen und die vierte Nachricht erneut prüfen](https://www.dasta-gmbh.de/wissen/n8n-daten-maskieren/)

## Grenzen des Tests

Verwenden Sie ausschließlich fiktive Daten. Ändern Sie die Beispieltexte oder übergeben Sie an **Mask local text** je Element einen Text in `json.text`. Pro Lauf sind bis zu 100 Nachrichten mit je 8.000 UTF-16-Codeeinheiten möglich. Bis zu 32 eigene Begriffe mit jeweils 1 bis 128 Codeeinheiten sind zulässig. Eine ungültige Konfiguration oder eine zu große Anzahl von Nachrichten stoppt den Lauf. Zusatzfelder und Anhänge fehlen in der Endausgabe.

Im Editor bleiben Eingaben sichtbar. Auch Ausführungsdaten, Protokolle, Sicherungen oder angeheftete Testdaten können Originale enthalten. Prüfen Sie Zugriffsrechte und Speicherfristen. Die Verarbeitung erfolgt auf dem n8n-Host. In einer Cloud-Instanz gelangen die Eingaben auf diesen Server.

Testen Sie eine vertrauenswürdige Kopie mit Node.js 22 und `node check.cjs`. Der Test führt das eingebettete JavaScript aus. Im Repository prüft er zusätzlich alle 30 Pilotfälle. [NOTICE](NOTICE) nennt die Quelle der Beispiele (CC BY 4.0), [LICENSE](LICENSE) enthält die Codelizenz (Apache 2.0).
