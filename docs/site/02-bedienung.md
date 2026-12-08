---
title: Die Addon-Seite
slug: bedienung
section: Handbuch
description: Räume, Lampen, Szenen, Sensoren, Lampen ohne Hue und Abläufe auf der Addon-Seite.
---
# Die Addon-Seite

Die Addon-Seite erreichst du über *Einstellungen → Systemsteuerung → Zusatzsoftware → Philips Hue → Einstellen* oder direkt unter `http://<ccu>/addons/hue/`. Sie nutzt die Anmeldung der CCU. Hell und dunkel richten sich nach deinem Gerät, die Sprache wählst du unten links.

| Bereich | Wofür |
|---|---|
| **Räume** | Lampen und Räume schalten, Szenen, HomeMatic-Geräte anlegen |
| **Sensoren** | Werte von Hue-Sensoren und -Tasten, Systemvariablen anlegen |
| **Abläufe** | Alle CCU-Programme als Bild, Editor |
| **Einstellungen** | Bridges, Verbindung, Verhalten, siehe [Einstellungen](einstellungen.html) |
| **Diagnose** | Zustand von Dienst, Bridge und CCU, Befehle testen, Protokolle, siehe [Fehlersuche](fehlersuche.html) |
| **Kurzanleitung** | Die Einführung vom ersten Start |

Ein Ausrufezeichen an *Diagnose* bedeutet, dass etwas nicht stimmt. Eine Zahl an *Räume* zeigt, wie viele Räume, Zonen oder Lampen noch kein HomeMatic-Gerät haben.

## Räume

Die Seite zeigt jeden Raum mit seinen Lampen. Jede Lampe leuchtet in ihrer echten Farbe und Helligkeit, und zwar live. Antippen schaltet, *Alle an* und *Aus* schalten den ganzen Raum, *Alles aus* oben alle Lampen.

Ein Raum mit dem Hinweis *In HomeMatic* hat schon ein CUxD-Gerät. Fehlen noch Geräte, bietet ein Hinweis oben an, sie mit einem Klick anzulegen.

### Details einer Lampe oder eines Raums

*Details* öffnet alles an einem Ort:

- **Helligkeit, Weißton, Farbe**, bei passenden Lampen auch **Effekte** (Kerze, Kaminfeuer, Funkeln, Prisma, Glitzern, Opal, Unterwasser, Kosmos, Sonnenstrahl, Zauber)
- **Aktionen:** *Blinken* und *Sonnenaufgang, 10 Minuten*
- **HomeMatic:** das verbundene CUxD-Gerät oder *Zu HomeMatic hinzufügen* mit Gerätetyp und Namen (Typen unter [CUxD-Geräte](homematic.html#cuxd-geraete))
- **Technische Angaben:** IDs für API v1 und v2, die Bridge-ID und ein fertiger Befehl zum Kopieren, siehe [Befehle](befehle.html)

Bei Räumen kommen die Szenen, *Szenen als Tasten*, *Szenen in Programmen* und die [Lampen ohne Hue](#lampen-ohne-hue) dazu.

## Szenen

Unter jedem Raum stehen seine Szenen als Kacheln in den Farben ihrer Lampen. Die aktive Szene ist markiert, ein Klick ruft eine Szene auf. Szenen aus der Hue-App erscheinen automatisch.

### Neue Szene aus einer Vorlage

*Neue Szene* legt eine Szene direkt auf der Bridge an. Sie erscheint danach auch in der Hue-App, in den Szenen-Listen der CCU und im Ablauf-Editor.

| Gruppe | Vorlagen |
|---|---|
| **Weißtöne** | Warmweiß, Gemütlich, Lesen, Konzentrieren, Tageslicht, Nachtlicht |
| **Farben** | Abendrot, Meeresblau, Waldlicht, Polarlicht, Lagerfeuer, Lavendel, Kino, Party |

Name und Helligkeit sind änderbar. Farblampen bekommen die Farben reihum, weiße Lampen ein passendes Weiß. Gibt es im Raum schon eine Szene mit dem Namen, lehnt das Addon ab. Die Szenengalerie der Hue-App selbst ist über die Bridge nicht abrufbar. Benötigt API v2.

### Szenen in HomeMatic

Zwei Wege bringen Szenen in Programme, beide ohne CUxD-Befehle:

- **Szenen in Programmen:** eine Systemvariable „Hue Szene <Raum>“ als Auswahlliste je Raum. Einschalten in den Raum-Details oder global unter [Einstellungen](einstellungen.html#verbindung). Details unter [Szenen in Programmen](homematic.html#szenen-in-programmen).
- **Szenen als Tasten:** eine CUxD-Taste je Szene, für Fernbedienungen und Wandtaster. Details unter [Szenen-Tasten](homematic.html#szenen-tasten).

## Sensoren

Die Seite zeigt Bewegungsmelder, Helligkeit, Temperatur und Tasten deiner Hue-Geräte mit ihren aktuellen Werten. Neben jedem Wert steht, ob die passende Systemvariable schon existiert. *Fehlende Variablen anlegen* legt alle mit einem Klick an. Danach schreibt das Addon jeden neuen Wert sofort hinein. Namen und Typen stehen unter [Systemvariablen](homematic.html#systemvariablen).

Mit einer Bridge Pro erscheinen zusätzlich die MotionAware-Bereiche: Die Lampen selbst erkennen dort Bewegung. Sensoren gibt es nur mit API v2.

## Lampen ohne Hue

Unter *Weitere Lampen* in den Details eines Raums ordnest du Lampen zu, die nicht von Hue sind: einen Shelly hinter einem CUxD-Schalter, eine HomeMatic-Steckdose oder einen HomeMatic-IP-Aktor. Sie erscheinen als Kacheln im Raum und schalten mit ihm.

- **Vorschläge:** Das Addon schlägt Geräte vor, deren CCU-Raum oder Name zum Hue-Raum passt.
- **Je Lampe:** *Mit dem Raum einschalten* und *Mit dem Raum ausschalten* getrennt. So geht auch „nur an“ oder „gar nicht“ (dann nur über Szenen oder von Hand).
- **Je Raum:** *Auch bei Hue-App und Hue-Schaltern*. Aus bedeutet: Sie folgen nur, wenn der Raum über HomeMatic geschaltet wird (Addon-Seite, CUxD-Raumgerät, Programm).
- **Je Szene:** an, aus oder unverändert.
- **Einmalig nur Hue:** in den Raum-Details *Nur die Hue-Lampen schalten: An / Aus*, im Befehl der Parameter `extras:false`.

Eine einzelne Hue-Lampe schaltet sie nie mit, nur der Raum. Geschaltet wird über die CCU, deine Geräte und Programme bleiben, wie sie sind. Benötigt API v2.

## Abläufe

*Abläufe* zeigt alle CCU-Programme als Bild: Taste, Programm und was geschaltet wird, verbunden durch Linien. So siehst du auf einen Blick, welche Taste was schaltet.

### Der Editor

Ein Klick öffnet einen Ablauf, *Neuer Ablauf* legt einen an:

- **links die Auslöser:** Taste (kurz, lang), Gerät, Systemvariable, Zeit
- **in der Mitte die Bedingung:** „nur prüfen“-Werte, Zeiträume, Tag und Nacht
- **rechts die Aktionen** für *Ja* und *Nein*, mit *Sonst, wenn* und Verzögerungen

Die **Vorschau** zeigt mit den aktuellen Werten, welcher Zweig jetzt liefe, ohne etwas zu schalten. *Jetzt ausführen* führt den Ablauf einmal wirklich aus. *Rückgängig* (auch <kbd>Strg</kbd>/<kbd>⌘</kbd>+<kbd>Z</kbd>) nimmt Änderungen vor dem Speichern zurück, frühere Fassungen lassen sich laden.

### Warnungen und Tipps

Der Editor prüft schon beim Bearbeiten alle aktiven Programme gemeinsam:

- dieselbe Taste in mehreren Programmen
- widersprüchliche Aktionen für dieselbe Taste, etwa „an“ und „aus“, oder zweimal „umschalten“, das sich aufhebt
- Tasten, die in der CCU zusätzlich direkt mit einem Aktor verknüpft sind
- Programme ohne Auslöser

Tipps schlagen Vereinfachungen vor, zum Beispiel „umschalten“ statt „wenn aus, dann an, sonst aus“, und lassen sich mit einem Klick übernehmen.

### Was beim Speichern passiert

Das Programm in der CCU bleibt die einzige Kopie. Du kannst also hier oder in der WebUI ändern. Wurde es inzwischen in der CCU geändert, warnt der Editor, statt zu überschreiben. Vor jeder Änderung sichert das Addon das Programm nach `/usr/local/etc/config/hue-flow-backups` (die letzten 40).

> [!note] Programme mit Skripten oder ungewöhnlich gemischtem „und“/„oder“ zeigt der Editor nur an. Ändern kannst du sie weiter in der WebUI unter *Programme*. Den technischen Aufbau beschreibt [Abläufe: Datenmodell](ablaeufe.html).

## Bridge und Hue-Konto

In der Diagnose steht je Bridge ein Abschnitt *Bridge und Hue-Konto*:

- ob die Bridge mit dem Internet und einem Hue-Konto verbunden und von unterwegs erreichbar ist
- **Updates** der Bridge und aller Geräte, mit einem Klick zu installieren oder automatisch zu einer festen Uhrzeit
- **Apps mit Zugriff:** jede App, die je mit der Bridge gekoppelt wurde, mit letzter Nutzung. Praktisch bei Mieter- oder Besitzerwechsel. Entfernen lassen sie sich nur im Hue-Konto.
