---
title: Installieren und einrichten
slug: installation
section: Handbuch
description: Voraussetzungen, Installation, Bridge verbinden, Lampen übernehmen, Updates und Deinstallation.
---
# Installieren und einrichten

In fünf Minuten von der leeren Zentrale zu Lampen, die du in Programmen schaltest.

## Voraussetzungen

| Was | Hinweis |
|---|---|
| **Zentrale** | CCU3 mit Original-Firmware, OpenCCU oder RaspberryMatic. piVCCU und debmatic sind ungetestet. |
| **CUxD** | Muss installiert sein. Das Addon legt seine Geräte als CUxD-Geräte an. [CUxD im HomeMatic-Forum](https://homematic-forum.de/forum/viewforum.php?f=37) |
| **Hue Bridge** | Im selben Netz wie die Zentrale. Am besten mit fester IP-Adresse (DHCP-Reservierung im Router). |
| **Hue-App** | Zum Einrichten von Lampen, Räumen und Szenen. Das Addon nutzt, was du dort anlegst. |

### Welche Bridge welche Schnittstelle nutzt

| Hue Bridge | Schnittstelle |
|---|---|
| Bridge Pro | API v2 wie Bridge v2, dazu MotionAware-Bereiche als Bewegungsmelder |
| Bridge v2 (eckig), aktuelle Firmware | API v2 mit Echtzeit, Szenen-Status, Lampen ohne Hue |
| Bridge v2 mit sehr alter Firmware | API v1, nach einem Firmware-Update in der Hue-App automatisch v2 |
| Bridge v1 (rund) | API v1 |

Die Schnittstelle hängt nur von der Bridge ab, nicht von der Zentrale. Mit der Einstellung *Automatisch* wählt das Addon sie selbst. Einige Funktionen gibt es nur mit API v2: Echtzeit, Sensoren, Szenen-Listen, Lampen ohne Hue, neue Szenen und Effekte außer `colorloop`.

## Installieren

1. [`hm-hue.tar.gz`](https://github.com/amroeser/homematic-addon-hue/releases/latest) aus dem neuesten Release herunterladen. **Nicht entpacken.**
2. In der WebUI der CCU *Einstellungen → Systemsteuerung → Zusatzsoftware* öffnen.
3. Die Datei auswählen, *Installieren* klicken und warten, bis die CCU neu gestartet ist.
4. In der Zusatzsoftware steht jetzt „Philips Hue“. *Einstellen* öffnet die Addon-Seite, alternativ direkt `http://<ccu>/addons/hue/`.

> [!note] Kommst du vom ursprünglichen Hue-Addon (Version 3.x), installierst du einfach darüber. Einstellungen, Bridges, CUxD-Geräte und Programme bleiben erhalten. Alte Geräte mit Lampen-Nummern laufen unter API v2 unverändert weiter.

## Bridge verbinden

Beim ersten Öffnen führt die Addon-Seite durch drei Schritte:

1. **Bridge finden.** Das Addon sucht im Netz und über die Hue-Dienste. Findet es nichts, trag unter *Oder IP-Adresse eingeben* die Adresse der Bridge ein (in der Hue-App unter *Einstellungen → Bridges*).
2. **Verbinden.** *Verbinden* klicken und dann innerhalb der angezeigten Sekunden den runden Knopf oben auf der Bridge drücken. Das Addon erhält einen App-Key und speichert beim ersten HTTPS-Kontakt den Schlüssel der Bridge (Pinning, siehe [Sicherheit](sicherheit.html#verbindung-zur-hue-bridge)).
3. **Lampen übernehmen.** *Alle zu HomeMatic hinzufügen* legt für jeden Raum und jede Zone ein CUxD-Gerät an.

Danach die neuen Geräte im **Posteingang der CCU** mit *Fertig* bestätigen. Erst dann erscheinen sie in Programmen und in der WebUI.

> [!tip] Lege Geräte für Räume und Zonen an, nicht für jede Lampe. Ein Raumbefehl schaltet alle Lampen gleichzeitig mit einem einzigen Funkbefehl der Bridge. Einzelne Lampen nur dort, wo du sie wirklich einzeln brauchst. Warum, steht unter [CUxD-Geräte](homematic.html#cuxd-geraete).

Weitere Bridges fügst du unter *Einstellungen → Bridges → Bridge hinzufügen* hinzu.

## Kurzanleitung

Beim ersten Start erklärt eine kurze, interaktive Anleitung, wie Hue-App, Addon und HomeMatic zusammenspielen. Dort lassen sich auch die [Szenen-Auswahllisten](homematic.html#szenen-in-programmen) direkt einschalten. Du öffnest sie jederzeit wieder über *Kurzanleitung* in der Navigation.

## Updates

Gibt es eine neue Version, meldet die Addon-Seite das in der Diagnose und in der Zusatzsoftware der CCU.

- **Mit einem Klick:** *Diagnose → Jetzt aktualisieren*. Das Addon lädt das Paket aus dem neuesten GitHub-Release, prüft die SHA-256-Prüfsumme und installiert es. Die Seite lädt danach neu.
- **Von Hand:** Neues `hm-hue.tar.gz` wie bei der Installation über *Zusatzsoftware* einspielen.

Deine Einstellungen bleiben in beiden Fällen erhalten. Eine Sicherung liegt in `/usr/local/etc/config/hue.conf.bak`.

## Deinstallieren

*Einstellungen → Systemsteuerung → Zusatzsoftware → Hue → Deinstallieren.* Entfernt werden das Addon, sein Startskript, das Installationsprotokoll und das Fehlerprotokoll.

Bleiben bewusst erhalten:

- die **CUxD-Geräte**: Sie reagieren nicht mehr, Programme behalten aber ihre Verweise. Löschen in CUxD, wenn du sie nicht mehr brauchst.
- die **Systemvariablen** (`Hue_…`, `Hue Szene …`)
- die Sicherung der Einstellungen `hue.conf.bak` und die Programm-Sicherungen in `hue-flow-backups`

Den App-Key entfernst du in der Hue-App unter *Einstellungen → Apps mit Zugriff* bzw. im Hue-Konto.

## debmatic

Für debmatic baut `./pack_addon.sh --deb` ein Debian-Paket mit systemd-Unit. Diese Variante ist ungetestet, siehe [Entwicklung](entwicklung.html#paket-bauen).
