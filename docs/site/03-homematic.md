---
title: In HomeMatic nutzen
slug: homematic
section: Handbuch
description: CUxD-Geräte, Szenen in Programmen, Szenen-Tasten, Systemvariablen, Skripte und Shelly-Abgleich.
---
# In HomeMatic nutzen

Für die CCU sind Hue-Räume und -Lampen normale Geräte. In WebUI-Programmen wählst du sie aus wie jeden anderen Aktor.

## CUxD-Geräte

Das Addon legt drei Arten von CUxD-Geräten an:

| Gerät | Kann | Gut für |
|---|---|---|
| **Farbe und Helligkeit** (`VIR-LG-RGBW-DIM`) | Schalten, Dimmen, Farbe, Weißton | Lampen und Räume, empfohlen |
| **Getrennte Kanäle** (Multi-DIM) | Kanal 2 Helligkeit, 3 Weißton, 4 Farbton, 5 Sättigung. Kanal 1 liest den Status neu. | Programme, die einzelne Werte setzen |
| **Nur schalten** (`VIR-LG-ONOFF`) | An und aus | Steckdosen, einfache Lampen |

Jedes Gerät speichert in seinem CUxD-Befehl, welche Bridge und welches Objekt es steuert, zum Beispiel `hue.tcl 0017881234abcd group 1`. Ändert sich der Zustand in der Hue-App, schreibt das Addon ihn zurück ins Gerät, ohne erneut zu schalten.

### Räume statt einzelner Lampen

Ein Gerät je Raum und je Zone ist fast immer die bessere Wahl:

- Ein Raumbefehl schaltet alle Lampen **gleichzeitig mit einem einzigen Funkbefehl** der Bridge. Einzelbefehle an fünf Lampen kommen nacheinander an und belasten das Zigbee-Netz.
- Programme bleiben kurz und gültig, auch wenn du in der Hue-App Lampen tauschst oder hinzufügst.
- Einzelne Lampen fügst du nur hinzu, wo du sie wirklich einzeln brauchst (Details der Lampe → *Zu HomeMatic hinzufügen*).

> [!tip] Was nur Licht betrifft, etwa Hue-Schalter und Hue-Bewegungsmelder, regelt die Bridge selbst am schnellsten. Das funktioniert auch, wenn die CCU gerade neu startet. HomeMatic übernimmt die Logik über Systemgrenzen hinweg: Fenster auf, Licht aus.

## Szenen in Programmen

Schalte *Szenen als Systemvariablen* ein (unter [Einstellungen](einstellungen.html#verbindung), in den Raum-Details oder in der Kurzanleitung). Jeder Raum und jede Zone bekommt dann eine Systemvariable **„Hue Szene <Raum>“** als Werteliste:

- Der Eintrag **„Aus“** schaltet den Raum aus, jeder andere Eintrag ruft die gleichnamige Szene auf.
- Wählst du in der Hue-App eine Szene, steht sie auch hier. Programme können also darauf reagieren.
- Neue Szenen hängt das Addon hinten an, gelöschte markiert es als „(entfernt)“. Die Positionen in deinen Programmen verschieben sich dadurch nie.
- Namen stehen in ASCII (`Kueche` statt `Küche`), weil die CCU intern ISO-8859-1 nutzt.

Beispiel in einem WebUI-Programm:

| Teil | Einstellung |
|---|---|
| **Wenn** | Zeit 7:00, täglich |
| **Dann** | Systemvariable „Hue Szene Schlafzimmer“ auf „Guten Morgen“ |

Benötigt API v2.

## Szenen-Tasten

Für Fernbedienungen und Wandtaster legst du in den Details eines Raums je Szene eine CUxD-Taste an (*Als Taste anlegen*):

- **lang drücken** ruft die Szene auf, **kurz drücken** schaltet den Raum aus
- Die Taste speichert die **Szenen-ID**. Umbenennen in der Hue-App und Umlaute stören deshalb nicht.
- Die Taste steht nur auf „an“, **solange ihre Szene aktiv ist**. Programme, die mit „Umschalten“ zwischen zwei Szenen eines Raums wechseln, schalten so nicht versehentlich aus.

Das Verhalten lässt sich unter [Einstellungen](einstellungen.html#verbindung) mit *Szenen-Tasten zeigen ihre Szene* abschalten. Dann zeigt die Taste wie das Raumgerät den Zustand des Raums.

## Systemvariablen

Existiert eine Systemvariable mit passendem Namen, schreibt das Addon den Wert hinein. Fehlende Variablen für Sensoren legt die Seite *Sensoren* mit einem Klick an.

| Systemvariable | Typ | Inhalt |
|---|---|---|
| `Hue_reachable_<CUxD-Gerät>` | Logikwert | Lampe oder Raum erreichbar |
| `Hue_motion_<bridge>_<id>` | Logikwert | Bewegung |
| `Hue_motionarea_<bridge>_<id>` | Logikwert | Bewegung in einem MotionAware-Bereich (Bridge Pro) |
| `Hue_securityarea_<bridge>_<id>` | Logikwert | Bewegung im selben Bereich für Hue Secure |
| `Hue_lux_<bridge>_<id>` | Zahl | Helligkeit in Lux |
| `Hue_temp_<bridge>_<id>` | Zahl | Temperatur in °C |
| `Hue_button_<bridge>_<id>` | Zeichenkette | Letztes Tastenereignis, z. B. `short_release` |
| `Hue Szene <Raum>` | Werteliste | Szene des Raums, siehe oben |
| `Hue_CCU_radio_ok` | Logikwert | `false`, solange sich die HomeMatic-Geräte nicht mehr melden. Legst du selbst an, siehe [Fehlersuche](fehlersuche.html#homematic-geraete-melden-sich-nicht). |

Tastenereignisse: `initial_press` (gedrückt), `repeat` (gehalten), `short_release` (kurz gedrückt), `long_press` (lang gedrückt), `long_release` (losgelassen), `double_short_release` (doppelt gedrückt).

## Skripte und Effekte

Für alles, was über Schalten, Dimmen und Farbe hinausgeht, etwa Effekte, Sonnenaufgang oder Farbverläufe, rufst du `hue.tcl` über ein CUxD-Exec-Gerät auf (CUxD-Gerätetyp *System → Exec*):

```
! Szene "Entspannen" im Wohnzimmer
dom.GetObject("CUxD.CUX2801001:1.CMD_EXEC").State("/usr/local/addons/hue/hue.tcl 0017881234abcd group 1 scene:Entspannen");

! Sonnenaufgang über 20 Minuten im Schlafzimmer
dom.GetObject("CUxD.CUX2801001:1.CMD_EXEC").State("/usr/local/addons/hue/hue.tcl 0017881234abcd light 6 timed_effect:sunrise transitiontime:12000");

! Kerzenflackern, langsam
dom.GetObject("CUxD.CUX2801001:1.CMD_EXEC").State("/usr/local/addons/hue/hue.tcl 0017881234abcd light 2 effect:candle speed:0.3");
```

Bridge-ID, IDs und einen fertigen Befehl zum Kopieren findest du in den Details jeder Lampe unter *Technische Angaben*. Alle Befehle und Parameter stehen in der [Befehlsreferenz](befehle.html).

> [!warn] In CUxD-Befehlen trennt ein `;` die Zeile. Mehrere Farben trennst du deshalb immer mit Komma, zum Beispiel `gradient:ff0000,ff8800,0000ff`.

## Shelly-Abgleich

CUxD-Schalter, die einen Shelly per URL schalten (`/relay/0?turn=on` oder `/rpc/Switch.Set`), kennen den echten Zustand nicht. Schaltest du am Wandschalter, stünde HomeMatic falsch. Das Addon liest deshalb alle 10 Sekunden das Relais und korrigiert den Schalter per `SET_STATE`, ohne den Befehl erneut auszuführen. Abschaltbar unter [Einstellungen](einstellungen.html#verbindung) mit *Shelly-Zustand abgleichen*.
