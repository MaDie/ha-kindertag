# Kindertag

Home-Assistant-Integration für den Tagesplan der App **Mein Tag**.

Kindertag speichert Kinder, Tagesaufgaben, Erledigungszeiten, Bildschirmzeit-Freischaltungen und die Zimmergeräte, die ein Kind schalten darf. Die App spricht diese Integration an. Kindergeräte bekommen keinen Home-Assistant-Token, sondern einen einmaligen Kopplungscode.

## Installation über HACS

1. HACS öffnen.
2. **Integrationen** wählen.
3. Oben rechts das Menü öffnen und **Benutzerdefinierte Repositories** wählen.
4. Diese Adresse eintragen:

   `https://github.com/MaDie/ha-kindertag`

5. Kategorie **Integration** wählen und hinzufügen.
6. **Kindertag** suchen und herunterladen.
7. Home Assistant neu starten.
8. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach **Kindertag** suchen und hinzufügen.

In der Seitenleiste erscheint danach **Kindertag**. Die Seite hat die Bereiche Überblick, Aufgaben, Belohnungen und Geräte. Unter Belohnungen stehen Beginn und Ende jeder Freischaltung.

## Einrichtung

1. Im Kindertag-Panel ein Kind anlegen. Die Standard-Tagesaufgaben werden mit angelegt.
2. Eine Bildschirmzeit-Regel anlegen: Name, Minuten und die Aufgaben, die dafür erledigt sein müssen.
3. Für jedes Kindergerät einen Kopplungscode erzeugen und ihn in der App **Mein Tag** eingeben.
4. Zimmergeräte dem Kind zuweisen. Erlaubt sind `light`, `switch`, `fan`, `input_boolean` und `media_player`.

Welche Apps auf dem iPhone oder iPad gesperrt werden, bleibt auf dem Gerät. Home Assistant speichert nur den lesbaren Eintrag: Name, Minuten, Beginn, Ende und die auslösenden Aufgaben.

## Sensoren

Für jedes Kind entsteht ein Sensor `kindertag_<id>_progress`. Der Zustand ist `erledigt/gesamt`, zum Beispiel `3/10`. Die Attribute enthalten die erledigten Aufgaben mit Uhrzeit, die offenen Aufgaben, die aktive Bildschirmzeit und die Serie.

## Dienst

`kindertag.complete_task` setzt eine Aufgabe für heute auf erledigt oder offen. `task_id` steht im Panel und in der App.
