Plugin zur Verwendung eines RFXcom-Schlüssels mit Jeedom. Dieses Plugin
funktioniert sowohl lokal als auch remote (mit dem Jeedom-Plugin
Link)

Mit dem RFXcom-Plugin können Sie mit allen Peripheriegeräten kommunizieren
kompatibel mit dem RFXCOM USB-Modul. Unter diesen Geräten sind
Finden Sie die folgenden Marken : Oregon, LaCross, Chacon, X10, DI-O,
Blyss usw..

Plugin Konfiguration
=======================

Nach der Installation des Plugins müssen Sie es nur noch aktivieren und platzieren
Port on Auto sollte nach dem Speichern des Daemons gestartet werden. Das Plugin
ist bereits standardmäßig konfiguriert; du musst nichts mehr tun.
Sie können diese Konfiguration jedoch ändern. Hier ist das Detail von
Einstellungen :

-   **Nebengebäude** : Dieser Teil gibt Ihnen den Status von Abhängigkeiten,
    Wenn sie nicht in Ordnung sind, können Sie sie entweder von Hand oder von Hand starten
    Warten Sie 5 Minuten, Jeedom wird sie von selbst starten.

-   **Dämon** : Dieser Teil gibt Ihnen den Status des Dämons, wenn dies nicht der Fall ist
    nicht OK Sie können es entweder von Hand starten oder 5 Minuten warten,
    Jeedom wird es von selbst starten.

-   **Configuration** : In diesem Teil können Sie die Parameter konfigurieren
    Plugin allgemein.

    -   *Verbieten Sie die folgenden Identifikations* : erlaubt eine Liste zu geben
        von RFXcom-Kennungen zu Jeedom, damit es nicht erstellt
        entsprechende Ausrüstung. Die Bezeichner müssen sein
        durch Leerzeichen getrennt. Beispiel : "1356AD87 DB54AF".

-   **Dämon** : Daemon-Konfigurationseinstellungen.

    -   *RFXcom-Anschluss* : der USB-Anschluss, an den Ihre RFXcom-Schnittstelle angeschlossen ist
        ist verbunden.

        > **Tip**
        >
        > Wenn Sie nicht wissen, welcher USB-Anschluss verwendet wird, können Sie
        > Geben Sie einfach "Auto" an". Aber Vorsicht vor einigen Modulen
        > kann mit der automatischen Erkennung in Konflikt stehen
        > (Teleinfo-Typ) und automatische Auswahl funktionieren nicht.

    -   *Kommunikationsgeschwindigkeit* : Kommunikationsgeschwindigkeit von
        RFXcom-Anschluss.

        > **Tip**
        >
        > Belassen Sie die Standardeinstellung, es sei denn, Sie verwenden eine alte
        > Controller-Modell.

    -   \_Interner Socket-Port (gefährliche Änderung : lass uns
        Ändern Sie den internen Kommunikationsport des Dämons.

        > **Important**
        >
        > Ändern Sie nur, wenn Sie wissen, was Sie tun.

-   *Protocoles* : ermöglicht die Auswahl der aktiven Protokolle von
    die RFXcom-Schnittstelle.

    > **Important**
    >
    > Aktivieren Sie nicht alle, da einige nicht miteinander kompatibel sind
    > die Kompatibilitätsmatrix :

Um den Daemon beim Debuggen zu starten, reicht dies auf Konfigurationsebene aus
Plugin-Protokolle zum Debuggen, Speichern und Neustarten des
Dämon.

> **Important**
>
> In diesem Modus ist der Dämon sehr gesprächig. Sobald das Debug beendet ist, ist es
> Vergessen Sie nicht, auf "Neustart" zu klicken, um den Modus zu verlassen
> Debuggen !!

Gerätekonfiguration
=============================

Die Konfiguration der RFXcom-Geräte ist über das Menü zugänglich
Plugins dann Hausautomationsprotokoll. Sie finden hier :

-   eine Schaltfläche zum manuellen Erstellen von Geräten

-   eine Schaltfläche zum Umschalten in den Einschlussmodus

-   eine Schaltfläche zum Anzeigen der Konfiguration des Plugins

-   Eine Schaltfläche, die Ihnen den Gesundheitszustand aller Ihrer Geräte anzeigt
    RFXcom

-   Schließlich finden Sie unten die Liste Ihrer Ausrüstung

Wenn Sie auf eines Ihrer Geräte klicken, gelangen Sie auf die Seite
Konfiguration Ihrer Ausrüstung einschließlich 2 Registerkarten, Ausrüstung und
commandes.

-   **Registerkarte Ausrüstung** :

-   **Name des RFXcom-Geräts** : Name Ihres RFXcom-Geräts

-   **ID** : die Identifikation Ihrer Sonde (nur mit Wissen zu ändern
    Ursache)

-   **Activer** : macht Ihre Ausrüstung aktiv

-   **Visible** : macht es auf dem Armaturenbrett sichtbar

-   **Übergeordnetes Objekt** : gibt das übergeordnete Objekt an, zu dem es gehört
    Ausrüstung

-   **Kategorie** : Gerätekategorien (es kann gehören
    mehrere Kategorien)

-   **Die Batterie nicht überprüfen** : Sag Jeedom, er soll es dir nicht sagen
    Alarm, wenn das Gerät einen niedrigen Batterierahmen sendet
    (Einige Module verarbeiten diese Informationen nicht richtig und generieren sie
    falsche Warnungen)

-   **Maximale Zeit zwischen 2 Nachrichten (min)** : die maximale Verzögerung
    erlaubt zwischen 2 Nachrichten, bevor Jeedom die Ausrüstung deklariert
    im Timeout".

-   **Identifikation wiederherstellen (Batteriewechsel)** : Das RFXcom hat die Besonderheit
    Jeedom, um die Sonden-Identifikation beim Batteriewechsel zu ändern
    bietet einen Assistenten an, um die Operation zu erleichtern. Du musst :

    -   Wechseln Sie die Batterie Ihrer Sonde

    -   Warten Sie auf die Schaffung von Jeedom und gehen Sie zur neuen Sonde
        erstellt

    -   Drücken Sie die Taste "Identifikation wiederherstellen (Batterie wechseln)""

    -   Wählen Sie im Fenster im Dropdown-Menü die alte Sonde,

    -   Validate

-   **Equipement** : Mit dieser Option können Sie das Modell Ihrer Ausrüstung definieren (unter
    nur für die manuelle Erstellung von Geräten konfigurieren,
    automatische Jeedom konfiguriert nur dieses Feld)

-   **Schaffung** : gibt Ihnen das Erstellungsdatum der Ausrüstung an

-   **Communication** : gibt Ihnen das Datum der letzten Kommunikation
    mit dem Gerät (kann bei einer Steckdose leer sein
    zum Beispiel)

-   **Batterie** : Batteriestand des Geräts

-   **Statut** : Gerätestatus (kann zum Beispiel eine Zeitüberschreitung sein)

-   **Registerkarte &quot;Bestellungen&quot;** :

-   Der im Armaturenbrett angezeigte Name

-   Typ und Subtyp

-   der Schlüssel zu den Informationen, wenn es sich um eine Information handelt, oder der Code
    hexadezimal zu senden, wenn es sich um eine Aktion handelt. Die Konfigurationen
    Lassen Sie zu, dass diese Felder automatisch ausgefüllt werden (Sie müssen sie erstellen
    das Gerät, wählen Sie die Konfiguration und speichern Sie)

-   Die Gruppe ermöglicht eine einfache Verwaltung der Geräteunterstützung
    der Begriff der Gruppe. Dies ersetzt das Tag \#GROUP \# in der Zeichenfolge
    hexadezimal bei der Ausführung des Befehls

-   "Statusrückmeldungswert "und" Dauer vor Statusrückmeldung" : erlaubt
    Jeedom darauf hinzuweisen, dass nach einer Änderung der Informationen
    Der Wert muss nach der Änderung auf Y, X min zurückkehren. Beispiel : IN
    der Fall eines Anwesenheitsdetektors, der nur während a emittiert
    Anwesenheitserkennung ist es nützlich, zum Beispiel 0 zu setzen
    Wert und 4 in der Dauer, so dass 4 min nach einem Nachweis von
    Bewegung (und wenn es seitdem keine Neuigkeiten mehr gibt) Jeedom
    setzt den Wert der Information auf 0 zurück (keine Bewegung mehr erkannt)

-   Chronik : ermöglicht das Historisieren der Daten

-   Anzeige : ermöglicht die Anzeige der Daten im Armaturenbrett

-   Ereignis : Bei RFXcom muss diese Box immer sein
    aktiviert, da Sie kein RFXcom-Modul abfragen können

-   Unit : Dateneinheit (kann leer sein)

-   min / max : Datengrenzen (können leer sein)

-   erweiterte Konfiguration (kleine gekerbte Räder) : Anzeigen
    die erweiterte Konfiguration des Befehls (Methode
    Geschichte, Widget…)

-   Test : Wird zum Testen des Befehls verwendet

-   löschen (unterschreiben -) : ermöglicht das Löschen des Befehls

Betrieb an RFXcom-Geräten
====================================

Oben auf Ihrer Gerätekonfigurationsseite haben Sie 3
Schaltflächen, mit denen Sie bestimmte Optionen ausführen können :

-   Duplikat : Geräte dupliziert

-   Erweiterte Konfiguration : das gleiche Prinzip wie für die Bestellungen, dass
    ermöglicht erweiterte Gerätekonfiguration

-   Löschen : Entfernen Sie Ihre Ausrüstung

-   Speichern : Sichert Ihre Ausrüstung und alle
    Änderungen vorgenommen

Einbeziehung von RFXcom-Geräten
================================

Das Hinzufügen von RFXcom-Geräten ist sehr einfach, Sie müssen es nur tun
Einschlussmodus und warten Sie, bis das Gerät eine Nachricht sendet, wenn es
wird der Fall sein Jeedom wird Ihnen sagen, dass es neue Ausrüstung enthalten hat und
wird diese automatisch erstellen.

Liste kompatibler Module
=============================

Sie finden die nicht vollständige Liste der kompatiblen Module
[hier](https://jeedom.github.io/documentation/rfxcom/fr_FR/equipement.compatible)

Fügen Sie eine Steckdose hinzu
=================

Diese Betriebsart gilt für Steckdosen, Lichtempfänger,
usw. Gehen Sie zum Menü "Plugins" und dann zu "Home Automation Protocol" und
endlich "RFXcom".

Klicken Sie auf "Hinzufügen", um ein Modul hinzuzufügen, benennen Sie Ihr Modul und
Klicken Sie auf "Okay".

Wählen Sie "Outlet - Default" unter "Equipment" und klicken Sie auf
"Sauvegarder".

-   Gehen Sie zur Registerkarte "Bestellungen""

-   Versetzen Sie Ihr Modul / Ihre Buchse in den Lernmodus. (Klicken Sie auf
    Lerntaste für Ihr Modul / Ihre Buchse. Einige Aufnahmen
    habe keine Taste, dann einfach den Stecker ziehen
    Schließen Sie es wieder an und für die ersten 3 Sekunden danach
    Steckdose befindet sich im Lernmodus).

-   Klicken Sie auf "Test" einer Bestellung.

-   Wenn die Verbindung gut gelaufen ist, können Sie auf klicken
    "Speichern ", sonst können Sie erneut starten
    Dieser Schritt.

Denken Sie daran, dass Ihr Modul / Ihre Buchse jetzt mit JEEDOM verbunden ist
Aktivieren Sie es und machen Sie es sichtbar, damit es auf dem angezeigt wird
Dashboard.

Fügen Sie einen Somfy Store hinzu
======================

Seit der Veröffentlichung des neuen RFXcom RFXtrx433E-Moduls ist es jetzt
Somfy RTS-Geräte (RFY / RFU) können von Jeedom aus gesteuert werden.
(Wer unterstützt dieses Modul über das RFXcom-Plugin)

Um ein neues Gerät hinzuzufügen, gehen Sie zum Menü Plugins
&gt; Protocole Domotique &gt; RFXcom

Klicken Sie auf die Schaltfläche + Hinzufügen und geben Sie Ihrem Gerät einen Namen. Bsp
: « Veranda-Verschluss ».

Gehen Sie zum neu erstellten Gerät und in das Dropdown-Menü
Equipement, choisir « RTS Store Somfy – Défaut », en profiter pour lui
Definieren Sie ein übergeordnetes Objekt und eine Kategorie, wenn Sie möchten, und klicken Sie auf
auf Speichern.

Die Befehle zum Verwalten des Rollladens werden automatisch ausgeführt
generiert. Es bleibt nur, den Verschluss mit diesem Gerät zu koppeln
Jeedom. Drücken Sie dazu die Pairing-Taste auf der Fernbedienung
des Verschlusses, den Sie bestellen möchten, für 2 bis 3 Sekunden, bis
Die Klappe macht eine leichte Rückfahrt.

Sobald der Verschluss angezeigt hat, dass er auf eine Bestellung für wartet
Klicken Sie beim Pairing auf die Schaltfläche Test, die der Bestellung entspricht
Programm in Jeedom.

Um das Lernen des neuen Befehls zu validieren, wird dann der Verschluss ausgelöst
Machen Sie eine kurze Rückfahrt.

Um sofort zu testen, können Sie auf die Schaltfläche Test klicken
correspondants aux Befehle « Monter, Descendre, Stop ». Le bouton « My
» entspricht dem Stop-Befehl.

Aktivieren Sie das Gerät und machen Sie es mit den Kontrollkästchen sichtbar
um es anzeigen und in der verwenden zu können
dashboard.

Sie können jetzt Ihre Somfy RTS-Komponente bei Jeedom bestellen.

Häufig gestellte Fragen
====================

FAQ
===

>**Simulieren / Erkennen einer chinesischen rfxcom-Fernbedienung (nicht entschlüsselt).**
>
>   **Programmierung von chinesischen Code-Fernbedienungen in Jeedom**
>
>Im RFXCom-Plugin → Verwaltung von RFXCom-Protokollen :
>
>-   Aktivieren Sie NICHT Undecoded
>
>-   Überprüfen Sie Lightning4
>
>So rufen Sie die Codes von der Fernbedienung ab : Aktivieren Sie die Option
>"Alle Nachrichten speichern "und Identifikations durch Drücken von abrufen
>Fernbedienungstasten, die wie eine Nachricht aussehen :
>0913004C410A24015970, Subtyp = ARC, Id = 400A24… Beispiel "Nachrichten"
>eine 4-Tasten-Fernbedienung : 0913006D410A21015E70
>0913006E410A22015970 0913006F410A24015970 09130070410A28015970
>
>Um das Drücken des Befehls (Senden) zu simulieren, wählen Sie a
>"Lightning4 (13) Standardausrüstung". Fügen Sie dann a hinzu
>Befehl Aktion / Fehlertyp und setzen Sie den Wert "Nachricht" in
>Logische Identifikation (Typ 0913006D410A21015E70). Mit der Testschaltfläche können Sie
>Überprüfen Sie den ordnungsgemäßen Betrieb.
>
>Für den Empfang muss unbedingt der Befehl auto verwendet werden
>generiert von Jeedom (eine pro Schlüssel) mit dem Wert Id = 400A24 in der
>ID-Feld oben links, während Sie einen Gerätetyp auswählen
>"Lightning4 (13) Standard". Es sind die "Puls" -Informationen, die jeweils empfangen werden
>Drücken Sie die Fernbedienung, um Ereignisse auszulösen
>in Jeedom.

>**Chinesische Staffelbox ak-rk01-12 von Jeedom aus gesteuert**
>
>Zur Relaissteuerung von Jeedom live : Setzen Sie den Fahrer ein
>Position 1-2 (rote LED-Seite und 3 Klemmenblöcke), um den Latch-Modus zu aktivieren
>mit separater EIN- und AUS-Steuerung. Erstellen Sie bei Jeedom eine Bestellung
>EIN mit einem Wert 09130038410B20015C70 (wichtig ist das
>Kette in der Mitte 410B20 für EIN und 410B21 für AUS. Es ist möglich zu
>Variieren Sie die Codes mit den ersten 4 Buchstaben 410B, aber behalten Sie die
>endet in 20 und 21 für EIN- und AUS-Befehle. Wir können das auch setzen
>Jumper auf 2-3 und verwenden Sie nur den ersten Befehl zum Umkehren
>EIN / AUS-Status bei jedem Versand der Bestellung

>**Ich sehe den rfxcom USB-Anschluss nicht**
>
>Stellen Sie sicher, dass Sie nicht brltty installieren müssen (`sudo apt-get remove brltty`, um es zu entfernen)


>**Nach ein paar Stunden / Tagen habe ich keine Updates mehr für meine Sonden, eine Wiederbelebung des Dämons korrigiert**
>
>Überprüfen Sie Ihr USB-Kabel (ein schlechtes USB-Kabel führt häufig dazu
>Art von Sorgen, es sollte auch nicht zu lang sein),
>Überprüfen Sie auch Ihr Netzteil, ein USB-Hub ist stark
>conseillé

>**Ich habe eine Nachricht, dass der Port nicht existiert**
>
>Überprüfen Sie, ob der Port korrekt konfiguriert ist und ob die Konfiguration korrekt ist
>gespeichert (Sie müssen speichern, sonst wird die Änderung nicht berücksichtigt).

>**Meine Sonden werden nicht gesehen**
>
>Stellen Sie sicher, dass Sie das Kontrollkästchen für die automatische Erstellung von Geräten aktiviert haben.
>Überprüfen Sie, ob der Dämon gestartet ist.
>Es ist auch möglich, den Debug-Daemon neu zu starten, um festzustellen, ob dies der Fall ist
>empfängt Nachrichten von Sonden.
>Überprüfen Sie auch, ob die richtigen Protokolle aktiviert sind (achten Sie darauf, dies nicht zu tun
>zu viel aktivieren, sonst funktioniert es auch nicht).

>**Beim Start im Debug-Modus erhalte ich die Meldung : "Socket-Adresse kann nicht gebunden werden "oder" Angeforderte Adresse kann nicht zugewiesen werden"**
>
>Dies liegt wahrscheinlich an einer falschen IP-Adresse, die im Menü Allgemein / Verwaltung / Konfiguration im Abschnitt "Konfiguration" konfiguriert wurde
>Netzwerk ", dann" Interner Zugriff "und URL oder IP-Adresse.

>**Der Dämon weigert sich zu starten**
>
>Versuchen Sie, den Daemon im Debug-Modus zu starten, um den Fehler zu sehen.

>**Warum die Zuordnung einer Steckdose bei Jeedom komplexer ist als bei anderen Hausautomationslösungen ?**
>
>Bei anderen Hausautomationslösungen reicht dies oft nur aus
>Klicken Sie auf die Tasten auf der Fernbedienung, um die zu steuern
>Steckdose, die der Fernbedienungspilot, warum es unter nicht der Fall ist
>Jeedom ?
>
>Jeedom trennt die Fernbedienung mit der vorherigen Methode von der Buchse
>Ihre Tasten müssen den Socket steuern und wenn Sie die Zuordnung unterbrechen
>zwischen der Steckdose und der Fernbedienung kann die Hausautomationslösung nicht mehr
>Kontrollieren Sie die Steckdose.
>
>Unter Jeedom ist das anders : Die Assoziation ist komplexer, aber es
>Für die Fernbedienung ist es nicht mehr erforderlich, dass X-Tasten von monopolisiert werden
>Steckersteuerung. Mit diesen Schaltflächen können Sie eine Gruppe steuern
>Plug-Mixing verschiedener Technologien (Z-Wwave, Enocean und RFXcom von
>exemple).

>**Mein DIO-Stecker möchte sich nicht mit Jeedom verbinden**
>
>Dies geschieht normalerweise, wenn sich der interne Speicher der Steckdose befindet
>gesättigt. Löschen des Speichers der DIO / Chacon-Buchsen (sie
>Akzeptieren Sie nicht mehr als 3 verschiedene Codes) unter Jeedom, müssen Sie
>hat einen "Reset" -Befehl mit dem Wert 0B110006 \#Identifikation \# 09030070 erstellt
>Moment blinkt die rote LED zweimal und die Steckdose kann eine neue Verbindung mit Jeedom akzeptieren.

>**Die Batterie meiner Sonden geht nicht richtig hoch**
>
>Überprüfen Sie, ob Ihr Gerät eine Batteriebestellung mit der logischen Identifikation "Batterie" enthält

>**Ich habe den Fehler [Errno 5] Eingabe- / Ausgabefehler**
>
>Dieser Fehler ist leider Hardware (Kommunikationsproblem mit RFXcom). Dies ist häufig auf ein Problem mit der Stromversorgung oder dem USB-Kabel zurückzuführen. Sie können daher versuchen, das USB-Kabel zu wechseln und / oder einen USB-Hub mit Stromversorgung zu verwenden

>**Ich kann trotz Aktivierung des richtigen Protokolls keinen Sensor erkennen**
>
> Überprüfen Sie, ob die Firmware auf dem neuesten Stand ist. Wenn es dann immer noch nicht gut ist, müssen Sie mit rfxmng testen

>**Ich habe den Fehler Timeout Wartestatus**
>
> Dies geschieht normalerweise in 2 Fällen :
>- Ihr RFXCOM-Modul ist nicht auf dem neuesten Stand [hier](http://www.rfxcom.com/epages/78165469.sf/nl_NL/?ObjectPath=/Shops/78165469/Categories/Downloads)
>- Sie haben das RFXCOM-Plugin verwendet, während Sie einen RFPLAYER haben, daher müssen Sie das RFPLAYER-Plugin verwenden

>**Ich habe Probleme beim Zusammenbau der Sensoren und die einzige Lösung besteht darin, alles neu zu starten**
>
> Mit Hilfe von Windows und dem rfxmanager ist es notwendig, im rfxcom die Aktivierung oder Nichtaktivierung der verschiedenen Protokolle zu härten
