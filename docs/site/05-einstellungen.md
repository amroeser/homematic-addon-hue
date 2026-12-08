---
title: Einstellungen
slug: einstellungen
section: Handbuch
description: Alle Einstellungen des Addons mit Vorgabe, Schlüssel in hue.conf und Wirkung.
---
# Einstellungen

Alle Einstellungen gelten für alle Bridges. Änderungen werden mit *Speichern* in der Leiste unten übernommen, der Hue-Dienst liest sie sofort neu. Gespeichert wird in `/usr/local/addons/hue/etc/hue.conf`, Abschnitt `[global]` (Aufbau unter [Schnittstellen](schnittstellen.html#konfigurationsdatei)).

## Bridges

Liste aller verbundenen Bridges mit Schnittstelle und Echtzeit-Status.

| Aktion | Wirkung |
|---|---|
| **Bridge hinzufügen** | Weitere Bridge suchen und koppeln wie bei der [Einrichtung](installation.html#bridge-verbinden) |
| **Bearbeiten** | Name, IP-Adresse, Port (API v1) und App-Key ändern, oder die Bridge entfernen. CUxD-Geräte bleiben dabei bestehen, reagieren aber nicht mehr. |
| **Schlüssel neu einlesen** | Übernimmt den TLS-Schlüssel der Bridge neu. Nur nötig, wenn die Bridge ersetzt oder zurückgesetzt wurde und das Addon „TLS public key … changed“ meldet. |

## Verbindung

| Einstellung | Vorgabe | Schlüssel | Wirkung |
|---|---|---|---|
| **Schnittstelle** | Automatisch | `api_version` = `auto`, `v2`, `v1` | Automatisch nutzt API v2, wenn die Bridge sie kann. v1 erzwingen ist nur zur Fehlersuche sinnvoll. |
| **Echtzeit-Updates** | an | `eventstream` | Event-Stream der API v2: Änderungen aus der Hue-App erscheinen sofort in HomeMatic. |
| **Szenen als Systemvariablen** | aus | `scene_sysvars` | Je Raum und Zone eine Auswahlliste „Hue Szene <Raum>“, siehe [Szenen in Programmen](homematic.html#szenen-in-programmen). |
| **Szenen-Tasten zeigen ihre Szene** | an | `scene_switch_state` = `scene`, `room` | Eine Szenen-Taste steht nur auf „an“, solange ihre Szene aktiv ist. Aus: Sie zeigt den Zustand des Raums. |
| **Shelly-Zustand abgleichen** | an | `shelly_sync` | Liest alle 10 Sekunden Shellys hinter CUxD-Schaltern aus, siehe [Shelly-Abgleich](homematic.html#shelly-abgleich). |
| **Abfrageintervall** | 5 s | `poll_state_interval` | Wie oft der Zustand abgefragt wird. Mit Echtzeit nur ein Sicherheitsnetz, dann höchstens alle 300 s. |
| **Bridge-Schlüssel prüfen** | an | `https_verify` = `fingerprint`, `none`, `strict` | Lehnt fremde Geräte ab, die sich als Bridge ausgeben. Details unter [Sicherheit](sicherheit.html#verbindung-zur-hue-bridge). |

## Verhalten

| Einstellung | Vorgabe | Schlüssel | Wirkung |
|---|---|---|---|
| **Nicht erreichbare Lampen** | Wie erreichbar | `unreachable_update_mode` = `as_reachable`, `set_off`, `skip_update` | Was das CUxD-Gerät zeigt, wenn die Bridge eine Lampe als nicht erreichbar meldet: den letzten Zustand, „aus“, oder es bleibt unverändert. |
| **Beim Einschalten volle Helligkeit** | aus | `full_bri_when_turning_on` | Einschalten setzt die Helligkeit auf 100 % statt der zuletzt genutzten. |
| **Helligkeit im RGB-Wert** | an | `reflect_bri_in_rgb` | Der RGB-Wert eines Farbgeräts enthält die Helligkeit. |
| **Ausschalten ohne Übergang** | Bei CUxD | `remove_transitiontime_when_turning_off` = `cuxd`, `always`, `never` | Lässt beim Ausschalten die Übergangszeit weg. Sonst setzt die Bridge die Helligkeit nach dem Ausblenden auf das Minimum. |

## Erweitert

| Einstellung | Vorgabe | Schlüssel | Wirkung |
|---|---|---|---|
| **Verbindungs-Timeout** | 0 | `api_connect_timeout` | Millisekunden für den Verbindungsaufbau zur Bridge, 0 = Standard |
| **Raumbefehle drosseln (API v1)** | `5:1000,10:2000` | `group_throttling_settings` | Format Anzahl:Millisekunden. Aus Version 3 übernommen. Der Hue-Dienst wertet den Wert in Version 4 derzeit nicht aus, er bleibt nur für ältere Konfigurationen erhalten. |
| **Protokoll** | Aus | `log_level` = `0` bis `4` | Aus, Fehler, Warnungen, Info, Debug. Fehler und Warnungen landen unabhängig davon im [Fehlerprotokoll](fehlersuche.html#protokolle). |
| **Warnung, wenn Geräte schweigen** | 60 | `ccu_silence_minutes` | Minuten ohne Meldung eines HomeMatic-Geräts, bis die Diagnose warnt. 0 = aus. Siehe [Fehlersuche](fehlersuche.html#homematic-geraete-melden-sich-nicht). |
| **API-Anfragen protokollieren** | Aus | `api_log` = `off`, `command`, `status`, `all` | Schreibt Anfragen an die Bridge ins Protokoll: Befehle, Abfragen oder alle. Nur zur Fehlersuche, das Protokoll wächst schnell. |

> [!tip] Für die Fehlersuche *Protokoll* auf *Debug* stellen, das Problem nachstellen und danach wieder zurückstellen. Debug schreibt viel, und das Protokoll fasst höchstens 1 MB.
