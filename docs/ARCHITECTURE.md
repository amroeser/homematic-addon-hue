# Architektur

Dieses Dokument beschreibt, wie das Addon „Hue für HomeMatic“ aufgebaut ist: welche Teile es gibt, wie sie miteinander sprechen und warum sie so gebaut sind. Es richtet sich an alle, die am Code mitarbeiten oder ein Problem tiefer verstehen wollen. Bedienung und Befehlsreferenz stehen in der [Dokumentation](https://amroeser.github.io/homematic-addon-hue/docs/) und im [README](../README.md), Sicherheitsfragen in [SECURITY.md](../SECURITY.md). Eine ausführlichere Fassung dieses Dokuments mit Schnittstellenreferenz ist [online](https://amroeser.github.io/homematic-addon-hue/docs/architektur.html).

## Überblick

```mermaid
flowchart LR
    subgraph CCU["HomeMatic-Zentrale (CCU3 · OpenCCU · RaspberryMatic)"]
        direction TB
        UI["Addon-Seite<br/>www/index.html"]
        CGI["rest.cgi · log.cgi<br/>debug.cgi · update.cgi"]
        CLI["hue.tcl<br/>(Befehlszeile)"]
        HUED["hued.tcl<br/>(Hue-Dienst, 127.0.0.1:1919)"]
        CUXD["CUxD<br/>(virtuelle Geräte)"]
        REGA["ReGaHss<br/>(Programme, Systemvariablen)"]
        CONF[("etc/hue.conf")]
    end
    BRIDGE["Hue Bridge<br/>API v1 (HTTP) · API v2 (HTTPS)"]
    SHELLY["Shelly-Relais"]
    GH["GitHub Releases"]

    UI -- "fetch() mit Session-ID" --> CGI
    CGI -- "Befehle" --> HUED
    CGI -- "TclRega" --> REGA
    CUXD -- "CMD_EXEC" --> CLI
    REGA -- "CUxD-Exec" --> CLI
    CLI -- "TCP, eine Zeile" --> HUED
    HUED -- "REST + Event-Stream" --> BRIDGE
    HUED -- "XML-RPC :8701" --> CUXD
    HUED -- "TclRega" --> REGA
    HUED -- "HTTP, alle 10 s" --> SHELLY
    HUED --- CONF
    CGI --- CONF
    CGI -- "curl, SHA-256" --> GH
```

Das Addon besteht aus drei Prozessarten:

| Teil | Lebensdauer | Aufgabe |
|---|---|---|
| `hued.tcl` | dauerhaft, ein Prozess | Spricht mit den Bridges, hält den Zustand im Speicher, empfängt den Event-Stream und gleicht CUxD-Geräte und Systemvariablen ab. |
| `hue.tcl` | je Befehl ein kurzer Prozess | Wird von CUxD oder einem Programm aufgerufen, übersetzt die Parameter und gibt sie an `hued` weiter. |
| `www/*.cgi` | je HTTP-Anfrage ein Prozess | Backend der Addon-Seite, läuft im Webserver der CCU. |

Alles ist in Tcl geschrieben und läuft ohne zusätzliche Pakete auf Tcl 8.2 (CCU3-Firmware) bis 8.6 (OpenCCU). Daraus folgen einige Regeln für den Code: kein `dict`, kein `{*}`, kein `lassign`, keine Operatoren `eq`/`in`, kein `2>@1`. JSON liest und schreibt `lib/json.tcl`, weil tcllib auf der CCU fehlt.

## Verzeichnisse

| Pfad | Inhalt |
|---|---|
| `addon/hue.tcl` | Befehlszeile, von CUxD und Programmen aufgerufen |
| `addon/hued.tcl` | Hue-Dienst |
| `addon/lib/hue.tcl` | Gemeinsamer Kern: Konfiguration, Protokoll, Sperren, API v1, CUxD, Systemvariablen, Debug-Daten |
| `addon/lib/hue_v2.tcl` | API v2: Transport mit TLS, Ressourcen-Cache, ID-Zuordnung v1↔v2, Übersetzung der Befehle |
| `addon/lib/json.tcl` | JSON-Parser und -Erzeuger für Tcl 8.2 bis 8.6 |
| `addon/lib/ini.tcl` | INI-Datei lesen und schreiben (aus tcllib inifile) |
| `addon/lib/extras.tcl` | Lampen ohne Hue in Räumen und Szenen |
| `addon/lib/flows.tcl` | Abläufe: CCU-Programme lesen, anlegen, ändern, sichern |
| `addon/lib/system.tcl` | Bridge-Status, Hue-Konto, Firmware-Updates, Apps mit Zugriff |
| `addon/lib/update.tcl` | Update-Prüfung und Ein-Klick-Update |
| `addon/www/index.html` | Addon-Seite, eine Datei ohne Build-Schritt |
| `addon/www/rest.cgi` | JSON-API der Addon-Seite |
| `addon/www/log.cgi`, `debug.cgi` | Protokoll und Debug-Daten, nur mit gültiger Session |
| `addon/www/update.cgi` | Versionsabfrage für *Einstellungen → Zusatzsoftware* der CCU |
| `addon/etc/hue.conf` | Einstellungen und Bridges (wird bei Updates übernommen) |
| `hue` | rc.d-Skript: Start, Stopp, Deinstallation |
| `update_script` | Installation und Update auf der CCU |
| `debian/` | Paket für debmatic |
| `test/` | Simulierte Bridge, Tests, Entwicklungsserver |
| `addon/www/docs/` | Dokumentation, erzeugt aus `docs/site/` mit `tools/make_docs.py`, auf der CCU unter `/addons/hue/docs/` und auf GitHub Pages |
| `tools/` | SBOM, Dokumentation, Medien für das README |

## Laufzeitverhalten

### Ein Befehl von HomeMatic zur Lampe

```mermaid
sequenceDiagram
    participant P as Programm / WebUI
    participant C as CUxD
    participant H as hue.tcl
    participant D as hued.tcl
    participant B as Hue Bridge
    P->>C: Gerät dimmen (LEVEL 0.5)
    C->>H: CMD_EXEC mit CUXD_DEVICE, CUXD_VALUEn
    H->>H: Parameter aus CUxD-Werten berechnen
    H->>D: object_action {bridge} group {id} {bri 127 …}
    alt API v2 aktiv
        D->>B: PUT /clip/v2/resource/grouped_light/{rid}
    else API v1
        D->>B: PUT /api/{key}/groups/{id}/action
    end
    B-->>D: Antwort
    D-->>H: Antwort
    H->>D: update_object_state …
    B--)D: Event-Stream: neuer Zustand
    D->>C: XML-RPC setValue (Zustand zurückschreiben)
```

`hue.tcl` liest die CUxD-Umgebungsvariablen (`CUXD_DEVICE`, `CUXD_TRIGGER_CH`, `CUXD_VALUE<n>`), baut daraus v1-Parameter (`on`, `bri`, `ct`, `xy` …) und schickt eine Zeile über TCP an `hued`. Der Dienst entscheidet je Bridge, ob er die API v1 oder v2 benutzt. Die Parameter bleiben dabei immer im v1-Modell; `hue_v2.tcl` übersetzt sie (Tabelle im README unter *Wie v1-Befehle in API v2 übersetzt werden*).

Ausnahme sind `request` und `request_v2`: Sie umgehen `hued` und sprechen direkt mit der Bridge.

Das Weiterreichen an `hued` hat einen Grund: Der Dienst hält den Ressourcen-Cache warm und kennt die Zuordnung der IDs. Ein kurzer Prozess müsste dafür bei jedem Befehl die ganze Bridge lesen. (Die Drosselung von Raumbefehlen aus Version 3, `group_throttling_settings`, wertet Version 4 nicht mehr aus.)

### Protokoll zwischen `hue.tcl` und `hued`

`hued` lauscht auf `127.0.0.1:1919` (`hued_address`, `hued_port` in `lib/hue.tcl`). Jede Verbindung trägt genau eine Zeile Text und erhält eine Antwort, danach wird sie geschlossen.

| Befehl | Wirkung |
|---|---|
| `object_action <bridge> <light\|group> <id> <params>` | Lampe oder Gruppe schalten |
| `object_state <bridge> <typ> <id>` | Zustand aus dem Cache |
| `update_object_state <bridge> <typ> <id> [sek]` | Zustand neu abgleichen, sofort oder verzögert |
| `objects <bridge>` | Übersicht für die Addon-Seite |
| `reload`, `reload_extras` | Konfiguration neu lesen |
| `status` | Zustand des Dienstes für die Diagnose |

### Zustand von der Bridge nach HomeMatic

```mermaid
flowchart LR
    B["Hue Bridge"] -- "GET /eventstream/clip/v2<br/>(curl, Server-Sent Events)" --> S["read_eventstream"]
    S --> H["handle_events:<br/>Cache aktualisieren,<br/>Bridge als 'dirty' markieren"]
    H --> P["process_dirty_bridges"]
    P --> CU["CUxD-Geräte<br/>(XML-RPC)"]
    P --> SV["Systemvariablen<br/>(TclRega)"]
    P --> SC["Szenen-Wertelisten,<br/>Szenen-Tasten"]
    P --> EX["Lampen ohne Hue<br/>(über die CCU schalten)"]
    T["main_loop, 1 s"] -- "Abfrage als<br/>Sicherheitsnetz" --> P
```

- **API v2:** Je Bridge läuft ein `curl`-Prozess am Event-Stream. Ereignisse ändern den Cache in `hue_v2.tcl` (`R(<bridge>|<rid>|<pfad>)`), betroffene Bridges werden gesammelt abgeglichen. Bei bestehender Verbindung fragt `hued` höchstens alle 300 s ab, alle 900 s lädt er den Cache vollständig neu.
- **API v1:** `hued` fragt im eingestellten Intervall (Standard 5 s) ab.
- **Abgleich:** Ändert sich ein Zustand, schreibt `hued` ihn per XML-RPC in das CUxD-Gerät und per TclRega in die passenden Systemvariablen (`Hue_reachable_*`, `Hue_motion_*`, `Hue_lux_*` …). Ein Befehl wird dabei nicht erneut ausgelöst.
- **Ausfall:** Bricht der Stream ab, versucht `hued` es mit wachsendem Abstand erneut und fragt bis dahin regelmäßig ab.

### Zuordnung von IDs

Die CUxD-Geräte speichern Bridge-ID, Objekttyp und eine ID im Befehl. Alte Geräte nutzen v1-Nummern (`light 3`, `group 1`), neue können v2-UUIDs nutzen. `hue_v2.tcl` hält Indizes in beide Richtungen (`id_v1` ↔ `rid`, Raum ↔ `grouped_light`, `group 0` ↔ `bridge_home`). Bestehende Geräte und Programme laufen deshalb nach dem Wechsel auf API v2 unverändert weiter.

### Szenen

- **Wertelisten:** Mit „Szenen als Systemvariablen“ legt `hued` je Raum und Zone die Variable `Hue Szene <Raum>` an. Neue Szenen werden angehängt, gelöschte als „(entfernt)“ markiert. So verschieben sich die Positionen in Programmen nie. Namen werden in ASCII geschrieben, weil ReGaHss ISO-8859-1 nutzt.
- **Szenen-Tasten:** CUxD-Schalter mit gespeicherter Szenen-ID. `process_scene_switches` setzt sie nur auf „an“, solange die Szene aktiv ist.

### Lampen ohne Hue und Shelly-Abgleich

`lib/extras.tcl` speichert je Raum und Szene, welche CCU-Kanäle mitschalten sollen (Abschnitt `[extras]` in `hue.conf`). Schaltet der Raum, egal von wo, schaltet `hued` diese Kanäle über ReGaHss. CUxD-Schalter, die einen Shelly per URL steuern, liest `hued` alle 10 s per HTTP aus und korrigiert den CUxD-Zustand mit `SET_STATE`, ohne den Befehl erneut auszuführen.

### Abläufe

`lib/flows.tcl` liest alle CCU-Programme mit einem ReGa-Skript und stellt sie als Graph aus Taste, Programm und Ziel dar. Der Editor arbeitet auf einem Flow-Modell, das die Programmstruktur 1 : 1 abbildet (Zweige, Bedingungsgruppen, Aktionen, Zeitmodule); Speichern erzeugt ReGa-Skripte aus geprüften Bausteinen und erkennt über einen Prüfwert (`rev`), ob das Programm inzwischen in der CCU geändert wurde. Vor jeder Änderung sichert das Addon das Programm nach `/usr/local/etc/config/hue-flow-backups` (die letzten 40). Das Programm in der CCU bleibt die einzige Quelle; Programme mit Skripten werden nur angezeigt. Datenmodell: [FLOW_BUILDER.md](FLOW_BUILDER.md).

## Addon-Seite

`www/index.html` ist eine einzelne Datei mit HTML, CSS und JavaScript, ohne Framework und ohne Build-Schritt. Sie spricht ausschließlich mit `rest.cgi`:

```
rest.cgi?sid=@<session>@&path=<pfad>    (GET, POST, PUT, DELETE; Body als JSON)
```

Wichtige Pfade:

| Pfad | |
|---|---|
| `login` | Anmeldung an der CCU, liefert eine Session-ID (einziger Pfad ohne Session) |
| `config`, `config/global`, `config/bridge/<id>` | Einstellungen lesen und schreiben |
| `discover-bridges`, `establish-link` | Bridge finden und verbinden |
| `bridges/<id>/info\|objects\|system\|swupdate\|repin\|request` | Bridge-Daten, Status, Firmware, TLS-Schlüssel neu einlesen, Anfragen aus der Diagnose |
| `bridges/<id>/scene` (POST) | Neue Szene in einem Raum oder einer Zone aus einer Vorlage (`group`, `name`, `bri`, `ct`, `colors`), 409 bei gleichem Namen |
| `create-cuxd-device`, `get-cuxd-device-map`, `create-sysvars` | CUxD-Geräte und Systemvariablen anlegen |
| `flows`, `flows/<id>`, `flows/catalog` | Abläufe als Übersicht, ein Ablauf als Flow-Modell, wählbare Geräte und Werte |
| `flows/save`, `flows/values`, `flows/<id>/run\|active\|delete` | Speichern mit Konfliktprüfung, Werte für die Vorschau, Ausführen, Pausieren, Löschen |
| `extras/…` | Lampen ohne Hue |
| `test-command` | `hue.tcl` mit Argumenten ausführen (Diagnose) |
| `hued/status\|restart` | Dienst |
| `ccu/health` | Melden sich die HomeMatic-Geräte noch bei der CCU? Neueste Meldung je Schnittstelle, zuletzt gelaufenes Programm |
| `update/check\|install` | Ein-Klick-Update |

Jede Anfrage außer `login` prüft die Session gegen die CCU, siehe [SECURITY.md](../SECURITY.md#authentifizierung-der-addon-seite).

### Zustand der CCU

Programme, die Hue-Szenen schalten, starten über Taster und Sensoren. Liefert die Funk-Schnittstelle der CCU nichts mehr (beobachtet nach einem Firmware-Update), arbeitet das Addon einwandfrei, aber niemand ruft es auf. Deshalb prüft es auch die Umgebung:

- `hue::ccu_health` liest per ReGa-Skript (`!hue:ccu:health`) je Schnittstelle (`HmIP-RF`, `BidCos-RF`) den neuesten Zeitstempel aller Datenpunkte. Virtuelle Tasten der CCU (`BidCoS-RF:`, `HmIP-RCV-`) zählen nicht, sie ändern sich nur, wenn ein Programm sie drückt. Schnittstellen, die sich nie gemeldet haben, werden nicht geprüft.
- Ist die neueste Meldung älter als `ccu_silence_minutes` (Vorgabe 60, 0 = aus), gilt die Schnittstelle als still.
- `hued` prüft alle 5 Minuten. Beim Wechsel schreibt er genau eine Warnung („No HomeMatic device reported …“) bzw. „HomeMatic devices report again“ und setzt die Systemvariable `Hue_CCU_radio_ok`, falls der Nutzer sie angelegt hat.
- Die Diagnose zeigt den Zustand je Schnittstelle und das zuletzt gelaufene Programm, die Navigation markiert *Diagnose*, solange eine Schnittstelle still ist. Die Seite fragt höchstens alle 5 Minuten, weil das Skript über alle Datenpunkte läuft.

### Protokolle

- `write_log` schreibt nach `log_level` in `/tmp/hue-addon-log.txt` (höchstens 1 MB, danach wird das älteste Viertel verworfen). `/tmp` ist nach einem Neustart leer.
- Fehler (1) und Warnungen (2) schreibt `write_error_log` zusätzlich und unabhängig von `log_level` nach `/usr/local/etc/config/hue-errors.log` (höchstens 100 kB). Dieselbe Meldung innerhalb von 10 Minuten wird nur einmal geschrieben, damit ein dauerhaft fehlender Bridge-Kontakt den Flash-Speicher nicht abnutzt.
- `log.cgi?lines=N` liefert nur die letzten N Zeilen (die Diagnose zeigt 500), `log.cgi?kind=errors` das Fehlerprotokoll. Die Debug-Daten enthalten beide.
- Die CUxD-Gerätezuordnung wird alle 30 Sekunden gelesen, protokolliert wird sie nur, wenn sie sich ändert.

## Konfiguration

`etc/hue.conf` ist eine INI-Datei:

```ini
[global]
api_version=auto          ; auto | v1 | v2
eventstream=1
https_verify=fingerprint  ; none | fingerprint | strict
poll_state_interval=5
log_level=4
ccu_silence_minutes=60    ; Diagnose warnt nach so vielen Minuten ohne Gerätemeldung, 0 = aus

[extras]
; Lampen ohne Hue je Raum und Szene

[bridge_001788fffe000000]
name=Wohnung
ip=192.168.1.20
port=80
https_port=443
username=<App-Key der Bridge>
clientkey=<Client-Key, nur API v2>
tls_pubkey_sha256=<SHA-256 des öffentlichen Schlüssels>
```

Zugriffe auf Datei und Protokoll werden über Sperren synchronisiert. Eine Sperre ist ein lokaler Server-Socket ab Port 11200: Wer den Port belegen kann, hält die Sperre. Das funktioniert auf allen Tcl-Versionen ohne zusätzliche Pakete.

## Installation und Update

```mermaid
flowchart TB
    A["hm-hue.tar.gz"] --> B["update_script"]
    B --> C{"tclsh läuft?"}
    C -- nein --> X["Abbruch, nichts geändert"]
    C -- ja --> D["hue.conf sichern<br/>(/tmp und hue.conf.bak)"]
    D --> E["hued stoppen,<br/>Addon-Verzeichnis ersetzen"]
    E --> F["hue.conf zurückspielen,<br/>www verlinken, rc.d, Menüeintrag"]
    F --> G["CUxD: LEVEL-FILTER=0"]
    G --> H["hued starten"]
```

- **Manuell:** über *Einstellungen → Systemsteuerung → Zusatzsoftware*. Die CCU entpackt das Paket und ruft `update_script` auf.
- **Ein-Klick-Update:** `lib/update.tcl` lädt `VERSION`, `hm-hue.tar.gz` und `hm-hue.tar.gz.sha256` aus dem neuesten GitHub-Release, vergleicht die Prüfsumme, entpackt nach `/usr/local/tmp/hue-update` und startet `update_script` losgelöst im Hintergrund, weil es die Dateien des laufenden Prozesses ersetzt.
- **debmatic:** `./pack_addon.sh --deb` baut ein Debian-Paket mit systemd-Unit (`debian/`).

Pfade auf der CCU:

| Pfad | |
|---|---|
| `/usr/local/addons/hue/` | Addon |
| `/usr/local/etc/config/addons/www/hue` | Link auf `www/`, erreichbar unter `/addons/hue/` |
| `/usr/local/etc/config/rc.d/hue` | Start und Stopp |
| `/usr/local/etc/config/hue.conf.bak` | Sicherung der Einstellungen |
| `/usr/local/etc/config/hue-flow-backups/` | Sicherungen geänderter Programme |
| `/tmp/hue-addon-log.txt`, `/tmp/hue-install.log`, `/tmp/hue-update.log` | Protokolle (gehen beim Neustart der CCU verloren) |
| `/usr/local/etc/config/hue-errors.log` | Fehler und Warnungen, übersteht Neustarts, höchstens 100 kB |

## Build, Tests und Release

```mermaid
flowchart LR
    T["Tag vX.Y.Z<br/>(= Datei VERSION)"] --> W["GitHub Actions<br/>release.yml"]
    W --> U["Tests mit Tcl 8.6<br/>gegen simulierte Bridge"]
    U --> V["Tag = VERSION?"]
    V --> P["pack_addon.sh"]
    P --> R["GitHub Release:<br/>hm-hue.tar.gz · .sha256<br/>VERSION · hm-hue.cdx.json"]
```

- `test/mock_bridge.py` simuliert eine Bridge mit API v1, API v2 über HTTPS und Event-Stream. `test/test_addon.py` startet `hued` dagegen und prüft Befehle, Abgleich, Oberfläche und Update.
- `test/run_in_openccu.sh` und `test/run_in_ccu3.sh` führen dieselben Tests mit dem Tcl der echten Firmware aus (Tcl 8.2 per emuliertem ARM).
- `pack_addon.sh` baut ein Archiv mit festem Besitzer und sortierten Einträgen (nicht bitgleich reproduzierbar, Zeitstempel stammen aus dem Checkout), die Prüfsumme und eine CycloneDX-SBOM (`tools/make_sbom.py`), die auch die Addon-Seite ausliefert.
- Ein Release entsteht nur durch einen Tag, der zur Datei `VERSION` passt. Die Release-Notizen kommen aus `CHANGELOG.md`.
- Der Release-Job signiert für Paket und SBOM eine Build-Provenance (`actions/attest-build-provenance`). Alle übrigen Jobs laufen nur mit Leserechten, Actions sind per SHA gepinnt und werden von Dependabot aktuell gehalten.

## Entwurfsentscheidungen

| Entscheidung | Begründung |
|---|---|
| Tcl ohne Zusatzpakete | Läuft auf jeder Zentrale, auch der CCU3 mit Tcl 8.2, ohne etwas nachzuinstallieren. |
| Ein Dienst statt direkter Bridge-Aufrufe | Warmer Cache, Event-Stream und schnelle Antworten für CUxD. |
| Befehle bleiben im v1-Modell | Bestehende CUxD-Geräte und Programme laufen nach dem Wechsel auf API v2 weiter. |
| `curl` und `openssl` als Prozesse | Tcl 8.2 hat kein TLS; beide sind auf allen Zentralen vorhanden (notfalls das `curl` von CUxD). |
| Schlüssel-Pinning statt CA | Die Bridge hat ein selbst signiertes Zertifikat; Pinning beim ersten Kontakt schützt vor späterem Austausch. |
| CCU-Programm als einzige Quelle für Abläufe | Keine zweite Kopie, die auseinanderlaufen kann; Änderungen in der CCU bleiben gültig. |
| Wertelisten wachsen nur | Positionen in Programmen bleiben stabil, auch wenn Szenen gelöscht werden. |
