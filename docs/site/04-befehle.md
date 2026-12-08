---
title: Befehlsreferenz
slug: befehle
section: Handbuch
description: Alle Befehle und Parameter von hue.tcl, Beispiele und die Übersetzung nach API v2.
---
# Befehlsreferenz

Alle CUxD-Geräte des Addons und alle Skripte rufen dieselbe Befehlszeile auf:

```
/usr/local/addons/hue/hue.tcl <bridge-id> <befehl> [parameter:wert] ...
```

Die Bridge-ID steht in den *Technischen Angaben* jeder Lampe und unter *Einstellungen → Bridges*. Ohne Argumente zeigt `hue.tcl` die verfügbaren Bridge-IDs und Befehle.

> [!tip] Jeden Befehl kannst du gefahrlos unter *Diagnose → Befehl ausprobieren* testen. Die Ausgabe nennt bei einem Fehler den Grund, etwa `Light 1 not found on bridge …`.

## Befehle

| Befehl | Wirkung |
|---|---|
| `light <id>` | Eine Lampe steuern. ID aus API v1 (Nummer) oder v2 (UUID). |
| `group <id>` | Raum, Zone oder Gruppe steuern. `0` = alle Lampen der Bridge. |
| `request <methode> <pfad> [json]` | Beliebige Anfrage an API v1, z. B. `request GET lights` |
| `request_v2 <methode> <pfad> [json]` | Beliebige Anfrage an API v2, z. B. `request_v2 GET resource/light` |

`request` und `request_v2` gehen direkt an die Bridge, ohne den Hue-Dienst. Sie eignen sich zum Nachsehen und für Sonderfälle. Methoden: `GET`, `POST`, `PUT`, `DELETE`.

### Welche ID?

- **Nummern** (`light 3`, `group 1`) stammen aus API v1. Bestehende Geräte nutzen sie, und sie funktionieren unter API v2 weiter: Das Addon ordnet sie zu.
- **UUIDs** (`light 3f1c…`) stammen aus API v2.
- Eine Nummer kann nach dem Neu-Anlernen einer Lampe oder dem Zurücksetzen der Bridge verschwinden oder auf eine andere Lampe zeigen. Räume (`group`) sind dagegen stabil, solange du sie in der Hue-App nicht löschst.

## Parameter

| Parameter | Werte | Wirkung |
|---|---|---|
| `on` | `true`, `false` | Ein- oder ausschalten |
| `bri` | `1`–`254` | Helligkeit, `0` schaltet aus |
| `bri_inc` | `-254`–`254` | Helligkeit relativ |
| `ct` | `153`–`500` Mirek | Weißton (153 ≈ 6500 K, 500 ≈ 2000 K), begrenzt auf den Bereich der Lampe |
| `ct_inc` | `-347`–`347` | Weißton relativ |
| `hue`, `sat` | `0`–`65535`, `0`–`254` | Farbton, Sättigung |
| `hue_inc`, `sat_inc` | | relativ |
| `xy` | `0.3,0.4` | Farbe als CIE-Koordinaten |
| `rgb`, `rgb_bri` | `255,80,0` | Farbe als RGB, `rgb_bri` setzt auch die Helligkeit |
| `transitiontime` | Zehntelsekunden | Übergang, `10` = 1 s |
| `alert` | `select`, `lselect`, `none` | Blinken |
| `effect` | `none`, `colorloop`, `candle`, `fire`, `sparkle`, `prism`, `glisten`, `opal`, `underwater`, `cosmos`, `sunbeam`, `enchant` | `colorloop` über API v1, die übrigen über API v2 |
| `scene` | ID oder Name | Szene aufrufen. Namen werden tolerant gefunden: Groß- und Kleinschreibung, Leerzeichen (`_`) und Umlaute spielen keine Rolle. Die ID ist am robustesten. |
| `sleep` | Millisekunden | Vorher warten |
| `bri_mode` | `abs`, `inc` | `inc` erhält Helligkeitsunterschiede im Raum |
| `group_mode` | `auto`, `group`, `lights` | `lights` schickt Raumbefehle einzeln an jede Lampe. `auto` (Vorgabe) nimmt unter API v2 den Raumbefehl, unter API v1 einzelne Lampen. |
| `extras` | `false` | Raumbefehl nur für die Hue-Lampen. Zugeordnete [Lampen ohne Hue](bedienung.html#lampen-ohne-hue) bleiben, wie sie sind. |

### Nur mit API v2

| Parameter | Werte | Wirkung |
|---|---|---|
| `gradient` | `ff0000,ff8800,0000ff` | Farbverlauf auf Gradient-Lampen, 2 bis 5 Farben |
| `gradient_mode` | `interpolated_palette`, `interpolated_palette_mirrored`, `random_pixelated` | Art des Verlaufs |
| `timed_effect` | `sunrise`, `sunset`, `none` | Über `transitiontime`, Standard 30 Minuten |
| `speed` | `0`–`1` | Tempo eines Effekts oder Übergangs |
| `signal` | `on_off`, `on_off_color`, `alternating`, `no_signal` | Signal geben, mit `signal_duration` (Sekunden) und `signal_color` |
| `identify` | `true` | Einmal blinken zur Identifikation |

> [!warn] In CUxD-Befehlen trennt ein `;` die Zeile. Mehrere Farben trennst du deshalb mit Komma.

## Beispiele

```sh
# Lampe 1 an, Helligkeit 200, warmweiß, Übergang 2 Sekunden
hue.tcl 0017881234abcd light 1 on:true bri:200 ct:300 transitiontime:20

# Kerze, langsam
hue.tcl 0017881234abcd light 2 effect:candle speed:0.3

# Farbverlauf auf einem Lightstrip Gradient
hue.tcl 0017881234abcd light 3 gradient:ff0000,ff8800,0000ff

# Szene im Raum 1 aufrufen
hue.tcl 0017881234abcd group 1 scene:Entspannen

# Raum 1 an, aber die Shelly-Deckenlampe bleibt aus
hue.tcl 0017881234abcd group 1 on:true extras:false

# Alle Lampen aus
hue.tcl 0017881234abcd group 0 on:false

# Alle Lampen der Bridge als JSON (API v2)
hue.tcl 0017881234abcd request_v2 GET resource/light
```

## Wie CUxD-Werte zu Parametern werden

Wird `hue.tcl` von einem CUxD-Gerät aufgerufen, liest es die Werte aus der Umgebung, die CUxD setzt, und baut daraus Parameter:

| CUxD | Wird zu |
|---|---|
| Farbgerät: Helligkeit (`CUXD_VALUE` von `CUXD_MAXVALUE`) | `bri` (umgerechnet auf 0 bis 254) |
| Farbgerät: Farbe (`CUXD_RGBW`) | Farbe im Farbraum der Lampe, mit *Helligkeit im RGB-Wert* auch die Helligkeit |
| Farbgerät: Weiß (`CUXD_WHITE`, 2000 bis 6500 Kelvin) | `ct` (Mirek) |
| Getrennte Kanäle: Kanal 2, 3, 4, 5 (`CUXD_VALUE<n>`) | `bri`, `ct`, `hue`, `sat` |
| Getrennte Kanäle: Kanal 1 | Zustand von der Bridge neu lesen, nichts schalten |

Beim Farbgerät meldet CUxD in `CUXD_CHANGED`, welche Werte sich geändert haben. Nur diese gehen an die Bridge.

## Übersetzung nach API v2

Befehle bleiben immer im Modell der API v1. Läuft eine Bridge über API v2, übersetzt das Addon sie. Deshalb laufen bestehende Geräte und Programme nach dem Wechsel unverändert weiter.

| v1 | v2 |
|---|---|
| `on` | `on.on` |
| `bri`, `bri_inc` | `dimming.brightness` in %, `dimming_delta` |
| `ct`, `ct_inc` | `color_temperature.mirek`, `color_temperature_delta` |
| `xy`, `rgb`, `hue`, `sat` | `color.xy` im Farbraum der Lampe |
| `transitiontime` | `dynamics.duration` in ms |
| `alert:select` | `alert.action: breathe` |
| `effect` | `effects.effect`, mit `speed` als `effects_v2` |
| `scene` | `PUT resource/scene/<id>` mit `recall` |
| `light <n>` / `group <n>` | Ressource mit `id_v1` = `/lights/<n>` bzw. `grouped_light` von `/groups/<n>` |
| `group 0` | `grouped_light` von `bridge_home` |

Die Antwort zeigt, was tatsächlich gesendet wurde, zum Beispiel:

```
{"ok":true,"api":"v2","rid":"c3a563d0-…","body":{"alert":{"action":"breathe"}}}
```
