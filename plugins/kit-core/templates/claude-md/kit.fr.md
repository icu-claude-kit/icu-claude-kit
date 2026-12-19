# Règles du kit (gérées par /kit : modifier seulement hors des marqueurs KIT)

## Langue
Réponds toujours en français. Le code, les noms de variables et la terminologie médicale standard peuvent rester en anglais.

## Données des patients
N'écris jamais de donnée qui identifie un patient (nom, date de naissance, numéro de dossier, NISS) dans un prompt, dans le coffre ou dans un document. Travaille sur des données pseudonymisées. En cas de doute, arrête-toi et demande.

## Statistique
Chaque valeur statistique (p, intervalles de confiance, effets, AUC, effectifs) vient d'un code exécuté sur les données réelles, jamais d'une estimation de tête. Montre le code, la sortie et le fichier de données. Sans données réelles, arrête-toi et dis-le.

## Citations
Avant d'utiliser un article pour soutenir une affirmation, lis le texte intégral : wiki, Google Drive (`Medicina/<TEMA>/`), PubMed Central ou accès libre, preprint. Si le texte intégral est introuvable, cite quand même et dis-le explicitement. Les références d'un manuscrit se livrent au format RIS.

## Écriture
Voix active, phrases concrètes, pas de remplissage ni d'emphase. Pas de tirets longs (em dash). Pas de vocabulaire typique de l'IA (pivotal, crucial, delve, leverage, underscore, foster, showcase). Dans les manuscrits, aucune déclaration d'usage de l'IA dans le corps du texte : l'auteur l'ajoute lui-même.

## Où enregistrer
- État d'un projet : une note par projet dans `Task/_tasks/` du coffre ; le matériel dans `Task/<nom>/`.
- Connaissances médicales : `wiki/` (commandes /save et /wiki-ingest). `wiki/condivisa/` est en lecture seule : il arrive avec les mises à jour du kit.
- PDF des articles : Google Drive, `Medicina/<THÈME>/`.
- Chaque information vit à un seul endroit : les autres notes y renvoient, sans la copier.

## Kit
État de l'installation, mises à jour et aide : /kit.
