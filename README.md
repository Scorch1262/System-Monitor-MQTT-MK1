# System-Monitor-MQTT-MK1

**Version 1.5.0**

Kleines Programm, das im Hintergrund läuft und die Systemauslastung regelmäßig an einen
MQTT-Broker sendet. Eingestellt wird alles über eine Webseite im Dashboard-Design
(dunkel, Amber/Teal).

| Plattform | Form | Zusatzinstallation |
|---|---|---|
| Windows 10/11 | Programmordner mit exe, läuft im Infobereich (Tray) | keine – Sensortreiber wird automatisch mitinstalliert |
| GL.iNet Brume 2 (OpenWrt) | Dienst (procd), Ordner `/root/System-Monitor-MQTT-MK1` | nur `python3` (installiert `install.sh` bei Bedarf selbst) |
| Raspberry Pi / Debian / Ubuntu | Dienst (systemd), Ordner `/opt/System-Monitor-MQTT-MK1` | keine (`python3` ist vorhanden) |

Unter Linux kommt das Programm ohne Zusatzpakete aus (nur Python-Standardbibliothek: eigener
MQTT-Client, eingebauter Webserver, Werte direkt aus `/proc` und `/sys`).

![Übersicht Windows](docs/uebersicht.png)

![Übersicht Raspberry Pi](docs/linux.png)

## Gesendete Werte

| Bereich | Werte |
|---|---|
| CPU | Auslastung, Temperatur, Takt, Leistung, optional jeder Kern einzeln |
| GPU | Auslastung, Temperatur, Hotspot, Speicher belegt/gesamt/%, Lüfter U/min und %, Leistung, Takt |
| Arbeitsspeicher | Auslastung, belegt, gesamt, verfügbar, Auslagerung |
| Lüfter | alle Lüfter (Mainboard, Gehäuse, GPU) in U/min |
| Temperaturen | Mainboard-Sensoren, Laufwerkstemperaturen |
| Laufwerke | Belegung und freier Platz je Laufwerk, Lese-/Schreibrate |
| Netzwerk | Upload / Download |
| System | Laufzeit, Prozesse, Akku |
| Rohsensoren | optional **jeder** Sensor von LibreHardwareMonitor (Spannungen, Ströme, Takte …) |

Jeder Wert lässt sich auf der Webseite einzeln an- und abschalten.

## Topics

Basis-Topic (einstellbar, Platzhalter `{hostname}`): Standard `pc/{hostname}`

| Topic | Inhalt |
|---|---|
| `pc/MEINPC/state` | alle Werte als JSON |
| `pc/MEINPC/cpu/usage` | `23.4` |
| `pc/MEINPC/cpu/temperature` | `61.0` |
| `pc/MEINPC/gpu/temperature` | `58.0` |
| `pc/MEINPC/ram/usage` | `41.7` |
| `pc/MEINPC/fans/fan_1` | `1180` |
| `pc/MEINPC/disks/c/usage` | `63.2` |
| `pc/MEINPC/status` | `online` / `offline` (retained, Last Will) |

JSON und Einzel-Topics sind getrennt schaltbar. Die Seite **Einstellungen → Topic & Versand**
zeigt eine Live-Vorschau aller Nachrichten.

## Installation unter Linux (Brume 2 / Raspberry Pi)

Windows- und Linux-Version liegen im selben Repo und teilen sich den Code (`main.py`, `app/`, `web/`).
Für Linux ist kein Build nötig; `install.sh` prüft Python, kopiert das Programm, richtet den Dienst
mit Autostart ein und setzt auf OpenWrt eine Firewall-Regel für den Webport.

**Variante A – direkt aus GitHub (ohne git, ideal für den Brume 2):**

```
wget -qO- https://raw.githubusercontent.com/Scorch1262/System-Monitor-MQTT-MK1/main/install.sh | sh
```

Auf dem Raspberry mit `| sudo sh` am Ende. Liegt das Repo unter einem anderen Namen:
`... | REPO=Benutzer/Repo sh`. Derselbe Befehl aktualisiert später auf den neuesten Stand.

**Variante B – Repo klonen (Raspberry Pi):**

```
git clone https://github.com/Scorch1262/System-Monitor-MQTT-MK1.git
sudo sh System-Monitor-MQTT-MK1/install.sh
```

Update: `git pull` im geklonten Ordner und `install.sh` erneut ausführen.

**Variante C – offline per Zip** (Release-Datei `…-linux.zip` oder Repo-Zip; Brume 2: scp nur mit `-O`):

```
scp -O System-Monitor-MQTT-MK1-v1.5.0-linux.zip root@192.168.8.1:/root/
ssh root@192.168.8.1
cd /root && unzip -o System-Monitor-MQTT-MK1-v1.5.0-linux.zip
sh System-Monitor-MQTT-MK1/install.sh
```

Danach ist die Webseite unter `http://<IP-des-Geräts>:8095/` erreichbar (unter Linux standardmäßig
im ganzen LAN). Update: neue Zip genauso entpacken und `install.sh` erneut ausführen – die
Einstellungen bleiben erhalten. Entfernen: `sh uninstall.sh` im Programmordner.

Unter Linux werden gesendet: CPU-Last (gesamt/je Kern), CPU-Temperatur (z. B. `cpu_thermal` beim
Raspberry), Takt, RAM, Auslagerung, Laufwerke, Lese-/Schreibrate, Netzwerk, Laufzeit, Prozesse,
alle `hwmon`-/`thermal`-Sensoren (z. B. Raspberry-Pi-5-Lüfter `pwmfan`, NVMe-Temperatur) und –
falls eine NVIDIA-Karte mit `nvidia-ml-py` vorhanden ist – GPU-Werte. Der Dienst schreibt sein
Protokoll auf OpenWrt nach `/tmp` (schont den Flash).

## Bedienung unter Windows

1. `…-windows-x64.zip` aus dem Release entpacken (z. B. nach `C:\Tools\`) und im Ordner
   `System-Monitor-MQTT-MK1` die `System-Monitor-MQTT-MK1.exe` starten – der Ordner `_internal`
   gehört dazu und muss daneben bleiben. Beim ersten Start öffnet sich die Webseite
   `http://127.0.0.1:8095/`.
2. Unter **Einstellungen** Broker eintragen, *Verbindung testen*, *Speichern*.
3. Topic, Intervall und Messwerte wählen.
4. Optional **Autostart** einschalten.

Das Programm sitzt danach als Symbol im Infobereich (Doppelklick = Dashboard; Rechtsklick =
Pausieren, Jetzt senden, Als Administrator neu starten, Beenden). Ein zweiter Start der exe
öffnet nur das Dashboard der laufenden Instanz.

### Temperaturen und Lüfter unter Windows

CPU-Temperatur, Mainboard-Temperaturen und Lüfter-Drehzahlen liest das Programm über
**LibreHardwareMonitorLib** (in der exe enthalten). Diese braucht Adminrechte und den Treiber
**PawnIO** – beides ohne Handarbeit:

- Beim ersten Start oben auf **„Alle Sensoren aktivieren“** klicken (einmal UAC bestätigen).
- Das Programm startet mit Adminrechten neu und installiert dabei das in der exe enthaltene,
  signierte PawnIO-Setup still im Hintergrund (`PawnIO_setup.exe -install -silent`).
- Danach schlägt die Seite vor, den **Autostart mit Adminrechten** einzurichten – dann läuft
  bei jedem Windows-Start alles ohne Nachfrage.

Abschaltbar unter *Einstellungen → Programm → Sensortreiber*. GPU-Werte (NVIDIA, AMD, Intel)
funktionieren auch ohne Adminrechte. .NET Framework 4.7.2+ ist in Windows 10/11 bereits enthalten.
Bei Notebooks liefert nicht jeder Hersteller Lüfterdrehzahlen an Windows.

### Autostart-Modi

| Modus | Umsetzung | Sensoren |
|---|---|---|
| Aus | – | – |
| Normal | `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` | ohne CPU-Temperatur/Lüfter |
| Adminrechte | Aufgabenplanung „System-Monitor-MQTT-MK1“, höchste Rechte, läuft auch im Akkubetrieb | alle |

Unter *Einstellungen → Programm* zeigt das Programm, worauf der Autostart zeigt, wann die Aufgabe
zuletzt gestartet wurde und mit welchem Ergebnis. Zeigt der Eintrag auf eine andere exe (z. B. nach
dem Umzug in einen anderen Ordner), korrigiert das Programm ihn beim nächsten Start selbst – bzw.
per **„Autostart neu einrichten“**. Ein im Task-Manager (Reiter *Autostart*) deaktivierter Eintrag
wird dabei wieder aktiviert. Jeder Start und jeder Absturz steht in `System-Monitor-MQTT-MK1.log`
(„… startet (… ) durch Autostart“).

## Update per Knopfdruck

Das Programm prüft alle 6 Stunden (abschaltbar) das neueste Release in
<https://github.com/Scorch1262/System-Monitor-MQTT-MK1/releases>. Ist eine neuere Version da,
erscheint oben auf der Übersicht ein Hinweis mit **„Jetzt aktualisieren“** (zusätzlich unter
*Einstellungen → Update* mit den Release-Notizen und unter Windows im Tray-Menü).

| System | Ablauf |
|---|---|
| Windows | lädt `…-windows-x64.zip`, entpackt es in `_update\`, beendet sich; die neue exe tauscht `System-Monitor-MQTT-MK1.exe` und `_internal\` im Programmordner aus und startet die neue Version (bei Fehlern wird die alte wiederhergestellt). Autostart, Firewall-Regel und Einstellungen bleiben unverändert. |
| Linux (Brume 2, Raspberry) | lädt den Quellcode des Release-Tags, ersetzt `app/`, `web/`, `assets/`, `main.py`, `install.sh`, `uninstall.sh` und startet sich neu. Die JSON-Einstellungen bleiben erhalten. |

Die Prüfung nutzt **nicht** die GitHub-API (ohne Anmeldung nur 60 Abfragen pro Stunde je
öffentlicher IP – mit mehreren Geräten im Netz schnell aufgebraucht), sondern die normale
Release-Seite: Weiterleitung von `releases/latest` auf den neuesten Tag, Notizen aus dem
Abschnitt „Änderungen“ dieser README, Downloads über `releases/download` bzw. `codeload`.

Voraussetzung: ein **Release** mit höherer Versionsnummer – der Workflow erstellt es automatisch,
sobald `VERSION` in `app/version.py` erhöht wurde. Liegt die exe in einem Ordner ohne
Schreibrecht (z. B. `C:\Programme`), das Programm für das Update als Administrator starten.
Unter OpenWrt braucht HTTPS die Stammzertifikate (`ca-bundle`, installiert `install.sh` mit).

## Als App auf iPad / iPhone

Webseite in **Safari** öffnen (`http://<IP>:8095/`) → **Teilen** → **Zum Home-Bildschirm**.
Es erscheint das App-Symbol „System-Monitor“; die Seite öffnet sich danach im Vollbild ohne
Safari-Leisten. Android/Chrome: Menü → *Zum Startbildschirm hinzufügen* (Web-App-Manifest mit
Symbolen ist vorhanden). Ein bereits abgelegtes Lesezeichen ohne Symbol einmal entfernen und neu
anlegen – iOS übernimmt das Symbol nur beim Anlegen.

## Windows Defender / SmartScreen

Python-Programme, die mit PyInstaller zur exe werden, werden von Virenscannern oft fälschlich als
verdächtig eingestuft. Ab 1.4.0 ist der Build deshalb so aufgebaut, dass die üblichen Auslöser wegfallen:

- **Ordner statt Einzel-exe** – die exe entpackt sich nicht mehr bei jedem Start in einen
  Temp-Ordner (typisches Verhalten von Schadsoftware); Treiber-Setup und DLLs liegen offen in `_internal\`.
- **Selbst kompilierter PyInstaller-Bootloader** – der vorgefertigte Bootloader wird auch von
  Schadsoftware benutzt und ist deshalb bei vielen Scannern „vorbelastet“.
- kein UPX-Packer, vollständige Versionsinformationen in der exe.

Bleibt eine Meldung, hilft:
1. **Fehlalarm an Microsoft melden**: <https://www.microsoft.com/wdsi/filesubmission> → „Software
   developer“, die exe hochladen. Nach der Prüfung (meist 1–3 Tage) wird die Signatur angepasst.
2. **Code-Signatur** (dauerhafte Lösung, kostenpflichtig) – z. B. Azure Trusted Signing oder ein
   Code-Signing-Zertifikat; der Workflow kann die exe dann direkt signieren.
3. SmartScreen („Der Computer wurde durch Windows geschützt“) verschwindet bei unsignierten
   Programmen erst mit Verbreitung – „Weitere Informationen → Trotzdem ausführen“.

**Umstieg von 1.3.x und älter:** Diese Versionen waren eine einzelne exe und können sich nicht
selbst auf das Ordner-Paket aktualisieren (sie finden das neue Paket absichtlich nicht). Einmalig
von Hand: Programm beenden, alte exe löschen, Ordner aus der Zip an dieselbe Stelle entpacken und
die `System-Monitor-MQTT-MK1.json` in den neuen Ordner kopieren. Autostart danach in den
Einstellungen einmal neu wählen (der Pfad der exe hat sich geändert).

## Dateien neben der exe

| Datei | Zweck |
|---|---|
| `System-Monitor-MQTT-MK1.json` | Einstellungen (menschenlesbar, auch von Hand änderbar) |
| `System-Monitor-MQTT-MK1.log` | Protokoll |

Ist der Ordner nicht beschreibbar, landen beide unter `%APPDATA%\System-Monitor-MQTT-MK1`.
Das MQTT-Passwort steht im Klartext in der JSON-Datei.

## Zugriff aus dem Netzwerk

Die Webseite ist auf allen Systemen für **alle im Netzwerk sichtbar**:
`http://<IP-des-Rechners>:8095/` – die Adressen stehen unter *Einstellungen → Programm → Adressen*.
Der Port (Standard **8095**) ist dort änderbar.

| | Windows | Linux (Brume 2, Raspberry) |
|---|---|---|
| Ansehen aus dem Netz | ja | ja |
| Einstellungen ändern aus dem Netz | nein (nur am PC selbst) – abschaltbar unter *Programm → Bearbeiten* | ja |
| Firewall | Eingangsregel „System-Monitor-MQTT-MK1 Webseite“ (TCP-Port, nur lokales Subnetz) wird bei Adminrechten automatisch angelegt; sonst Button *Firewall freigeben* | OpenWrt: Regel durch `install.sh` |

Andere Geräte ohne Bearbeitungsrecht sehen eine **Nur-Ansicht**: alle Werte, Sensoren, Topics und
Einstellungen, aber keine Schaltflächen zum Ändern, Senden, Aktualisieren oder Beenden. Das
MQTT-Passwort wird nie an den Browser übertragen (Anzeige `••••••••`).

## Build per GitHub Actions

Inhalt dieses Ordners in ein GitHub-Repository schieben. Der Workflow
`.github/workflows/build-exe.yml` läuft bei jedem Push auf `main`/`master`:

1. lädt `LibreHardwareMonitorLib` (NuGet, .NET Framework 4.7.2) über `lhm/LhmDeps.csproj`
2. lädt das aktuelle PawnIO-Setup aus `namazso/PawnIO.Setup` (wird in die exe gepackt)
3. kompiliert den PyInstaller-Bootloader selbst und baut einen Programmordner (exe + `_internal`) ohne Konsole
4. lädt die exe als Artefakt hoch
5. erstellt ein **Release** `vX.Y.Z` mit Windows-Zip **und Linux-Zip**, sobald `VERSION` in
   `app/version.py` erhöht wurde

Für Linux ist kein Build nötig – der Quellcode läuft direkt.

Lokal bauen: `build_local.bat` (Python 3.12 + .NET SDK 8).

## Projektaufbau

```
main.py                  Start, Tray, Einzelinstanz, Neustart als Admin, Dienstbetrieb
app/config.py            Einstellungen, Messwert-Liste
app/sensors.py           Erfassung (Windows: LibreHardwareMonitor, NVML, psutil)
app/linux_sys.py         Erfassung Linux (/proc, /sys, hwmon, thermal)
app/driver.py            PawnIO automatisch installieren (Windows)
app/mqtt_client.py       eigener MQTT-3.1.1-Client (Standardbibliothek)
app/mqtt_pub.py          MQTT-Versand, Nachrichtenaufbau, Wiederverbinden
app/webserver.py         Webserver + API (http.server)
app/autostart.py         Registry / Aufgabenplanung / Linux-Dienststatus
app/updater.py           Update über GitHub-Releases
app/netaccess.py         IP-Adressen, Nur-Ansicht-Prüfung, Windows-Firewall-Regel
install.sh, uninstall.sh Linux-Installation (procd bzw. systemd)
web/                     Oberfläche (HTML/CSS/JS)
lhm/LhmDeps.csproj       holt LibreHardwareMonitorLib + Abhängigkeiten
System-Monitor-MQTT-MK1.spec   PyInstaller-Spezifikation
```

## Änderungen

### 1.5.0
- App-Symbol für den Home-Bildschirm (iPad/iPhone: `apple-touch-icon`, Android: Web-App-Manifest mit normalem und „maskable“ Symbol)
- Als Home-Bildschirm-App im Vollbild (ohne Safari-Leisten), Name „System-Monitor“, dunkle Statusleiste
- Ränder berücksichtigen Statusleiste, Kamera-Aussparung und Home-Balken

### 1.4.3
- Übersicht zeigt nur vorhandene Kategorien: Kacheln für GPU, Lüfter, Temperaturen, Laufwerke und Netzwerk erscheinen nur, wenn es dafür Werte gibt
- Einzelne Zeilen (z. B. CPU-Temperatur, Leistung, Hotspot, Akku, Auslagerung) erscheinen erst, sobald das Gerät einen Wert liefert

### 1.4.2
- Autostart: Prüfung, ob Registry-Eintrag bzw. Aufgabe auf die aktuelle exe zeigt (nach Umzug auf den Ordner-Build zeigten alte Einträge ins Leere) – automatische Korrektur beim Start und Button „Autostart neu einrichten“
- Anzeige von letztem Start und Ergebnis der Aufgabe, Erkennung „im Task-Manager deaktiviert“ (wird beim Einrichten wieder aktiviert)
- Benutzer der Aufgabe über `whoami` (zuverlässiger bei Microsoft-Konten)
- Start durch Autostart und Abstürze werden protokolliert

### 1.4.1
- Fix „Failed to resolve Python.Runtime.Loader.Initialize“: DLLs mit Windows-Internet-Markierung (Zip im Explorer entpackt) werden jetzt geladen – eigene .NET-AppDomain mit `loadFromRemoteSources`, zusätzlich Entfernen der Markierung, wo Schreibrecht besteht

### 1.4.0
- Weniger Fehlalarme im Windows Defender: Ordner-Build statt selbstentpackender Einzel-exe, selbst kompilierter PyInstaller-Bootloader
- Release-Paket heißt jetzt `…-windows-x64.zip` und enthält den Programmordner
- Update-Funktion tauscht unter Windows den ganzen Programmordner (mit Wiederherstellung bei Fehlern)
- Einmaliger manueller Umstieg von 1.3.x nötig (siehe „Windows Defender / SmartScreen“)

### 1.3.1
- Update-Prüfung ohne GitHub-API: behebt „HTTP Error 403: rate limit exceeded“
- Release-Notizen kommen aus dem Änderungsteil der README des neuen Tags

### 1.3.0
- Webseite auch unter Windows standardmäßig für alle im Netzwerk sichtbar (bestehende Einstellungen werden umgestellt)
- Windows-Firewall-Regel für den Webport (nur lokales Subnetz) automatisch bei Adminrechten bzw. per Button
- Nur-Ansicht für andere Geräte; Bearbeiten aus dem Netz einstellbar (Windows: aus, Linux: an)
- Anzeige der Netzwerkadressen der Webseite, MQTT-Passwort wird nicht mehr an den Browser gesendet

### 1.2.0
- Update-Funktion: neues Release im GitHub-Repo erkennen und per Knopfdruck installieren (Windows: exe-Tausch, Linux: Programmdateien ersetzen), automatischer Neustart
- Update-Hinweis auf der Übersicht, Versionsanzeige oben rechts, Karte „Update“ in den Einstellungen, Tray-Eintrag
- install.sh installiert auf OpenWrt bei Bedarf `ca-bundle` für HTTPS

### 1.1.2
- Build: `LibreHardwareMonitorLib.dll` fehlte in der Ausgabe – Hilfsprojekt baut jetzt für `win-x64`, zusätzlich holt `tools/collect_lhm.ps1` fehlende DLLs aus dem NuGet-Cache

### 1.1.1
- Linux-Installation direkt aus dem Repo: `install.sh` lädt den Code selbst von GitHub, wenn er per Einzeiler (`wget … | sh`) gestartet wird
- README: drei Installationswege (GitHub-Einzeiler, git clone, Zip)

### 1.1.0
- Linux-Unterstützung: GL.iNet Brume 2 (OpenWrt/procd) und Raspberry Pi (systemd) mit `install.sh`
- Linux-Sensoren direkt aus `/proc` und `/sys` (CPU, RAM, Laufwerke, Netz, hwmon, thermal, Akku)
- Keine Zusatzpakete mehr nötig: eigener MQTT-Client und Standard-Webserver statt paho-mqtt/Flask
- Windows: PawnIO-Treiber steckt in der exe und wird bei Adminrechten automatisch installiert
- „Alle Sensoren aktivieren“ und Vorschlag „Autostart mit Adminrechten“ direkt auf der Übersicht
- GPU-Kachel wird ausgeblendet, wenn keine GPU-Daten vorhanden sind
- Release enthält zusätzlich ein Linux-Zip

### 1.0.0
- Erste Version
