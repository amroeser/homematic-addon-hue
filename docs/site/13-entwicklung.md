---
title: Entwicklung und Release
slug: entwicklung
section: Technik
description: Lokal entwickeln, Tests, Regeln für Tcl 8.2, Dokumentation bauen, Paket bauen und veröffentlichen.
---
# Entwicklung und Release

Alles, was du brauchst, um am Addon zu arbeiten: lokal starten, testen, dokumentieren und veröffentlichen.

## Voraussetzungen

| Werkzeug | Wofür |
|---|---|
| Tcl 8.6 (`tclsh8.6`) | Addon-Code ausführen. Auf macOS z. B. über Homebrew `tcl-tk`. |
| Python 3 | Simulierte Bridge, Tests, Entwicklungsserver, Dokumentation, SBOM |
| `curl`, `openssl` | Wie auf der CCU: TLS zur Bridge, Schlüssel-Pinning |
| Node.js | Optional: Tests der Ablauf-Logik im Browser-Code (`fe_*_test.js`) |
| Docker | Optional: Tests mit dem Tcl einer echten Firmware |

## Lokal starten

```sh
python3 test/dev_server.py --with-mock
# dann http://127.0.0.1:18888/index.html?sid=@test123456@ öffnen
```

Der Entwicklungsserver liefert `addon/www` aus wie die CCU, führt die CGI-Skripte aus und startet eine simulierte Bridge (`test/mock_bridge.py`, API v1, API v2 über HTTPS mit Event-Stream) und `hued`. ReGaHss und CUxD werden über `test/stubs.tcl` simuliert. So lässt sich die Addon-Seite ohne CCU und ohne Bridge bedienen.

## Tests

```sh
TCLSH=$(command -v tclsh8.6) python3 -W ignore test/test_addon.py
```

`test/test_addon.py` startet `hued` gegen die simulierte Bridge und prüft Befehle, Übersetzung nach API v2, Zustandsabgleich, CUxD, Systemvariablen, Abläufe, Oberfläche, Protokolle, Update und die Dokumentation. Einzelne Tests: `python3 test/test_addon.py AddonTest.test_70_ccu_health`.

### Stubs für ReGaHss

ReGa-Skripte des Addons beginnen mit einer Markierung wie `!hue:ccu:health`. `rega_script` in `test/stubs.tcl` erkennt sie und liefert vorbereitete Antworten, etwa aus `ccu_health.txt` im Testverzeichnis. Ein neues Skript bekommt eine eigene Markierung und einen Zweig im Stub.

### Mit dem Tcl der echten Firmware

| Skript | Prüft mit |
|---|---|
| `test/run_in_ccu3.sh <occu-checkout>` | Tcl 8.2 aus der CCU3-Firmware ([eq-3/occu](https://github.com/eq-3/occu)), emuliertes ARMv7 in Docker |
| `test/run_in_openccu.sh <image>` | Dem Tcl eines OpenCCU-Images aus den OpenCCU-Releases |

Vor einem Release mit Änderungen am Tcl-Code sollte mindestens `run_in_ccu3.sh` laufen.

## Tcl 8.2

Die CCU3 mit Original-Firmware hat Tcl 8.2. Alles muss dort laufen, ohne Zusatzpakete. `test_00` prüft den Code und schlägt bei diesen Konstrukten fehl:

| Nicht erlaubt | Stattdessen |
|---|---|
| `dict`, `lassign`, `lmap`, `apply`, `try`, `{*}` | Arrays, `foreach {a b} $l break`, Schleifen, `catch`, `eval` |
| `eq`, `ne`, `in`, `ni` | `string equal`, `lsearch -exact` |
| `max()`, `min()` | `if`-Vergleich |
| `end-1` als Index | `[expr {[llength $l] - 2}]` |
| `lsort -unique`, `array unset`, `unset -nocomplain` | Von Hand, `catch {unset …}` |
| `regexp -start/-all/-inline`, `regsub` ohne Variable | Zielvariable angeben |
| `lindex $l 0 1` | Verschachteltes `lindex` |
| `string match -nocase` | `string tolower` vorher |
| `return -options`, `namespace upvar`, `exec -ignorestderr`, `2>@1` | Ältere Formen |
| `package require json` (tcllib) | `lib/json.tcl` |
| Nicht-ASCII-Zeichen außerhalb von Kommentaren | `\uXXXX` |

Eine Falle findet der Test nicht: Zahlen mit führender Null gelten in `expr` als oktal. Eingaben wie `0100` vorher mit `string trimleft $n 0` bereinigen.

## Dokumentation

Diese Seiten entstehen aus Markdown in `docs/site/`:

```sh
python3 tools/make_docs.py           # baut addon/www/docs/
python3 tools/make_docs.py --check   # schlägt fehl, wenn addon/www/docs veraltet ist
```

- Jede Datei beginnt mit Front Matter: `title`, `slug` (Dateiname der Seite), `section` (`Handbuch` oder `Technik`), `description`. Die Reihenfolge folgt dem Dateinamen.
- `include: SECURITY.md` hängt ein Dokument aus dem Repository an, damit es nur einmal existiert. So entstehen [Sicherheit](sicherheit.html) und [Abläufe: Datenmodell](ablaeufe.html).
- Unterstützt: Überschriften, Absätze, Listen, Tabellen, Codeblöcke, Hinweise (`> [!note]`, `> [!warn]`, `> [!tip]`), HTML-Blöcke für Diagramme, Links auf `seite.md#anker`.
- Jeder interne Link muss auf eine vorhandene Seite und Überschrift zeigen, sonst bricht der Build ab.
- Die erzeugten Dateien werden mit eingecheckt. Sie gehen mit dem Addon auf die CCU (`/addons/hue/docs/`, ohne Internet lesbar) und werden nach jedem Push auf `master` auf GitHub Pages veröffentlicht (`.github/workflows/docs.yml`).
- Ein Test (`test_80_docs_up_to_date`) führt `--check` aus. Wer `docs/site/`, `SECURITY.md` oder `docs/FLOW_BUILDER.md` ändert, baut die Dokumentation neu.

## Paket bauen

```sh
./pack_addon.sh          # dist/hm-hue.tar.gz, .sha256, VERSION, hm-hue.cdx.json
./pack_addon.sh --deb    # zusätzlich das debmatic-Paket (braucht dpkg-buildpackage)
```

Das Archiv hat festen Besitzer und sortierte Einträge, ist aber nicht bitgleich reproduzierbar. `tools/make_sbom.py` erzeugt die CycloneDX-SBOM, die auch die Addon-Seite ausliefert.

## Release

<figure class="diagram">
<div class="flow">
<div class="box"><b>Tag <code>vX.Y.Z</code></b>gleich der Datei <code>VERSION</code></div>
<div class="arrow"></div>
<div class="box"><b>Tests</b>Tcl 8.6 gegen die simulierte Bridge</div>
<div class="arrow"></div>
<div class="box"><b>Paket</b><code>pack_addon.sh</code></div>
<div class="arrow"></div>
<div class="box"><b>Provenance</b>signiert über Sigstore</div>
<div class="arrow"></div>
<div class="box hl"><b>GitHub Release</b>Paket, Prüfsumme, VERSION, SBOM, Notizen aus dem CHANGELOG</div>
</div>
</figure>

1. `VERSION` erhöhen, Abschnitt `## X.Y.Z` in `CHANGELOG.md` schreiben, Dokumentation neu bauen.
2. Pull Request. GitHub Actions führt die Tests aus (`.github/workflows/release.yml`).
3. Nach dem Merge auf `master` einen Tag `vX.Y.Z` setzen und pushen. Nur dann entsteht ein Release, und nur, wenn der Tag zu `VERSION` passt.
4. Das Ein-Klick-Update findet das neue Release sofort.

Jobs laufen nur mit Leserechten, Schreib- und Signierrechte hat allein der Release-Job. Fremde Actions sind per Commit-SHA gepinnt, Dependabot schlägt Updates vor.

## Beitragen

- Änderungen als Pull Request gegen `master`, mit Test, wenn sich Verhalten ändert.
- Texte der Addon-Seite gibt es auf Deutsch und Englisch (`I18N` in `index.html`). Neue Texte in beiden Sprachen.
- Sicherheitsrelevantes nicht als Issue, sondern wie unter [Sicherheit](sicherheit.html#schwachstellen-melden) beschrieben.
