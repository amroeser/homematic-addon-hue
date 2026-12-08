---
title: Fehlersuche
slug: fehlersuche
section: Handbuch
description: Diagnose lesen, Befehle testen, Protokolle und Lösungen für typische Probleme.
---
# Fehlersuche

Fast jedes Problem lässt sich auf der Seite *Diagnose* eingrenzen. Geh sie von oben nach unten durch: Die Prüfungen folgen dem Weg eines Befehls.

## Die Diagnose lesen

| Prüfung | Grün bedeutet | Wenn nicht |
|---|---|---|
| **Hue-Dienst** | Der Dienst `hued` läuft, mit Prozessnummer (PID). | *Läuft nicht*: *Neu starten* klicken. Startet er nicht, das [Fehlerprotokoll](#protokolle) ansehen. *Status nicht abrufbar*: Die Seite hat keine Antwort bekommen, der Dienst kann trotzdem laufen. Seite neu laden. |
| **Bridge** | Erreichbar über API v2 (oder v1 bei alten Bridges, dann gelb). | Bridge eingeschaltet? IP-Adresse unter *Einstellungen → Bridges* noch richtig? |
| **Echtzeit** | Event-Stream verbunden, mit Zahl der empfangenen Ereignisse. | Das Addon fragt dann regelmäßig ab, Änderungen aus der Hue-App kommen verzögert an. Dienst neu starten. |
| **HomeMatic-Geräte** | Je Funk-Schnittstelle (`HmIP-RF`, `BidCos-RF`) die letzte Meldung eines Geräts. | Rot: [HomeMatic-Geräte melden sich nicht](#homematic-geraete-melden-sich-nicht). |
| **CCU-Programme** | Nur zur Information: welches Programm zuletzt lief und wann. | Lief seit Stunden keins, obwohl Taster gedrückt wurden, liegt das Problem vor dem Addon. |
| **Addon-Version** | Aktuell. | Gelb mit *Jetzt aktualisieren*: Eine neue Version ist da. *Prüfung nicht möglich*: Die CCU erreicht GitHub nicht, das Addon funktioniert trotzdem. |

Ein rotes Ausrufezeichen an *Diagnose* in der Navigation erscheint, wenn der Dienst nicht läuft, eine Bridge nicht erreichbar ist oder sich die HomeMatic-Geräte nicht mehr melden.

Darunter steht je Bridge *Bridge und Hue-Konto* mit Internet, Hue-Konto, Fernzugriff, Uhrzeit, Updates und Apps mit Zugriff, siehe [Die Addon-Seite](bedienung.html#bridge-und-hue-konto).

## Befehl ausprobieren

Das Feld führt `hue.tcl` genau so aus, wie es ein CUxD-Gerät tut, und zeigt die Antwort:

- `{"ok":true,"api":"v2",…}`: Der Befehl ist bei der Bridge angekommen. Im Feld `body` steht, was gesendet wurde.
- `Exit 1` mit `ERROR: …`: Der Grund steht dabei, zum Beispiel `Light 1 not found on bridge …`, wenn es die Lampen-Nummer nicht gibt.

Die Beispiele unter dem Feld nutzen eine Lampe und einen Raum, die es auf deiner Bridge wirklich gibt. Ein Klick übernimmt sie ins Feld. *Ausführen* schaltet wirklich, `alert:select` lässt die Lampe nur kurz pulsieren.

> [!tip] Den Befehl eines Geräts findest du in den Details der Lampe oder des Raums unter *Technische Angaben* oder in CUxD in der Geräte-Konfiguration (`CMD_EXEC` bzw. `CMD_LONG`). Läuft er hier, aber nicht aus dem Programm, liegt das Problem zwischen Programm und CUxD.

## Typische Probleme

### Programme schalten Hue nicht

Arbeite die Kette von vorn nach hinten ab:

1. **Läuft das Programm überhaupt?** Diagnose → *CCU-Programme* oder in der WebUI unter *Programme* die Spalte „Letzte Ausführung“. Läuft es nicht, liegt es am Auslöser. Bei roter Prüfung *HomeMatic-Geräte* siehe [unten](#homematic-geraete-melden-sich-nicht).
2. **Schaltet das Programm das richtige CUxD-Gerät?** In der WebUI das Programm öffnen, oder auf der Seite *Abläufe* nachsehen.
3. **Funktioniert der Befehl des Geräts?** Unter *Befehl ausprobieren* ausführen.
4. **Steht etwas im Fehlerprotokoll?** Diagnose → Protokoll → *Fehler und Warnungen*.

### HomeMatic-Geräte melden sich nicht

Die Prüfung *HomeMatic-Geräte* ist rot und sagt „Seit … keine Meldung“. Dann empfängt die CCU von ihren Tastern und Sensoren nichts mehr. Programme, die von ihnen ausgelöst werden, starten gar nicht, also auch keine Hue-Programme. **Das Addon selbst ist in Ordnung.** Ein Befehl unter *Befehl ausprobieren* funktioniert weiterhin.

Beobachtet wurde das nach einem Firmware-Update der CCU: Das Funkmodul oder der Dienst für Homematic IP startete nicht sauber.

1. CCU neu starten (*Einstellungen → Systemsteuerung → Zentralen-Wartung*). Das reicht meistens.
2. Danach einen Taster drücken und prüfen, ob das Programm läuft und die Prüfung grün wird.
3. Bleibt es rot: In der CCU nachsehen, ob das Funkmodul erkannt wird (je nach Firmware unter *Einstellungen → Systemsteuerung*), und in den Versionshinweisen des Updates nach Änderungen für dein Funkmodul suchen.

Wie empfindlich die Prüfung ist, stellst du unter [Einstellungen → Erweitert](einstellungen.html#erweitert) mit *Warnung, wenn Geräte schweigen* ein (Vorgabe 60 Minuten, 0 = aus). Hast du nur wenige Geräte, die sich selten von selbst melden, setz den Wert höher.

> [!tip] Damit du es auch ohne offene Addon-Seite merkst, leg eine Systemvariable `Hue_CCU_radio_ok` vom Typ Logikwert an. Das Addon setzt sie alle 5 Minuten. Ein Programm „Wenn `Hue_CCU_radio_ok` ist falsch, dann Push-Nachricht“ meldet den Ausfall. Die Nachricht muss allerdings über einen Weg gehen, der nicht vom Funk abhängt, etwa ein Push-Dienst oder E-Mail.

### Weitere Probleme

| Problem | Lösung |
|---|---|
| Bridge zeigt *API v1* | Firmware der Bridge in der Hue-App aktualisieren. Die runde Bridge v1 kann nur API v1. |
| „TLS public key … changed“ | Bridge ersetzt oder zurückgesetzt: *Einstellungen → Schlüssel neu einlesen*. Nur, wenn du den Grund kennst. |
| „rejected the application key“ | Der App-Key wurde in der Hue-App oder im Hue-Konto entfernt. Bridge unter *Einstellungen* entfernen und neu verbinden. CUxD-Geräte bleiben erhalten. |
| `Light … not found on bridge` | Die Lampen-Nummer gibt es nicht (mehr), etwa nach dem Neu-Anlernen. Neue ID in den Details der Lampe ablesen oder besser den Raum schalten. |
| Zustand in HomeMatic veraltet | Diagnose → *Echtzeit* prüfen. Ist der Event-Stream getrennt, Dienst neu starten. |
| Neue Geräte erscheinen nicht in Programmen | Im Posteingang der CCU mit *Fertig* bestätigen. |
| Szene wird nicht gefunden | Mit der Szenen-ID statt dem Namen aufrufen, oder eine [Szenen-Taste](homematic.html#szenen-tasten) bzw. die Szenen-Liste nutzen. |
| Shelly zeigt falschen Zustand | *Shelly-Zustand abgleichen* einschalten. Der Shelly muss per HTTP ohne Passwort erreichbar sein. |
| Abläufe lassen sich nicht ändern | Programme mit Skripten oder gemischtem „und“/„oder“ zeigt der Editor nur an. In der WebUI ändern. |
| Update schlägt fehl | Prüfsumme passt nicht oder kein Internet. Das Protokoll steht in `/tmp/hue-update.log`. Von Hand über *Zusatzsoftware* installieren. |

## Protokolle

| Protokoll | Inhalt | Wo |
|---|---|---|
| **Protokoll** | Alles ab der eingestellten Stufe (*Einstellungen → Erweitert → Protokoll*). Höchstens 1 MB, ältere Einträge fallen heraus. **Geht beim Neustart der CCU verloren.** | Diagnose → *Anzeigen* (letzte 500 Zeilen) bzw. *Alles anzeigen*, Datei `/tmp/hue-addon-log.txt` |
| **Fehler und Warnungen** | Nur Fehler und Warnungen, **unabhängig von der Protokollstufe**. Übersteht Neustarts, höchstens 100 kB. Dieselbe Meldung wird höchstens alle 10 Minuten geschrieben. | Diagnose → *Fehler und Warnungen*, Datei `/usr/local/etc/config/hue-errors.log` |
| Installation, Update | Ausgabe der letzten Installation bzw. des letzten Ein-Klick-Updates | `/tmp/hue-install.log`, `/tmp/hue-update.log` |

*Leeren* leert Protokoll und Fehlerprotokoll.

### Eine Zeile lesen

```
[2] [2026-12-08 09:29:22] [2107] No HomeMatic device reported for more than 60 minutes: HmIP-RF (240 min). …
 │    │                     │     └ Meldung
 │    │                     └ Prozess: der Dienst (gleichbleibend) oder ein kurzer Aufruf von hue.tcl
 │    └ Zeit
 └ Stufe: 1 Fehler, 2 Warnung, 3 Info, 4 Debug
```

## Debug-Daten

*Diagnose → Debug-Daten herunterladen* erzeugt eine Textdatei mit Speicher und Prozessen der CCU, Systemprotokoll, Version, Konfiguration, beiden Addon-Protokollen und dem Zustand des Dienstes. Häng sie an ein [Issue](https://github.com/amroeser/homematic-addon-hue/issues) an.

> [!warn] Die Debug-Daten enthalten deine App-Keys. Entferne die Werte von `username` und `clientkey`, bevor du sie weitergibst.
