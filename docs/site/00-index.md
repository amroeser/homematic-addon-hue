---
title: Übersicht
slug: index
section: Handbuch
description: Dokumentation des Addons „Hue für HomeMatic“: Philips Hue in CCU3, OpenCCU und RaspberryMatic.
---
# Hue für HomeMatic

<p class="lead">Das Addon verbindet Philips Hue mit deiner HomeMatic-Zentrale. Lampen, Räume und Szenen werden zu CUxD-Geräten, die du in Programmen nutzt wie jedes andere HomeMatic-Gerät. Änderungen aus der Hue-App kommen in Echtzeit zurück.</p>

<div class="cards">
<a class="card" href="installation.html"><b>Installieren und einrichten</b><span>Paket installieren, Bridge verbinden, Lampen übernehmen.</span></a>
<a class="card" href="bedienung.html"><b>Die Addon-Seite</b><span>Räume, Szenen, Sensoren, Lampen ohne Hue und Abläufe.</span></a>
<a class="card" href="homematic.html"><b>In HomeMatic nutzen</b><span>CUxD-Geräte, Programme, Szenen-Listen, Systemvariablen.</span></a>
<a class="card" href="befehle.html"><b>Befehlsreferenz</b><span>Alle Befehle und Parameter von <code>hue.tcl</code>.</span></a>
<a class="card" href="einstellungen.html"><b>Einstellungen</b><span>Jede Option mit Vorgabe und Wirkung.</span></a>
<a class="card" href="fehlersuche.html"><b>Fehlersuche</b><span>Diagnose lesen, Protokolle, typische Probleme.</span></a>
</div>

## So hängt alles zusammen

<figure class="diagram">
<div class="flow">
<div class="box"><b>Taster, Sensor, Zeit</b>HomeMatic-Geräte lösen Programme aus</div>
<div class="arrow">startet</div>
<div class="box"><b>CCU-Programm</b>WebUI oder Abläufe im Addon</div>
<div class="arrow">schaltet</div>
<div class="box"><b>CUxD-Gerät</b>Raum, Lampe oder Szenen-Taste</div>
<div class="arrow">ruft auf</div>
<div class="box hl"><b>Addon</b><code>hue.tcl</code> und der Hue-Dienst</div>
<div class="arrow">HTTPS</div>
<div class="box"><b>Hue Bridge</b>schaltet die Lampen</div>
</div>
<figcaption>Der Weg zurück läuft genauso: Schaltest du in der Hue-App, meldet die Bridge das sofort, und das Addon aktualisiert CUxD-Geräte und Systemvariablen.</figcaption>
</figure>

Daraus folgt eine wichtige Regel für die Fehlersuche: Schalten Programme nicht, kann das Problem an jeder Stelle der Kette liegen, auch vor dem Addon. Die [Diagnose](fehlersuche.html#die-diagnose-lesen) prüft deshalb auch, ob sich die HomeMatic-Geräte noch bei der CCU melden.

## Was das Addon kann

| Bereich | Was es tut |
|---|---|
| **Echtzeit** | Schaltest du in der Hue-App oder am Hue-Schalter, weiß HomeMatic es sofort (Event-Stream der API v2). |
| **Räume und Szenen** | Jeder Raum und jede Zone wird ein CUxD-Gerät. Szenen rufst du über Auswahllisten oder Szenen-Tasten auf, ohne Befehle zu tippen. |
| **Hue API v2** | HTTPS mit gepinntem Bridge-Schlüssel, Farbverläufe, Effekte, Sonnenaufgang. Alte Bridges laufen automatisch über API v1. |
| **Sensoren** | Bewegung, Helligkeit, Temperatur und Tasten von Hue-Geräten landen in Systemvariablen. |
| **Lampen ohne Hue** | Shellys und HomeMatic-Aktoren schalten mit ihrem Hue-Raum mit. |
| **Abläufe** | Alle CCU-Programme als Bild, mit Editor, Warnungen und Vorschau. |
| **Diagnose** | Dienst, Bridge, Echtzeit, Funk der CCU, Version, Protokolle und ein Testfeld für Befehle. |
| **Updates** | Mit einem Klick auf der Addon-Seite, mit Prüfsumme. |

## Für wen welche Seite

- **Du richtest das Addon ein oder nutzt es:** Lies die Seiten unter *Handbuch*, am besten in der Reihenfolge links.
- **Du entwickelst am Addon oder willst genau wissen, wie es arbeitet:** Unter *Technik* stehen [Architektur](architektur.html), [Schnittstellen](schnittstellen.html), das [Datenmodell der Abläufe](ablaeufe.html), [Entwicklung und Release](entwicklung.html) und das [Sicherheitsmodell](sicherheit.html).

> [!tip] Die Suche oben findet jeden Abschnitt. Mit <kbd>/</kbd> springst du direkt hinein, Umlaute darfst du auch als „ae“, „oe“, „ue“ schreiben.

## Wo diese Dokumentation steht

- online: [amroeser.github.io/homematic-addon-hue/docs/](https://amroeser.github.io/homematic-addon-hue/docs/)
- auf deiner CCU, auch ohne Internet: *Dokumentation* in der Navigation der Addon-Seite oder `http://<ccu>/addons/hue/docs/`. Sie passt dort immer zur installierten Version.

## Hilfe und Fehler melden

- Fragen und Fehler: [Issues auf GitHub](https://github.com/amroeser/homematic-addon-hue/issues). Hänge die Debug-Daten aus der Diagnose an und entferne vorher `username` und `clientkey`.
- Sicherheitslücken bitte nicht als Issue, sondern wie unter [Sicherheit](sicherheit.html#schwachstellen-melden) beschrieben.
- Was sich geändert hat, steht im [Changelog](https://github.com/amroeser/homematic-addon-hue/blob/master/CHANGELOG.md).
