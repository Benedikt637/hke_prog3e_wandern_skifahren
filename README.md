# hke_prog3e_wandern_skifahren

Ziel des Projekts:

Das Ziel unseres Projekts ist es eine Website zu programmieren die es ermöglicht in einer interaktiven Map, Informationen über Wanderouten aufzurufen.
Wichtig hierbei ist es eine möglichst simple und bugfreie Oberfläche zu kreiiren anstelle von möglichst vielen optionen.
Das erreichen wir durch wiederholtes reviewen der jeweiligen Sprints.
Wenn es die Zeit hergibt und das Projekt perfekt optimiert ist, wäre es möglich einen Wintermodus zu integrieren der verwendet werden kann um Skigebiete auf der Karte aufzurufen.

Aktuelle Sprintziele:

Sprint 5:

Bedeutung der Prioritäten:
  P0: muss diesen Sprint erledigt werden
  P1: kann auch noch in nächsten Sprint erledigt werden aber im Optimalfall in diesem Sprint
  P2: wiederkehrender Auftrag (z.B.: Codequalität verbessern)

Definition of Done:

-Alle Aufgabenkriterien sind erledigt
-Die Änderungen wurden an die passende Stelle im Main Ordner integriert
-Der code funktioniert Fehlerfrei
-Der Code wurde von einem weiteren Teammitglied reviewt

Designziele:

-Filter sind ausklappbar (zuerst nur Dauer und länge in km sichtbar die anderen Filter können mit einem Pfeil ausgeklappt werden
-Die routen die die Kriterien erfüllen werden links angezeigt und bei diesen kann man mit linksklick ein Menü ausklappen wo noch mal alle Daten angezeigt werden
-In dem Menü ist die Möglichkeit die jeweilige route auf der karte zu zentrieren
-Unten an der Website Projektdaten mit Entwicklern und co.
-App mit Bilder verschönern, z.B. ein Berg oder so als Hintergrund

Epics:

-Optimieren der Benutzeroberfläche
-Integration von Funktionen 
-Einbinden von verschiedenen Daten (z.B.: Schwierigkeit, Strecke, mögliche Rastgelegenheiten, Dauer, etc.
-Saubere Protokollierung von Änderungen 


Anleitung:

Notwendige libraries mit "py -m pip install -r requirements.txt" installieren (im Projekt Ordner ausführen)
App starten mit "py -m streamlit run app.py" (im Projekt Ordner ausführen)
Hinweise zum Projekt erhalten mit "py project_info.py" (im main Ordner ausführen)

Testing Anleitung:

Im Hauptordner "coverage run --source=main -m unittest discover" ausführen, somit werden die Unittests ausgeführt und angezeigt wieviele Ok sind.
Danach "coverage report" ausführen um anzeigen zu lassen wieviel % an Zeilen Code insgesamt getestet wurden.

Falls die Unittests ohne Coverage ausgeführt werden sollen, im Hauptordner "python -m unittest" ausführen.