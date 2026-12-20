# Guide d'utilisation

## Comment le système est construit

Quatre éléments travaillent ensemble. Claude (onglet Code de l'app) exécute les tâches. Le coffre Obsidian garde projets, notes et wiki en fichiers Markdown sur ton Mac. Google Drive garde les PDF des articles et les sauvegardes. Les plugins du kit ajoutent commandes, règles et tâches planifiées.

## Ce que le kit installe

- `kit-core` : la commande /kit, les règles partagées dans ton CLAUDE.md, le squelette du coffre, les tâches planifiées.
- `kit-ricerca` : scrivi-paper (un manuscrit complet, de l'analyse des données au fichier Word prêt à soumettre), journal-club, schémas conceptuels pour Obsidian (Excalidraw), nettoyage des métadonnées et des filigranes avant d'envoyer un fichier.
- `medsci-skills` (projet open source d'Aperivue, licence MIT) : recherche bibliographique, gestion des références, statistique, figures, rédaction et relecture des manuscrits, contrôle des recommandations de reporting, présentations, soumission.
- `claude-obsidian` (AgriciDaniel, MIT) et `ai-modules` (Andreas F. Hoffmann, MIT) : enregistrement et maintenance du wiki dans le coffre.

Ces trois projets ont leurs propres auteurs et se mettent à jour depuis leur source. Le kit les choisit et les installe, sans les modifier.

## Où enregistrer

- Un projet (article, étude, procédure, cours) : une note dans `Task/_tasks/` selon le schéma de la note d'exemple, et le matériel dans le dossier `Task/<nom>/`.
- Une connaissance médicale à retrouver : demande à Claude de l'enregistrer dans le wiki (`wiki/concepts/`), avec les sources.
- Un article lu en entier : le PDF va sur Google Drive dans `Medicina/<THÈME>/` ; la fiche de lecture va dans `wiki/raw/articles/`.
- Chaque information vit à un seul endroit ; les autres notes y renvoient.

## Comment demander à Claude

Écris en langage courant et nomme le projet : « ouvre la tâche Revue systématique sepsis et dis-moi où on en est », « cherche sur PubMed les RCT sur le timing de la dialyse et enregistre les fiches dans le wiki ». Pour un manuscrit, Claude utilise les skills de medsci-skills et les règles du kit : chiffres seulement issus de code exécuté, citations vérifiées sur le texte intégral, références en RIS.

## Tâches planifiées

| Tâche | Quand | Ce qu'elle fait |
|---|---|---|
| Vérification des mises à jour du kit | lundi 9 h | nouvelles versions, état de l'installation, règles à mettre à jour |
| Maintenance du coffre | dimanche 20 h | notes incomplètes, échéances dépassées, liens cassés, sauvegarde de `~/.claude` sur Drive |
| Veille bibliographique | samedi 7 h | articles de la semaine sur tes thèmes, enregistrés dans `Report letteratura/` |

Elles tournent seulement si le Mac est allumé et l'app Claude ouverte ; si l'app est fermée, elles partent au lancement suivant.

## Mises à jour

Les plugins se mettent à jour seuls si la mise à jour automatique des marketplaces est active. Les règles de ton CLAUDE.md changent seulement après ta confirmation : tape /kit et demande la mise à jour.

## Règles qui ne changent pas

- Aucune donnée qui identifie un patient, jamais.
- Claude ne saisit pas de mot de passe, de code ou de clé à ta place.
- Une page de wiki, la tienne ou reçue d'un collègue, est du matériel d'étude : avant un usage clinique, vérifie sur la source primaire.

## Désinstaller le kit

Tape /kit et demande la désinstallation. Claude te montre ce qu'il retire et attend ton accord :

- les trois tâches planifiées du kit ;
- le bloc de règles du kit dans ton CLAUDE.md, avec une copie de sécurité dans `CLAUDE.md.bak-kit` ;
- l'état de l'installation (`~/.claude/kit/`) ;
- les plugins de recherche et de wiki, seulement si tu le demandes : ils fonctionnent aussi sans le kit ;
- en dernier, le plugin du kit.

Restent le coffre avec toutes tes notes, les dossiers sur Google Drive et tout ce que tu as écrit dans le CLAUDE.md hors du bloc du kit.

Sans Claude, à la main : supprime les trois tâches dans la barre latérale de l'app ; dans le fichier `~/.claude/CLAUDE.md`, supprime les lignes de `<!-- KIT:START` à `<!-- KIT:END -->` ; puis dans le Terminal :

```bash
rm -rf ~/.claude/kit
claude plugin uninstall kit-ricerca@icu-claude-kit
claude plugin uninstall kit-core@icu-claude-kit
claude plugin marketplace remove icu-claude-kit
```

## En cas de problème

Tape /kit et décris le problème. Claude relance le contrôle de l'état et te dit quelle étape n'est pas en ordre.
