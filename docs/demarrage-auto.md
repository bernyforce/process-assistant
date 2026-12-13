# Démarrage automatique du cockpit

Le cockpit (`./rag.sh serve`, http://127.0.0.1:8765) démarre seul à l'ouverture de session grâce à un LaunchAgent macOS.
Le serveur lance aussi ttyd sur 127.0.0.1:7681 pour le terminal intégré de /visite, et l'arrête quand il s'arrête. ttyd sert sous un chemin secret (-b /jeton) tiré à chaque démarrage, gardé en mémoire seulement : sans lui, une page d'un autre site ne peut pas ouvrir de shell, même par rebinding DNS. Le plist n'a pas à changer.
Si le processus meurt, launchd le relance (KeepAlive). La mesure du 2026-12-13 donne un retour en 0,6 s (`preuves/visite/log/launchd-keepalive.log`).

## Le fichier plist

Copie de référence : `outils/launchd/com.bernard.process-assistant.plist`. Copie active : `~/Library/LaunchAgents/com.bernard.process-assistant.plist`.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>com.bernard.process-assistant</string>
  <key>ProgramArguments</key>
  <array><string>~/orca/workspaces/process-assistant/rudd/rag.sh</string><string>serve</string></array>
  <key>WorkingDirectory</key><string>~/orca/workspaces/process-assistant/rudd</string>
  <key>EnvironmentVariables</key>
  <dict><key>PATH</key><string>/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin</string></dict>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>ThrottleInterval</key><integer>5</integer>
  <key>StandardOutPath</key><string>~/Library/Logs/process-assistant/serve.log</string>
  <key>StandardErrorPath</key><string>~/Library/Logs/process-assistant/serve.err.log</string>
</dict>
</plist>
```

Dans le vrai fichier, `~` est écrit en chemin absolu, car launchd ne développe pas `~`.
Journaux : `~/Library/Logs/process-assistant/serve.log` et `serve.err.log`.

## Commandes

| But | Commande |
|---|---|
| Installer et charger | `cp outils/launchd/com.bernard.process-assistant.plist ~/Library/LaunchAgents/ && launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.bernard.process-assistant.plist` |
| Voir l'état | `launchctl print gui/$(id -u)/com.bernard.process-assistant \| grep -E "state\|runs"` |
| Redémarrer | `launchctl kickstart -k gui/$(id -u)/com.bernard.process-assistant` |
| Arrêter (jusqu'au prochain chargement) | `launchctl bootout gui/$(id -u)/com.bernard.process-assistant` |
| Retirer pour de bon | `launchctl bootout gui/$(id -u)/com.bernard.process-assistant; rm ~/Library/LaunchAgents/com.bernard.process-assistant.plist` |
| Vérifier les ports | `lsof -nP -iTCP -sTCP:LISTEN \| grep -E "ttyd\|:8765"` (les deux sur 127.0.0.1 seulement) |

Un `kill` simple ne suffit pas à arrêter le service : launchd le relance. Il faut `bootout`.

[Retour en haut](#démarrage-automatique-du-cockpit)
