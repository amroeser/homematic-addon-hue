---
title: Schnittstellen
slug: schnittstellen
section: Technik
description: Protokoll von hued, REST-API der Addon-Seite, log.cgi, debug.cgi, update.cgi, Konfigurationsdatei und Pfade.
---
# Schnittstellen

Alle Schnittstellen, über die die Teile des Addons miteinander und mit der CCU sprechen. Die REST-API ist für die Addon-Seite gebaut, nicht als öffentliche API: Pfade können sich zwischen Versionen ändern.

## Protokoll des Hue-Dienstes

`hued` lauscht auf `127.0.0.1:1919` (`hued_address`, `hued_port` in `lib/hue.tcl`). Jede Verbindung trägt genau eine Zeile Text und erhält eine Antwort, danach wird sie geschlossen. `hue::hued_command` kapselt das.

| Befehl | Antwort |
|---|---|
| `object_action <bridge> <light\|group> <id> <params>` | Ergebnis des Befehls, bei API v2 als JSON mit `api`, `rid`, `body` |
| `object_state <bridge> <typ> <id>` | Zustand aus dem Cache als Tcl-Liste |
| `update_object_state <bridge> <typ> <id> [sek]` | Zustand neu abgleichen, sofort oder nach `sek` Sekunden. Antwort ist eine leere Zeile. |
| `objects <bridge>` | Lampen, Räume, Szenen, Sensoren als JSON für die Addon-Seite |
| `reload` | Konfiguration neu lesen, Event-Streams neu aufbauen |
| `reload_extras` | Nur die Lampen ohne Hue neu lesen |
| `status` | Zustand des Dienstes als JSON für die Diagnose |

Der Dienst nimmt Befehle ohne Authentifizierung an, aber nur von der CCU selbst. Siehe [Sicherheit](sicherheit.html#lokaler-dienst).

## REST-API der Addon-Seite

```
/addons/hue/rest.cgi?sid=@<session>@&path=<pfad>[&live=1]
```

Methoden `GET`, `POST`, `PUT`, `DELETE`, Body als JSON. Antworten sind JSON. Fehler kommen als `{"error":"…"}` mit HTTP-Status 400, 401, 404, 405, 409, 502 oder 503. Jeder Pfad außer `login` prüft die Session, siehe [Sicherheit](sicherheit.html#authentifizierung-der-addon-seite).

### Sitzung und Allgemeines

| Pfad | Methode | Wirkung |
|---|---|---|
| `login` | POST | `{username, password}` an die Anmeldung der CCU, liefert eine Session-ID |
| `get_session` | GET | Angemeldeter Benutzer |
| `version` | GET | Version des Addons |
| `test-command` | PUT | `{args:[…]}` oder `{command:"…"}`: führt ausschließlich `hue.tcl` aus, liefert `{output, exitcode}` |
| `truncate-log` | GET | Protokoll und Fehlerprotokoll leeren |

### Einstellungen und Bridges

| Pfad | Methode | Wirkung |
|---|---|---|
| `config` | GET | Alle Einstellungen mit `default` und `value` sowie alle Bridges |
| `config/global` | PUT | Einstellungen speichern, nur bekannte Schlüssel (`global_config_keys`), danach `reload` |
| `config/bridge/<id>` | PUT, DELETE | Bridge ändern oder entfernen |
| `discover-bridges` | GET | Bridges im Netz und über die Hue-Dienste |
| `establish-link` | POST | Mit Bridge koppeln (Knopf), speichert App-Key und Client-Key |
| `bridges/<id>/info` | GET | Name, Modell, Firmware, Schnittstelle |
| `bridges/<id>/objects` | GET | Lampen, Räume, Szenen, Sensoren. `live=1` liest an `hued` vorbei. |
| `bridges/<id>/scene` | POST | Neue Szene aus Vorlage `{group, name, bri, ct, colors}`, 409 bei gleichem Namen. Nur API v2. |
| `bridges/<id>/system` | GET | Internet, Hue-Konto, Fernzugriff, Updates, Apps mit Zugriff |
| `bridges/<id>/swupdate` | POST | `{action, on, time}`: Updates installieren oder automatisch einplanen |
| `bridges/<id>/repin` | POST | TLS-Schlüssel neu einlesen |
| `bridges/<id>/request` | POST | Beliebige Anfrage an die Bridge (Diagnose) |

### CUxD und Systemvariablen

| Pfad | Methode | Wirkung |
|---|---|---|
| `get-cuxd-device-map` | GET | Welche CUxD-Geräte welches Hue-Objekt steuern, mit CCU-Namen |
| `get-used-cuxd-device-serials` | GET | Belegte Seriennummern |
| `create-cuxd-device` | POST | CUxD-Gerät anlegen (Typ, Objekt, Name, optional Szene) |
| `create-sysvars` | POST | Fehlende Systemvariablen für Sensoren anlegen |
| `rgb-to-xybri` | POST | Farbe umrechnen |

### Abläufe

| Pfad | Methode | Wirkung |
|---|---|---|
| `flows` | GET | Alle Programme als Graph |
| `flows/catalog`, `flows/links` | GET | Wählbare Geräte und Werte, Direktverknüpfungen (5 Minuten gepuffert) |
| `flows/<id>` | GET | Ein Programm als Flow mit `rev` |
| `flows/<id>/backups`, `flows/<id>/backups/<datei>` | GET | Sicherungen auflisten, eine laden |
| `flows/save` | POST | `{id, rev, flow}`, 409 bei geändertem Programm |
| `flows/values` | POST | Werte für die Vorschau |
| `flows/<id>/run` | POST | Programm einmal ausführen |
| `flows/create`, `flows/<id>/update\|active\|delete` | POST | Einfache Abläufe anlegen, ändern, pausieren, löschen |

Das Datenmodell steht unter [Abläufe: Datenmodell](ablaeufe.html).

### Lampen ohne Hue, Dienst, CCU, Update

| Pfad | Methode | Wirkung |
|---|---|---|
| `extras/<bridge>` | GET | Zuordnungen der Bridge |
| `extras/<bridge>/candidates` | GET | Mögliche CCU-Kanäle mit Vorschlägen |
| `extras/<bridge>/room\|scene` | POST | Kanal zuordnen, Modus `both`, `on`, `off`, `none` |
| `extras/<bridge>/follow` | POST | *Auch bei Hue-App und Hue-Schaltern* |
| `extras/<bridge>/switch` | POST | Kanal schalten |
| `hued/pid`, `hued/status` | GET | Prozessnummer, Zustand des Dienstes |
| `hued/restart` | POST | Dienst neu starten |
| `ccu/health` | GET | Melden sich die HomeMatic-Geräte noch? Siehe unten. |
| `update/check` | GET | `{installed, latest, available, url}` |
| `update/install` | POST | Ein-Klick-Update starten |

### `ccu/health`

```json
{
  "now": 1796725800,
  "limit_minutes": 60,
  "interfaces": [
    {"name": "HmIP-RF", "datapoints": 412, "newest": 1796711400, "age": 14400, "stale": true},
    {"name": "BidCos-RF", "datapoints": 96, "newest": 1796725620, "age": 180, "stale": false}
  ],
  "program": {"newest": 1796710500, "name": "Flur Licht"}
}
```

Zeiten sind Unix-Sekunden der CCU. Fehlt eine Schnittstelle, hat sie sich nie gemeldet oder ist nicht vorhanden. Mit `limit_minutes` 0 ist `stale` immer `false`. Die Abfrage läuft über alle Datenpunkte der CCU und dauert 1 bis 2 Sekunden.

## Protokolle, Debug-Daten, Versionsabfrage

| Aufruf | Session | Antwort |
|---|---|---|
| `log.cgi?sid=@…@` | ja | Protokoll als Text |
| `log.cgi?sid=@…@&lines=500` | ja | Nur die letzten 500 Zeilen. `0` oder ohne Angabe: alles. Höchstens 6 Ziffern. |
| `log.cgi?sid=@…@&kind=errors` | ja | Fehlerprotokoll, auch mit `lines` |
| `debug.cgi?sid=@…@` | ja | Debug-Daten als Download |
| `update.cgi` | nein | Neueste Version für die Zusatzsoftware-Seite der CCU, mit `?cmd=download` Weiterleitung zum Release |

## Konfigurationsdatei

`/usr/local/addons/hue/etc/hue.conf` ist eine INI-Datei. Das Addon schreibt sie selbst, von Hand ändern ist selten nötig. Danach `hued` neu starten oder in der Diagnose *Neu starten* klicken.

```ini
[global]
api_version=auto              ; auto | v1 | v2
eventstream=1
https_verify=fingerprint      ; none | fingerprint | strict
poll_state_interval=5
log_level=0                   ; 0 aus … 4 Debug
api_log=off                   ; off | command | status | info | all
api_connect_timeout=0
unreachable_update_mode=as_reachable
full_bri_when_turning_on=0
reflect_bri_in_rgb=1
remove_transitiontime_when_turning_off=cuxd
scene_sysvars=0
scene_switch_state=scene      ; scene | room
shelly_sync=1
ccu_silence_minutes=60        ; 0 = Prüfung aus

[extras]
; Lampen ohne Hue je Raum und Szene, verwaltet von lib/extras.tcl

[bridge_001788fffe000000]
name=Wohnung
ip=192.168.1.20
port=80
https_port=443
username=<App-Key der Bridge>
clientkey=<Client-Key, nur API v2>
tls_pubkey_sha256=<SHA-256 des öffentlichen Schlüssels>
```

Die Bedeutung jeder Einstellung steht unter [Einstellungen](einstellungen.html).

## Umgebungsvariablen

Für Tests und Entwicklung lassen sich Pfade umlenken. Auf der CCU sind sie nicht gesetzt.

| Variable | Wirkung |
|---|---|
| `HUE_ADDON_DIR` | Anderes Addon-Verzeichnis |
| `HUE_CONF` | Andere `hue.conf` |
| `HUE_LOG_FILE` | Anderes Protokoll |
| `HUE_ERROR_LOG_FILE` | Anderes Fehlerprotokoll |
| `HUE_LOCK_PORT` | Erster Port der Sperren statt 11200 |
| `HUE_FLOW_BACKUP_DIR` | Anderes Verzeichnis für Programm-Sicherungen |
| `HUE_UPDATE_URL` | Andere Quelle für das Ein-Klick-Update |
| `HUE_TEST` | Testbetrieb: ReGa-Aufrufe gehen an die Stubs in `test/stubs.tcl` |

## Pfade auf der CCU

| Pfad | Inhalt |
|---|---|
| `/usr/local/addons/hue/` | Addon |
| `/usr/local/addons/hue/etc/hue.conf` | Einstellungen und Bridges |
| `/usr/local/etc/config/addons/www/hue` | Link auf `www/`, erreichbar unter `/addons/hue/` |
| `/usr/local/etc/config/rc.d/hue` | Start, Stopp, Deinstallation |
| `/usr/local/etc/config/hue.conf.bak` | Sicherung der Einstellungen |
| `/usr/local/etc/config/hue-flow-backups/` | Sicherungen geänderter Programme, die letzten 40 |
| `/usr/local/etc/config/hue-errors.log` | Fehler und Warnungen, übersteht Neustarts, höchstens 100 kB |
| `/tmp/hue-addon-log.txt` | Protokoll, höchstens 1 MB, weg nach Neustart |
| `/tmp/hue-install.log`, `/tmp/hue-update.log` | Letzte Installation, letztes Ein-Klick-Update |
| `/tmp/hue-flow-links.json` | Puffer der Direktverknüpfungen |
| `/usr/local/tmp/hue-update/` | Entpacktes Update während der Installation |
