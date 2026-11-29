# Lebensrätsel

Die mitgelieferte Version enthält ein verschlüsseltes Puzzlemotiv. Die Antwort auf die Einstiegsfrage öffnet das Spiel. Groß- und Kleinschreibung spielen keine Rolle. Das ZIP vollständig entpacken und index.html öffnen. Auch der bisherige Einstieg über hülle.html führt zum Spiel. Die eigenständig spielbare Datei liegt unter docs/index.html. Die Teile liegen zufällig um das Raster. Mit Maus oder Finger an ihren Platz ziehen. Rückgängig und Wiederholen gelten für freie und eingerastete Züge. Ein neuer Zug verwirft die Wiederholungsliste. Das Puzzle ist gelöst, wenn alle 100 Teile richtig liegen.

## Eigenes Bild und Codewort

Python 3 und die Pakete cryptography und Pillow werden nur zum Erstellen gebraucht. Im entpackten Ordner ausführen:

    python -m pip install cryptography pillow
    python packen.py /pfad/zu/meinem-bild.jpg

Ein PNG oder JPEG verwenden. Das Spielfeld übernimmt das Seitenverhältnis des Bildes. Die gewünschte Rätselantwort und danach ein Codewort vom Autor eingeben. Beides zusammen öffnet das Spiel, so löst niemand das Rätsel allein durch Raten der Antwort. Die Relay-Adresse kann für einen ersten Test leer bleiben. Das Skript ersetzt docs/index.html. Originalbild und Zugangsdaten außerhalb des Repositorys aufbewahren. Ein bereits eingechecktes Original bleibt in der Git-Historie sichtbar.

## GitHub Pages

Nur den Ordner docs mit der erzeugten index.html in den main-Branch des gewünschten Repositorys hochladen. In Settings → Pages „Deploy from a branch“, „main“ und „/docs“ auswählen und speichern. Für das Repository ist der Name lebensraetsel vorgesehen.

Die öffentliche Datei enthält den Startbildschirm, den Spielcode und den verschlüsselten Inhalt. Antwort und Codewort werden lokal (durch ein Nullzeichen getrennt) mit PBKDF2-SHA-256, 600.000 Iterationen und zufälligem Salt verarbeitet. Ein Tresor ohne Codewort (älteres Format) öffnet weiter nur mit der Antwort. Nach dem ersten richtigen Öffnen merkt sich der Browser Antwort und Codewort im lokalen Speicher, damit sie beim nächsten Besuch nicht erneut eingegeben werden müssen. Das gilt nur für diesen Browser und diese Adresse. Wer Zugriff auf das Gerät hat, kann sie dort im Klartext lesen. AES-256-GCM schützt das Motiv und die Relay-Konfiguration. Die Antwort lässt sich aus der öffentlichen Frage erraten, das Codewort nicht. Dieser Schutz ist für eine Überraschung gedacht. Wer beides kennt, kann das Bild und das Relay-Token nach dem Öffnen auslesen.

## Abschlussmeldung einrichten

### Direkt an ntfy (Standard)

Beim Lösen sendet das Spiel direkt POST <Thema>/<Ereignis-ID> mit dem Text `Das Puzzle wurde gelöst.` an ntfy. Das Thema steht als Konstante `NTFY` am Ende von vorlagen/spiel.html.in und damit im öffentlichen Quelltext. Wer die Seite ansieht, kann es lesen und Nachrichten dorthin senden. Darum einen langen Zufallsnamen wählen. Wiederholungen nach einem Fehlschlag nutzen dieselbe ID. Der Versand funktioniert auch aus einer lokal geöffneten Datei. Soll das Thema nicht im Quelltext stehen, bei packen.py eine HTTPS-Adresse angeben und das Token leer lassen. Sie hat dann Vorrang vor `NTFY` und liegt im verschlüsselten Tresor.

### Über das Relay

1. Einen Cloudflare Worker mit dem Inhalt von relay.mjs anlegen.
2. In den Worker-Einstellungen ALLOWED_ORIGIN auf den Ursprung der veröffentlichten Seite setzen, etwa https://meinname.github.io (ohne Projektpfad und ohne abschließenden Schrägstrich). WEBHOOK_URL als Secret auf den eigenen HTTPS-Endpunkt setzen, der JSON per POST annimmt. PUZZLE_TOKEN als Secret mit einem zufällig generierten Wert setzen.
3. Worker bereitstellen. packen.py erneut ausführen und die HTTPS-Adresse des Workers sowie denselben Token eingeben. Die neue docs/index.html auf GitHub hochladen.
4. Puzzle auf der veröffentlichten Seite lösen und den Eingang am Ziel prüfen. Der Worker meldet Erfolg, wenn das Ziel den Aufruf mit HTTP 2xx bestätigt.

Das Ziel erhält event, id und message. Bei einem erneuten Sendeversuch für denselben Abschluss bleibt die ID gleich. Empfänger können anhand dieser ID doppelte Meldungen verwerfen. Eine spätere E-Mail lässt sich über einen Webhook-Empfänger mit E-Mail-Aktion versenden. Das Spiel prüft den Abschluss im Browser. Personen mit Codewort können einen Abschluss selbst melden. Die eigentliche Zieladresse bleibt auf dem Server.
