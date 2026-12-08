---
title: Architektur
slug: architektur
section: Technik
description: Aufbau des Addons: Prozesse, Datenflüsse, Zustandsabgleich, ID-Zuordnung, Szenen, Abläufe, Zustand der CCU.
---
# Architektur

Diese Seite beschreibt, aus welchen Teilen das Addon besteht, wie sie miteinander sprechen und warum sie so gebaut sind. Sie richtet sich an alle, die am Code mitarbeiten oder ein Problem tiefer verstehen wollen.

## Überblick

<figure class="diagram">
<div class="stack">
<div class="flow">
<div class="box"><b>Addon-Seite</b><code>index.html</code></div>
<div class="arrow">fetch, Session</div>
<div class="box"><b>CGI</b><code>rest.cgi</code>, <code>log.cgi</code>, <code>debug.cgi</code>, <code>update.cgi</code></div>
<div class="arrow">TCP 1919</div>
<div class="box hl"><b>Hue-Dienst</b><code>hued.tcl</code></div>
<div class="arrow">REST, Event-Stream</div>
<div class="box"><b>Hue Bridge</b>API v1 (HTTP), API v2 (HTTPS)</div>
</div>
<div class="flow">
<div class="box"><b>CUxD-Gerät</b><code>CMD_EXEC</code></div>
<div class="arrow">startet</div>
<div class="box"><b>Befehlszeile</b><code>hue.tcl</code></div>
<div class="arrow">TCP 1919</div>
<div class="box hl"><b>Hue-Dienst</b>schreibt zurück</div>
<div class="arrow">XML-RPC, TclRega</div>
<div class="box"><b>CUxD, ReGaHss</b>Gerätezustand, Systemvariablen</div>
</div>
</div>
<figcaption>Alle Wege zur Bridge laufen über den Hue-Dienst. Ausnahmen sind <code>request</code> und <code>request_v2</code>, die direkt mit der Bridge sprechen. Daneben liest der Dienst Shelly-Relais (HTTP, alle 10 s), und die CGI-Skripte holen Updates von GitHub.</figcaption>
</figure>

Das Addon besteht aus drei Prozessarten:

| Teil | Lebensdauer | Aufgabe |
|---|---|---|
| `hued.tcl` | dauerhaft, ein Prozess | Spricht mit den Bridges, hält den Zustand im Speicher, empfängt den Event-Stream, gleicht CUxD-Geräte und Systemvariablen ab, prüft den Zustand der CCU. |
| `hue.tcl` | je Befehl ein kurzer Prozess | Wird von CUxD oder einem Programm aufgerufen, übersetzt die Parameter und gibt sie an `hued` weiter. |
| `www/*.cgi` | je HTTP-Anfrage ein Prozess | Backend der Addon-Seite, läuft im Webserver der CCU. |

Alles ist in Tcl geschrieben und läuft ohne zusätzliche Pakete auf Tcl 8.2 (CCU3-Firmware) bis 8.6 (OpenCCU). Die Regeln, die daraus folgen, stehen unter [Entwicklung](entwicklung.html#tcl-8-2).

## Verzeichnisse

| Pfad | Inhalt |
|---|---|
| `addon/hue.tcl` | Befehlszeile, von CUxD und Programmen aufgerufen |
| `addon/hued.tcl` | Hue-Dienst |
| `addon/lib/hue.tcl` | Gemeinsamer Kern: Konfiguration, Protokolle, Sperren, API v1, CUxD, Systemvariablen, Zustand der CCU, Debug-Daten |
| `addon/lib/hue_v2.tcl` | API v2: Transport mit TLS, Ressourcen-Cache, ID-Zuordnung v1↔v2, Übersetzung der Befehle |
| `addon/lib/json.tcl` | JSON-Parser und -Erzeuger für Tcl 8.2 bis 8.6 |
| `addon/lib/ini.tcl` | INI-Datei lesen und schreiben (aus tcllib inifile) |
| `addon/lib/extras.tcl` | Lampen ohne Hue in Räumen und Szenen |
| `addon/lib/flows.tcl` | Abläufe: CCU-Programme lesen, anlegen, ändern, sichern |
| `addon/lib/system.tcl` | Bridge-Status, Hue-Konto, Firmware-Updates, Apps mit Zugriff |
| `addon/lib/update.tcl` | Update-Prüfung und Ein-Klick-Update |
| `addon/www/index.html` | Addon-Seite, eine Datei ohne Build-Schritt |
| `addon/www/docs/` | Diese Dokumentation, erzeugt aus `docs/site/` |
| `addon/www/rest.cgi` | JSON-API der Addon-Seite |
| `addon/www/log.cgi`, `debug.cgi` | Protokolle und Debug-Daten, nur mit gültiger Session |
| `addon/www/update.cgi` | Versionsabfrage für die Zusatzsoftware-Seite der CCU |
| `addon/etc/hue.conf` | Einstellungen und Bridges (wird bei Updates übernommen) |
| `hue` | rc.d-Skript: Start, Stopp, Deinstallation |
| `update_script` | Installation und Update auf der CCU |
| `debian/` | Paket für debmatic |
| `test/` | Simulierte Bridge, Tests, Entwicklungsserver |
| `tools/` | SBOM, Dokumentation, Medien für das README |

## Ein Befehl von HomeMatic zur Lampe

<figure class="diagram">
<div class="flow">
<div class="box"><b>Programm</b>dimmt Gerät auf 50 %</div>
<div class="arrow">setValue</div>
<div class="box"><b>CUxD</b>startet <code>CMD_EXEC</code> mit <code>CUXD_*</code>-Umgebung</div>
<div class="arrow">exec</div>
<div class="box"><b><code>hue.tcl</code></b>baut v1-Parameter, z. B. <code>bri 127</code></div>
<div class="arrow">eine Zeile</div>
<div class="box hl"><b><code>hued</code></b>v1 oder v2 je Bridge, Übersetzung</div>
<div class="arrow">PUT</div>
<div class="box"><b>Bridge</b><code>grouped_light/&lt;rid&gt;</code> oder <code>groups/&lt;n&gt;/action</code></div>
</div>
<figcaption>Danach meldet die Bridge den neuen Zustand über den Event-Stream, und <code>hued</code> schreibt ihn per XML-RPC zurück in das CUxD-Gerät.</figcaption>
</figure>

`hue.tcl` liest die CUxD-Umgebungsvariablen (`CUXD_DEVICE`, `CUXD_TRIGGER_CH`, `CUXD_VALUE<n>`, `CUXD_RGBW`, `CUXD_CHANGED`), baut daraus Parameter im Modell der API v1 (`on`, `bri`, `ct`, `xy` …) und schickt eine Zeile über TCP an `hued`. Der Dienst entscheidet je Bridge, ob er API v1 oder v2 benutzt. `hue_v2.tcl` übersetzt die Parameter, die Tabelle steht in der [Befehlsreferenz](befehle.html#uebersetzung-nach-api-v2).

Das Weiterreichen an `hued` statt eines direkten Aufrufs hat einen Grund: Der Dienst hält den Ressourcen-Cache warm und kennt die Zuordnung der IDs. Ein kurzer Prozess müsste dafür bei jedem Befehl die ganze Bridge lesen.

## Zustand von der Bridge nach HomeMatic

<figure class="diagram">
<div class="flow">
<div class="box"><b>Bridge</b><code>GET /eventstream/clip/v2</code></div>
<div class="arrow">curl, SSE</div>
<div class="box"><b><code>read_eventstream</code></b></div>
<div class="arrow"></div>
<div class="box"><b><code>handle_events</code></b>Cache ändern, Bridge als „dirty“ markieren</div>
<div class="arrow"></div>
<div class="box hl"><b><code>process_dirty_bridges</code></b></div>
<div class="arrow">schreibt</div>
<div class="box"><b>CCU</b>CUxD-Geräte, Systemvariablen, Szenen-Listen und -Tasten, Lampen ohne Hue</div>
</div>
<figcaption><code>main_loop</code> läuft jede Sekunde und fragt zusätzlich als Sicherheitsnetz ab.</figcaption>
</figure>

- **API v2:** Je Bridge läuft ein `curl`-Prozess am Event-Stream. Ereignisse ändern den Cache in `hue_v2.tcl` (`R(<bridge>|<rid>|<pfad>)`), betroffene Bridges werden gesammelt abgeglichen. Bei bestehender Verbindung fragt `hued` höchstens alle 300 s ab, alle 900 s lädt er den Cache vollständig neu.
- **API v1:** `hued` fragt im eingestellten Intervall ab (Vorgabe 5 s).
- **Abgleich:** Ändert sich ein Zustand, schreibt `hued` ihn per XML-RPC (Port 8701) in das CUxD-Gerät und per TclRega in die passenden Systemvariablen. Ein Befehl wird dabei nicht erneut ausgelöst. Unveränderte Zustände werden übersprungen (`same_array`).
- **Ausfall:** Bricht der Stream ab, versucht `hued` es mit wachsendem Abstand erneut und fragt bis dahin regelmäßig ab.
- **Gerätezuordnung:** Alle 30 s liest `hued` aus CUxD, welche Geräte `hue.tcl` aufrufen und mit welchen Argumenten (`get_cuxd_device_map`). Protokolliert wird die Zuordnung nur, wenn sie sich ändert.

## Zuordnung von IDs

Die CUxD-Geräte speichern Bridge-ID, Objekttyp und eine ID im Befehl. Alte Geräte nutzen v1-Nummern (`light 3`, `group 1`), neue können v2-UUIDs nutzen. `hue_v2.tcl` hält Indizes in beide Richtungen:

| v1 | v2 |
|---|---|
| `/lights/<n>` | `light` mit `id_v1` |
| `/groups/<n>` | `room` bzw. `zone` und deren `grouped_light` |
| `group 0` | `grouped_light` von `bridge_home` |

Bestehende Geräte und Programme laufen deshalb nach dem Wechsel auf API v2 unverändert weiter.

## Szenen

- **Wertelisten:** Mit `scene_sysvars` legt `hued` je Raum und Zone die Variable `Hue Szene <Raum>` an. Neue Szenen werden angehängt, gelöschte als „(entfernt)“ markiert. Die Positionen in Programmen verschieben sich so nie. Namen werden in ASCII geschrieben, weil ReGaHss ISO-8859-1 nutzt. Ändert ein Programm die Variable, ruft `hued` die Szene auf bzw. schaltet bei „Aus“ den Raum aus.
- **Szenen-Tasten:** CUxD-Schalter, deren Befehl `scene:<id>` enthält. `process_scene_switches` setzt sie nur auf „an“, solange die Szene aktiv ist (`scene_switch_state=scene`). Der normale Zustandsabgleich überspringt sie dann.

## Lampen ohne Hue und Shelly-Abgleich

`lib/extras.tcl` speichert je Raum und Szene, welche CCU-Kanäle mitschalten sollen (Abschnitt `[extras]` in `hue.conf`). Schaltet der Raum, schaltet `hued` diese Kanäle über ReGaHss mit. Woher der Befehl kam, entscheidet die Einstellung *Auch bei Hue-App und Hue-Schaltern*. Einzelne Hue-Lampen lösen nie etwas aus.

CUxD-Schalter, die einen Shelly per URL steuern (`/relay/`, `/rpc/Switch.Set`), liest `hued` alle 10 s per HTTP aus und korrigiert den CUxD-Zustand mit `SET_STATE`, ohne den Befehl erneut auszuführen.

## Abläufe

`lib/flows.tcl` liest alle CCU-Programme mit einem ReGa-Skript und stellt sie als Graph aus Taste, Programm und Ziel dar. Der Editor arbeitet auf einem Modell, das die Programmstruktur 1 : 1 abbildet. Speichern erzeugt ReGa-Skripte aus geprüften Bausteinen und erkennt über einen Prüfwert (`rev`), ob das Programm inzwischen geändert wurde. Das Programm in der CCU bleibt die einzige Quelle. Details: [Abläufe: Datenmodell](ablaeufe.html).

## Zustand der CCU

Programme, die Hue schalten, starten über Taster und Sensoren. Liefert die Funk-Schnittstelle der CCU nichts mehr, arbeitet das Addon einwandfrei, aber niemand ruft es auf. Beobachtet wurde das nach einem Firmware-Update. Deshalb prüft das Addon auch seine Umgebung:

1. `hue::ccu_health` führt das ReGa-Skript `!hue:ccu:health` aus. Es läuft über `ID_DATAPOINTS` und ermittelt je Schnittstelle (`HmIP-RF`, `BidCos-RF`) Zahl und neuesten Zeitstempel der Datenpunkte, dazu das zuletzt gelaufene Programm.
2. Virtuelle Tasten der CCU (`BidCoS-RF:`, `HmIP-RCV-`) zählen nicht, sie ändern sich nur, wenn ein Programm sie drückt. Schnittstellen ohne jede Meldung werden nicht geprüft.
3. `hue::ccu_health_parse` markiert eine Schnittstelle als still, wenn ihre neueste Meldung älter ist als `ccu_silence_minutes` (Vorgabe 60, 0 = aus).
4. `hued` prüft alle 5 Minuten (`check_ccu_health`). Nur beim Wechsel schreibt er eine Warnung bzw. „HomeMatic devices report again“ und setzt `Hue_CCU_radio_ok`, falls die Variable existiert.
5. Die Addon-Seite liest `ccu/health` beim Laden und alle 5 Minuten. Das Skript läuft über alle Datenpunkte und dauert auf großen Installationen 1 bis 2 Sekunden.

## Protokolle

- `write_log` schreibt nach `log_level` in `/tmp/hue-addon-log.txt` (höchstens 1 MB, danach fällt das älteste Viertel weg).
- `write_error_log` schreibt Fehler (1) und Warnungen (2) zusätzlich und unabhängig von `log_level` nach `/usr/local/etc/config/hue-errors.log`. Die Datei liegt im Flash und übersteht Neustarts. Höchstens 100 kB, darüber wird sie auf die neuere Hälfte gekürzt. Dieselbe Meldung wird höchstens alle 10 Minuten geschrieben, damit ein dauerhafter Fehler den Flash nicht abnutzt.
- Sperren für Konfiguration und Protokoll sind lokale Server-Sockets ab Port 11200: Wer den Port belegen kann, hält die Sperre. Das funktioniert auf allen Tcl-Versionen ohne Zusatzpakete.

## Installation und Update

<figure class="diagram">
<div class="flow">
<div class="box"><b><code>hm-hue.tar.gz</code></b></div>
<div class="arrow"></div>
<div class="box"><b><code>update_script</code></b>prüft <code>tclsh</code>, sonst Abbruch ohne Änderung</div>
<div class="arrow"></div>
<div class="box"><b>Sichern</b><code>hue.conf</code> nach <code>/tmp</code> und <code>hue.conf.bak</code></div>
<div class="arrow"></div>
<div class="box"><b>Ersetzen</b><code>hued</code> stoppen, Verzeichnis tauschen, Konfiguration zurück</div>
<div class="arrow"></div>
<div class="box hl"><b>Starten</b>www verlinken, rc.d, CUxD <code>LEVEL-FILTER=0</code>, <code>hued</code></div>
</div>
</figure>

- **Manuell:** *Einstellungen → Systemsteuerung → Zusatzsoftware*. Die CCU entpackt das Paket und ruft `update_script` auf.
- **Ein-Klick-Update:** `lib/update.tcl` lädt `VERSION`, `hm-hue.tar.gz` und `hm-hue.tar.gz.sha256` aus dem neuesten GitHub-Release, vergleicht die Prüfsumme, entpackt nach `/usr/local/tmp/hue-update` und startet `update_script` losgelöst im Hintergrund, weil es die Dateien des laufenden Prozesses ersetzt.
- **debmatic:** `./pack_addon.sh --deb` baut ein Debian-Paket mit systemd-Unit.

## Entwurfsentscheidungen

| Entscheidung | Begründung |
|---|---|
| Tcl ohne Zusatzpakete | Läuft auf jeder Zentrale, auch der CCU3 mit Tcl 8.2, ohne etwas nachzuinstallieren. |
| Ein Dienst statt direkter Bridge-Aufrufe | Warmer Cache, Event-Stream und schnelle Antworten für CUxD. |
| Befehle bleiben im v1-Modell | Bestehende CUxD-Geräte und Programme laufen nach dem Wechsel auf API v2 weiter. |
| `curl` und `openssl` als Prozesse | Tcl 8.2 hat kein TLS. Beide gibt es auf allen Zentralen, notfalls das `curl` von CUxD. |
| Schlüssel-Pinning statt CA | Die Bridge hat ein selbst signiertes Zertifikat. Pinning beim ersten Kontakt schützt vor späterem Austausch. |
| CCU-Programm als einzige Quelle für Abläufe | Keine zweite Kopie, die auseinanderlaufen kann. Änderungen in der WebUI bleiben gültig. |
| Wertelisten wachsen nur | Positionen in Programmen bleiben stabil, auch wenn Szenen gelöscht werden. |
| Warnung nur beim Wechsel | Ein stiller Funk über Stunden erzeugt eine Zeile statt hunderter. |
| Eine HTML-Datei, kein Build | Die Seite läuft so, wie sie im Repository liegt. Die Dokumentation wird dagegen erzeugt, weil sie online und in der CCU gleich aussehen soll. |
