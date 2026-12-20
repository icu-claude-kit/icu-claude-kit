# Nouveautés

## 0.5.0

Nouveau plugin `kit-ricerca` avec quatre skills : scrivi-paper (manuscrit complet, de l'analyse au fichier Word), journal-club, schémas conceptuels pour Obsidian, nettoyage des métadonnées. Une nouvelle étape de /kit l'installe ; la désinstallation le retire.

## 0.4.0

Nouvelle étape Homebrew, avant les outils de base : s'il manque, /kit explique comment l'installer dans le Terminal (l'utilisateur tape lui-même le mot de passe du Mac). Le contrôle des outils trouve brew et claude même juste après l'installation. /kit sait désinstaller le kit : tâches planifiées, bloc de règles, état, plugins ; le coffre et Drive restent. Section « Désinstaller le kit » dans le guide.

## 0.3.1

/kit lance le contrôle de l'état une commande à la fois, donc moins de demandes d'autorisation. Le kit respecte `CLAUDE_CONFIG_DIR` s'il est défini. Nouveau test dans une vraie session Claude isolée (`collaudo/sessione-vera.sh`).

## 0.3.0

Le kit ne distribue pas de wiki partagé : le dossier `wiki/condivisa/` est retiré du squelette du coffre, des règles, du guide et de la maintenance hebdomadaire. Les règles du CLAUDE.md changent : /kit propose la mise à jour.

## 0.2.0

Les skills de recherche et de wiki viennent des projets d'origine (medsci-skills, claude-obsidian, ai-modules, licence MIT), installés par une nouvelle étape de /kit. Le contrôle des outils vérifie aussi la commande claude. Nouveau guide d'utilisation.

## 0.1.0

Première version d'essai : installation guidée avec /kit, contrôle de l'état, règles partagées dans le CLAUDE.md, squelette du coffre, trois tâches planifiées (mise à jour du kit, maintenance du coffre, veille bibliographique).
