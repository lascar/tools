# Workflow quotidien avec les worktrees

Pour retirer les ateliers anciens et fermés, commence par `worktree_prune --dry-run`, puis lance `worktree_prune` (20 jours par défaut) ou `worktree_prune 30`. L'âge repose sur les fichiers locaux, l'état Git et les traces de session. Les ateliers modifiés ou actifs sont conservés ; chaque suppression efface sans sauvegarde l’enregistrement Git et le répertoire physique du worktree, et conserve la branche et le journal central. Les fichiers ignorés locaux sont effacés avec le dossier ; seuls les fichiers committés sont conservés dans la branche. Sans argument, `days=20` et `--dry-run` est désactivé : la suppression est réelle. Voir la fiche [worktree_prune / worktree_prune.sh](scripts.md#worktree_prunesh) dans la référence des scripts.

[Retour au README des outils](../README.md) · [Référence des scripts](scripts.md) · [Version TXT](workflow.txt)

Vérifié le 15 octobre 2026. Les exemples décrivent les scripts actuels ; les valeurs propres au projet viennent du `.env` des outils.

Les commandes du serveur et de la console sont définies par `WT_SERVER_COMMANDS` et `WT_CONSOLE_COMMAND`, sous forme de listes d’arguments JSON. Voir la [référence de configuration](../env/README.md) avant d’adapter le profil à un autre projet.

Les définitions Docker complètes viennent de `WT_COMPOSE_CONFIG` et `WT_CI_COMPOSE_CONFIG`. Leurs images, services, volumes et réseaux se règlent dans le même .env. Voir la [configuration Docker](../env/README.md#definition-docker-complete-dans-le-env).

## Branches techniques de test

Les commandes qui acceptent un nom de tâche acceptent aussi une branche technique explicite `test/<nom>`, sans numéro Incwo. Par exemple :

```bash
doc/tools/worktree_reach.sh test/couverture-e2e
```

Si `origin/test/couverture-e2e` est déjà connue, le worktree utilise la branche locale `test/couverture-e2e` avec ce suivi distant. Une branche locale existante est réutilisée ; si aucune branche n’existe, `worktree_reach.sh` la crée depuis la base configurée, comme pour une tâche. `worktree_open.sh` exige une branche existante et `worktree_new.sh` exige une nouvelle branche. Le nom fourni ne commence pas par `origin/`.

Avec le profil habituel, le dossier est `bo.facile-couverture-e2e`. Les notes, rapports Git, sauvegardes et sessions Vim utilisent `couverture-e2e` ; les sujets de commit commencent par `couverture-e2e :`. Le journal et l’alias de reprise sont centraux : `sessions_codex/test/couverture-e2e.jsont` et `sessions_codex/test/couverture-e2e.jsonl`. Les anciens chemins des tâches et tickets sont conservés.

Conserve le nom complet `test/couverture-e2e` pour les commandes ciblées, notamment `worktree_switch.sh`, `worktree_close.sh`, `change_branch.sh`, `desc_git.sh`, `patch.sh`, `is_any_patch.sh`, `relance_serveur.sh`, `relance_console.sh`, `relance_docker.sh` et `worktree_remove.sh`. Depuis le worktree, `commit.sh` et `push.sh` reconnaissent le contexte ; le push vers origin vise `test/couverture-e2e`. Les contrôles d’activité, de collisions, de destination occupée et d’isolation Docker restent applicables.

L’ouverture d’un atelier fermé actualise normalement sa branche distante en avance rapide, puis actualise et fusionne la branche de référence. Utilise `--no-update` avec `worktree_reach.sh` ou `worktree_open.sh` pour ouvrir sans ces opérations Git. Pour préparer seulement le dossier, ajoute `--prepare-only` ; cette option seule ne désactive pas l’actualisation.

Le préfixe technique se configure avec `WT_TEST_PREFIX` (défaut `test/`), distinct des préfixes des tâches et tickets. Le nom doit commencer par une lettre ASCII et ne comporter qu’un segment : lettres, chiffres, `_`, `-` et `.`. Les sous-chemins, `..`, les fins `.` ou `.lock`, le nom de la branche de référence et les identifiants Incwo comme `t_1234_ticket` sont refusés.

## 1. Préparer le terminal

Depuis le dépôt principal, charge les fonctions Bash :

```bash
source ./doc/tools/worktree_shell.sh
```

Recharge cette ligne dans un terminal déjà ouvert après une modification des fonctions. Les scripts exécutables prennent leurs modifications en compte au lancement suivant. Le `.env` est lu comme des données par les outils : ne le charge pas avec `source`.

Le dossier des outils doit être dans le `PATH` pour utiliser les formes courtes ci-dessous. Sinon, appelle les scripts par leur chemin complet. Exécute les commandes depuis le dépôt principal ou un worktree de tâche, jamais depuis le dépôt Git imbriqué du dossier des outils.

Avant de changer de tâche, vérifie le contexte :

```bash
worktree_status.sh
```

### Démarrer la session principale de Pascal

```bash
doc/tools/zz.sh
```

Ce lanceur personnel exige `master` dans le dépôt principal et tous les ateliers de tâches fermés. Vérifie leur état avec `worktree_status.sh` et ferme-les avec `worktree_close.sh` depuis le principal. Un atelier ouvert bloque le lancement avant toute actualisation Git ou action Docker.

Le script effectue ensuite `git pull --ff-only`, attend la fin de `docker_stop_all.sh`, redémarre les services fondamentaux et le runtime principal, puis ouvre quatre onglets : Codex avec le journal central de master, un shell Docker, `merge_to_master.sh` pour l’audit d’intégration et une nouvelle session Codex dédiée au rapport des tâches. Ce dernier onglet exécute automatiquement le fichier indiqué par `WT_REPORT_PROMPT`, qui prévoit la création de `doc/rapport_taches.html` puis son ouverture dans Firefox. Le `.env` doit renseigner `WT_REPORT_PROMPT` et le fichier doit être lisible avant le lancement. Le rapport est ajouté en dernier, donc en sixième position si deux onglets étaient déjà ouverts. Avec `zz.sh --no-report`, seuls les trois premiers onglets sont ouverts et le prompt du rapport n’est pas requis. L’arrêt Docker concerne aussi les conteneurs du projet associés aux autres tâches et à la CI. `--console` ou `--server` remplace le shell du deuxième onglet et se combine avec `--no-report`, dans n’importe quel ordre. Voir la [fiche zz.sh](scripts.md#zzsh) pour les prérequis et le détail.

### Rapport opérationnel des tâches

Le prompt personnel indiqué par `WT_REPORT_PROMPT` dans le `.env` des outils est la source des consignes de génération. Il reste hors du dépôt tools, comme le rapport `doc/rapport_taches.html` et le journal `sessions_codex/master.jsont`. Avant la collecte, la session exécute obligatoirement `git fetch origin` et consigne son résultat ; en cas d’échec, elle signale le blocage et ne lance pas la revue. L’audit `merge_to_master.sh` conserve `--no-fetch` pour éviter un second fetch. La session consulte ensuite Git en lecture seule, écrit le rapport local et actualise le journal. Dans Incwo, la seule écriture autorisée est la note interne hors Scrum décrite ci-dessous ; aucune annonce n’est publiée automatiquement.

Configure `WT_REPORT_PROMPT` avant de lancer le rapport : voir le [prérequis `.env` et l’exemple court de build_rapport_taches.txt](../env/README.md#consignes-personnelles-du-rapport-des-taches).

Les liens du rapport vers une autre page ou un fichier (tâches Incwo, tickets, worktrees et autres ressources) s’ouvrent dans un nouvel onglet avec `target="_blank"` et `rel="noopener noreferrer"`. Les ancres internes (`href` commençant par `#`), notamment les liens de l’index, restent dans l’onglet courant. Vérifier ces attributs avant livraison.

Chaque carte présente en haut à droite deux cases indépendantes **Vu** et **Fait**, accessibles et adaptées aux écrans étroits et au mode sombre. Cocher ou décocher une case synchronise immédiatement la même case sur toutes les cartes portant le même ID de tâche, sans modifier l’autre case ni les autres tâches.

Ce suivi personnel est mémorisé dans le navigateur par ID de tâche et par case, pour le rechargement et les prochains rapports consultés dans le même navigateur et à la même origine. Il ne modifie aucun statut Incwo et ne constitue pas une preuve d’avancement. La synchronisation entre cartes fonctionne aussi si le stockage est indisponible ; un avertissement visible signale alors que les coches ne seront pas conservées au rechargement.

Après la date et le périmètre, la section **Merge to master** présente le résultat et l’analyse de `merge_to_master.sh 4` (commande explicite : `merge_to_master.sh 4 pascal master --no-fetch`). Elle commence par une synthèse courte et les paramètres communs du contrôle, puis traite **chaque tâche dans une fiche séparée**, comme dans les autres parties : titre exact lié à Incwo, branche vérifiée en petits caractères gris, dates de création et de dernière intervention, cases **Vu/Fait** synchronisées. Regrouper toutes les lignes d’une même tâche dans sa fiche, avec son résultat et ses limites propres ; distinguer les changements métier, les seuls tests et les marqueurs de mise en production. Les limites transversales restent dans un court paragraphe commun. Pour chaque tâche, les rubriques suivantes ne retiennent que les mails et interventions strictement postérieurs au plus récent horodatage d’auteur de ses commits métier intégrés. Les dates incluent heure, secondes et fuseau ; ce sont les dates des commits, pas des fusions. Les éléments antérieurs ou égaux sont exclus de l’affichage et des actions, tout en restant dans l’instantané exhaustif. Sans borne vérifiée ou heure comparable, conserver l’élément avec cette limite explicite. Ce filtre précède l’éligibilité et le dédoublonnage, sans réduire les effectifs métier. Les fiches d’audit ne réservent aucun ID pour le dédoublonnage des rubriques opérationnelles suivantes.

Après cette section d’audit et les effectifs, l’index commence par **Merge to master**, puis reprend les rubriques opérationnelles dans cet ordre :

1. **Analyse des mails**.
2. **Les cinq prochaines actions proposées**.
3. **Depuis le précédent rapport**, si disponible.
4. **Mon intervention**.
5. **En attente de réponse**.
6. **En attente**.
7. **Tâches en cours mais hors scrum**.

#### Analyse des mails

La sélection concerne le compte professionnel configuré dans le profil Thunderbird personnel : messages **ouverts dans un onglet ou non lus dans INBOX**, sans limite de date, après exclusion des règles actives qui déplacent ou suppriment les messages hors de l’INBOX. Elle remplace la synthèse générale des sept derniers jours.

Lire les onglets `mailMessageTab` dans `session.json` du profil, en conservant le compte, le dossier et l’UID de chaque `messageURI`. Signaler la date de sauvegarde : ce fichier peut différer de l’interface actuelle. Ignorer les autres comptes et les onglets sans message. Lire les non-lus via le MCP mails avec `seen: false`, toute la pagination, puis les messages utiles sans changer leur état lu/non lu. Les chemins personnels exacts sont définis dans le prompt local, pas dans les scripts tools.

Relire les filtres actifs `msgFilterRules.dat` du compte à chaque revue : ordre, conditions AND/OR et actions de déplacement/suppression. Exclure leurs correspondances même lorsque Thunderbird n’a pas encore exécuté les règles. Signaler les fichiers inaccessibles, critères non reproductibles et messages introuvables ; aucune exclusion incertaine ne doit être présentée comme vérifiée.

Dédupliquer par dossier et UID, conserver l’origine « onglet ouvert », « non lu » ou les deux, puis regrouper par sujet. Présenter le nom exact de la tâche avec son lien vérifié lorsqu’il existe (un titre court pour un sujet sans tâche identifiée), le dernier retour utile daté avec son auteur, puis **l’action à entreprendre et son responsable**. Rapprocher le mail de l’état actuel de la tâche : un onglet ouvert ou un mail non lu ne prouve pas que l’action reste à faire. Signaler un retour déjà traité ou une incertitude, sans inventer de lien ni de priorité.

Afficher les volumes ouverts, non lus, exclus, retenus et regroupés séparément des effectifs des tâches. Conserver les références et limites dans `mail_analysis` de l’instantané JSON, sans corps intégraux ni secrets. Ne modifier aucun mail, onglet ou filtre ; ne charger ni lien distant, image ni pièce jointe automatiquement et n’envoyer aucune réponse.

#### Tâches et actions

Le rapport couvre toutes les tâches ouvertes assignées à Pascal. Chaque tâche est classée une seule fois dans l’instantané exhaustif ; l’affichage de « Mon intervention » applique le filtre décrit ci-dessous. L’analyse des mails ne modifie pas les effectifs. Chaque fiche affiche les dates de création et de dernière intervention substantielle immédiatement sous son titre, au format `JJ/MM/AAAA`. Les rappels automatiques et simples changements de date ou de classement ne constituent pas des interventions ; une intervention absente est indiquée comme telle.

Dans chaque catégorie, les tâches suivent l’ordre visuel de la colonne **En cours** du Scrum « Tâches Pascal par priorité » (sélection `9238867`, Scrum `60276638`), relu via le MCP. Le rapprochement se fait par ID exact, sans transférer le rang d’une tâche d’agent à sa tâche parente. Les tâches ouvertes du périmètre dont l’absence est vérifiée figurent exclusivement hors Scrum, avec leur état fonctionnel rappelé sur la fiche. Une appartenance non vérifiée reste signalée dans sa catégorie, sans conclure à une absence. Hors Scrum, le tri est décroissant sur la dernière intervention, ou la création sans intervention, puis sur la création en cas d’égalité.

Pour chaque tâche dont l’absence a été vérifiée sur un Scrum accessible et exhaustif, lire toutes les notes, pagination comprise. Si aucune ne contient « cette tâche n'est pas dans mon scrum » ou « cette tache n'est pas dans mon scrum », ajouter une seule note interne avec le texte exact « cette tâche n'est pas dans mon scrum ». Ignorer les différences de casse, d’apostrophe et d’espacement pour détecter les doublons. Conserver le résultat, la date et l’ID de note dans l’instantané. Si la lecture est incomplète, ne rien publier ; après une création ambiguë, relire avant de retenter. Cette note ne compte pas comme intervention substantielle et ne modifie ni le tri ni la priorité.

La section **Mon intervention** affiche uniquement l’intersection, par ID exact, des tâches classées dans cette catégorie et des tâches citées dans **Depuis le précédent rapport**. Les autres fiches de cette catégorie sont masquées, sans déplacement dans une autre catégorie ; elles restent dans la collecte exhaustive, les effectifs et l’instantané JSON. Le titre indique le nombre affiché et l’introduction distingue l’effectif total du nombre visible. Si l’intersection est vide, indiquer qu’aucune nouvelle tâche ne nécessite une intervention depuis le précédent rapport. Sans précédent rapport exploitable, signaler la comparaison non vérifiée sans présenter de tâche comme nouvelle. Ce filtre est appliqué avant le dédoublonnage global ci-dessous ; une tâche déjà citée dans une rubrique précédente ne réapparaît donc pas dans « Mon intervention ».

#### Affichage unique et titres des tâches

Parcourir les rubriques dans leur ordre de lecture : mails, actions, changements, intervention, attente de réponse, attente, hors Scrum. Dès qu’une tâche est référencée dans une rubrique, par son ID Incwo exact, ne plus l’afficher dans les rubriques suivantes, même si la première occurrence est une simple référence dans un mail, une action ou un changement. Conserver cette première occurrence et les informations de sa rubrique. Appliquer les critères d’éligibilité avant ce dédoublonnage, sans compléter les cinq actions avec des tâches exclues ni modifier l’ordre Scrum. Adapter les titres, les décomptes visibles et les messages de section vide. Si toutes les tâches d’une section sont déjà citées plus haut, l’indiquer explicitement.

Conserver les effectifs métier exhaustifs et les fiches, actions, changements et preuves complets dans l’instantané JSON ; enregistrer séparément les IDs visibles par rubrique et les doublons masqués. Le dédoublonnage porte sur l’affichage et ne réduit pas la collecte ni les données de comparaison.

Dans toutes les rubriques, y compris les mails, les actions et les changements, le titre reprend le **nom exact de la tâche**, avec son lien Incwo. Lorsqu’une branche associée est vérifiée, afficher son nom **entre parenthèses en petits caractères gris** immédiatement après le titre, avec un contraste adapté aux modes clair et sombre. Privilégier la branche locale du worktree, puis une référence vérifiée de la tâche ; ne pas inventer de branche à partir de l’ID ou de la description. Ne pas remplacer le titre par le nom de branche ou un résumé, ni ajouter un numéro seul en suffixe.

Les **cinq prochaines actions** sont choisies parmi les tâches actionnables ayant un rang Scrum vérifié, dans cet ordre. Ne jamais compléter avec une tâche hors Scrum ou à appartenance non vérifiée. Respecter les blocages et retours attendus ; le rapport peut proposer moins de cinq actions.

Le bilan d’intégration par tâche est affiché uniquement dans la section **Merge to master** ; la sortie complète et les preuves techniques restent dans l’instantané JSON et le terminal d’audit. Les rubriques opérationnelles suivantes ne répètent ni les SHA, ni les messages de commit, ni les états d’intégration ou listes de commits restants. Le rapport ne comporte plus de chapitre « Annonces à faire » ni de rappels d’annonces de livraison. Ne pas afficher les blocs de preuves Git ni les extraits de code. Conserver les conséquences fonctionnelles, validations, limites des contrôles et recettes utiles à une décision. Les preuves techniques peuvent rester dans l’instantané JSON non affiché.

Le chemin d’un worktree et son état local utile peuvent rester dans la fiche, sans répéter l’audit Git. Les contrôles de présence du code sur dev et en production et l’activation des cages restent distincts d’une recette fonctionnelle ; ne pas déduire un déploiement d’une intégration Git, ni une activation de la seule présence du code.

La section **Depuis le précédent rapport** donne le titre et le lien Incwo de chaque tâche concernée, puis le changement fonctionnel constaté. Le HTML conserve un instantané JSON des fiches, rangs Scrum, dates et preuves pour la comparaison suivante ; les anciennes observations ne prouvent pas l’état actuel. Avant livraison, vérifier que les IDs affichés dans « Mon intervention » correspondent à cette intersection après retrait des tâches déjà citées plus haut, qu’aucun ID de tâche ne réapparaît dans une rubrique opérationnelle suivante (les fiches de l’audit sont indépendantes de ce dédoublonnage), que les titres et branches respectent la présentation prévue et que les données masquées sont conservées dans l’instantané, puis l’exhaustivité, l’ordre des sections et de l’index, le tri, les liens, les dates sous les titres, l’exclusion des tâches sans rang des cinq actions et la présence unique des tâches hors Scrum dans leur section.

## 2. Actualiser la base avant une nouvelle tâche

Dans le dépôt principal, sur la branche principale configurée et avec un état adapté :

```bash
pull.sh
```

Cette commande exécute `git pull --ff-only` dans le dossier courant. Elle ne rejoint pas automatiquement le dépôt principal. Un historique divergent provoque un refus.

Cette étape est utile avant de créer une branche : une création part de la branche principale locale sans fetch automatique. L’ouverture d’une tâche existante effectue normalement sa propre actualisation, sauf option ou choix contraire.

## 3. Rejoindre une tâche

La commande habituelle est :

```bash
worktree_reach.sh 1234_ma_tache
```

Son comportement dépend de l’état existant :

- Branche absente : créer la branche et le worktree depuis la base locale.
- Branche connue sans worktree : rattacher un nouveau worktree à cette branche.
- Worktree fermé : préparer et ouvrir son atelier, avec actualisation habituelle.
- Atelier déjà vivant : afficher son onglet d’agent, sans actualisation Git ni activation Docker. Si Codex s’est terminé, normalement ou en erreur, fermer uniquement son superviseur inactif et ouvrir une nouvelle fenêtre Codex ; les autres onglets restent ouverts et une session encore active est conservée.

Le terminal de lancement garde son dossier. La fenêtre de tâche utilise son worktree pour l’agent, les services, le Bash et les notes selon les rôles configurés.

Avant de créer un worktree sans branche locale, `worktree_reach.sh` et `worktree_open.sh` vérifient la branche homonyme sur le remote configuré, même si sa référence n’a jamais été récupérée. Si elle existe, ils la récupèrent et créent la branche locale avec son suivi distant, en conservant ses commits. Une panne réseau ou un échec du fetch interrompt l’ouverture. `worktree_new.sh` vérifie également le remote et refuse une branche qui y existe déjà. Sans remote configuré, la création locale habituelle reste disponible avec `reach` et `new`.

Avec `--no-update`, aucune consultation distante ni aucun fetch n’est effectué : une référence distante déjà connue peut être utilisée ; une branche inconnue reste refusée par `open`, tandis que `reach` conserve sa création depuis la base locale. Pour découvrir une branche jamais récupérée, utiliser l’ouverture avec actualisation. La vérification distante est bornée à 30 secondes et la récupération à 120 secondes.

Pour rouvrir un atelier existant fermé, sans `--no-update`, le script récupère d’abord la version distante de la branche de tâche. Il l’intègre uniquement en fast-forward (`--ff-only`, sans commit de fusion), immédiatement si le worktree est propre ou après le choix de conservation s’il contient du travail local. Il utilise son upstream configuré, ou `origin` et le même nom de branche en l’absence de suivi. Une branche locale non publiée reste utilisable ; une erreur réseau ou une divergence entre les commits locaux et distants arrête l’ouverture sans fusion automatique de ces historiques. Le contrôle distant est limité à 60 secondes et le fetch à 120 secondes. Si le choix effectué autorise la fusion de la base, le script récupère également `origin/master`, avance le master local en avance rapide si nécessaire, puis fusionne la base récupérée dans la branche de tâche si elle ne la contient pas déjà. La branche de tâche est avancée avant cette fusion de la base. Un master local divergent provoque également un arrêt. Ces noms suivent les réglages du profil.

Avec --no-update, cette ouverture évite le fetch, la mise à jour du master local et la fusion dans la tâche. Un atelier déjà vivant est affiché ou son onglet Codex en échec ou disparu est rouvert, même sans cette option. La réouverture ajoute un onglet à la fenêtre de l’atelier retrouvée via un autre onglet vivant ; à défaut de fenêtre identifiable, elle crée une fenêtre Codex. Une branche nouvellement créée part de la base locale sans cette actualisation.

Si GitHub refuse l’authentification SSH pendant le fetch (Permission denied (publickey)), cette étape échoue avant la mise à jour du master local et la fusion dans la tâche. Pour rejoindre l’atelier sans attendre le rétablissement de l’accès, relancer avec --no-update ; les nouveautés distantes ne seront pas intégrées.

Pour ouvrir sans actualisation Git :

```bash
worktree_reach.sh 1234_ma_tache --no-update
```

Pour un ticket :

```bash
worktree_reach.sh t_2345_mon_ticket
```

Les commandes explicites restent disponibles : `worktree_new.sh` exige une nouvelle branche ; `worktree_open.sh` exige une branche déjà connue. Une préparation sans fenêtre ni Docker utilise `--prepare-only` ; elle ne relance aucun onglet en échec.

Dans un nouvel atelier, Codex reçoit le chemin exact `doc/<tâche>_suivi.txt`, lit ce suivi puis attend les instructions de Pascal avant d’en exécuter les étapes. Une session existante et cohérente, arrêtée normalement par le lanceur isolé, est reprise avec ses accès enregistrés, sans répéter `--add-dir` : cette option bloque la reprise avec Codex 0.178/0.179. Les nouvelles sessions reçoivent toujours les accès aux documents et au journal centraux. Si le transcript est absent, illisible, lié à une autre tâche, hors du `CODEX_HOME` actif, incohérent entre ses identifiants, ou sans arrêt isolé confirmé, Codex démarre une nouvelle session avec un message explicatif. Cette session lit le journal central et le suivi, puis attend les instructions. L’ancien transcript et le journal sont conservés ; utilise toujours `worktree_reach.sh`, sans reprise manuelle par `codex resume`. Après activation réussie du serveur, l’URL localhost du point 5 du suivi reflète le port réellement attribué et le protocole HTTP/HTTPS ; elle est réajustée si l’adresse change lors d’une activation ultérieure. Avec `--prepare-only`, cette mise à jour attend le démarrage du serveur.

Les lancements Codex des worktrees de tâches rechargent les exports de `~/.bashrc` (Bash interactif, délai maximal de 15 secondes) et utilisent `--no-daemon`. Un jeton renouvelé est ainsi pris en compte au prochain lancement, sans réutiliser l’environnement du serveur partagé. Les secrets ne sont ni affichés ni écrits dans le registre. Une session encore active reste ouverte.

Pour relancer un Codex arrêté dans un autre terminal, place ce terminal dans le worktree puis lance `doc/tools/relance_codex.sh`. Le terminal actuel est associé au worktree : `worktree_switch.sh` et `worktree_reach.sh` le retrouvent même si la conversation a changé ou si l’ancien onglet est fermé. Un Codex lancé directement depuis ce même répertoire est aussi détecté. La bascule utilise GNOME Terminal et ne crée pas de doublon.

## 4. Traiter les modifications lors d’une ouverture

Si une tâche existante contient du travail local, l’ouverture avec actualisation propose un choix :

- Fusionner en conservant le travail : sauvegarde temporaire par stash, actualisation et fusion, puis réapplication avec l’index. Si la branche contient déjà sa branche distante et la base récupérées, le travail reste en place, sans stash ni fusion ; les modifications concurrentes du même chemin ne bloquent pas ce cas. Une fusion effective signale les collisions avec les autres worktrees par un avertissement, sans les bloquer ni modifier ces autres worktrees. Cela vaut aussi pour l’actualisation de la base locale et mergetool.
- Sauvegarder en patch puis nettoyer : créer une archive vérifiée dans WT_MAIN_ROOT/doc, nettoyer uniquement les fichiers sauvegardés du worktree choisi et ouvrir sans fusion. Les mêmes chemins modifiés dans un autre worktree déclenchent un avertissement ; cet autre travail reste intact.
- Éliminer les changements : choix destructif explicite, limité au worktree choisi, puis ouverture sans fusion. Les modifications des autres worktrees sont signalées et conservées.
- Annuler : choix par défaut lorsque la réponse est vide.

`--no-update` évite cette actualisation et ce menu. Un conflit Git non résolu ou une opération Git en cours peut interrompre le traitement. La vérification de la branche distante précède ce menu : un pull ne supprime pas les modifications locales. Les choix 2 et 3 avancent ensuite la branche vers la version distante récupérée, sans fusionner `master`. Le choix 1 conserve le travail et l’index par stash pendant l’avance rapide et l’éventuelle fusion de la base, puis les réapplique. Un échec conserve le stash avec une indication de récupération. Les collisions entre worktrees distincts sont informatives pour les trois choix. Pour le choix 2, une archive absente ou invalide interdit toujours le nettoyage. Une édition survenue pendant le choix ou la sauvegarde provoque également un arrêt pour préserver le nouveau travail. La restauration ultérieure d’un patch garde ses propres contrôles bloquants de collisions, d’état local et de commit de base : un patch créé avant l’avance rapide peut donc demander une revue manuelle avant réapplication.

Avec `worktree_reach.sh`, seuls les autres worktrees modifiés au cours des sept derniers jours, seuil inclus, participent aux recherches de collisions de l’ouverture. L’activité comprend les fichiers et répertoires, HEAD et son journal ; les liens partagés ne sont pas suivis et la date de l’index Git ne compte pas. Ce seuil ne modifie pas les contrôles des autres commandes.

Lorsqu’un `.gitignore` local est mis de côté, certains fichiers locaux peuvent devenir temporairement visibles comme non suivis. Le choix 1 les laisse sur place s’ils étaient déjà ignorés avant la sauvegarde ; ils ne sont pas ajoutés au stash. Git refuse toujours une fusion qui risquerait de les écraser. Les fichiers suivis modifiés et les nouveaux fichiers non suivis apparus pendant l’opération restent bloquants. Le contrôle final indique le stash à récupérer s’il refuse de poursuivre après la sauvegarde.

En cas de conflit de réapplication du stash, le script peut proposer `git mergetool` dans la tâche. Si la résolution n’est pas terminée, l’ouverture reste interrompue et le travail est conservé. Ne relance pas une restauration ou une fusion à l’aveugle ; examine l’état Git affiché.

## 5. Circuler entre les terminaux

Pour afficher une tâche déjà ouverte :

```bash
worktree_reach.sh 1234_ma_tache
```

Pour revenir à l’affichage du terminal principal :

```bash
worktree_reach.sh
```

`worktree_switch.sh` propose sans argument un menu des worktrees dont l’onglet Codex est ouvert et du terminal principal disponible. Choisis un numéro pour afficher son terminal ; Entrée, 0 ou q annule. Avec un nom de tâche, il affiche directement son terminal existant. Il ne crée pas de fenêtre. Si le terminal principal n’est pas retrouvé, ouvre un terminal dans le dépôt principal. Un Codex arrêté peut être rouvert seul avec `worktree_reach.sh`, sans fermer les autres onglets. Un Codex relancé dans un autre terminal est proposé dans le menu, même sans l’ancien superviseur.

## 6. Faire une modification rapide sans atelier complet

Depuis un terminal ayant chargé `worktree_shell.sh` :

```bash
change_branch.sh 1234_ma_tache
change_branch.sh                  # Revenir dans le dépôt principal sur sa branche de référence
```

`change_branch.sh <tâche>` rejoint toujours un worktree dédié. Si la branche locale existe sans worktree, la commande lui en rattache un dans le répertoire development voisin ; si elle existe uniquement sur le remote configuré, elle la récupère et crée son suivi local dans ce nouveau worktree. Un worktree existant est réutilisé. Si la branche occupe encore le dépôt principal et que la commande part de ce dépôt, elle revient d’abord sur la branche de référence pour la libérer. Le principal reste sur `master` dans le profil personnel.

La création réutilise le mécanisme de `worktree_open.sh` et la préparation locale habituelle : configuration privée, documents, profils, hooks, journal central et tmp partagé. Elle n’ouvre aucun atelier et ne lance aucun serveur. Une branche introuvable, une destination occupée ou une erreur distante interrompt le parcours sans création depuis la base.

La commande contrôle la propreté Git, actualise ensuite la branche de référence dans le dépôt principal par `git pull --ff-only`, effectue un véritable `cd` dans le terminal appelant puis fusionne cette référence dans la branche de tâche avec `git merge --no-edit`. Les autres worktrees conservent leurs branches et fichiers. Un échec avant le déplacement laisse le terminal dans son dossier initial ; un conflit de fusion le laisse dans le worktree cible pour résolution. Sans argument, la commande revient dans le dépôt principal, sans pull ni fusion. La fonction Bash de `worktree_shell.sh` est nécessaire pour déplacer le terminal.

La commande ne consulte pas les processus locaux ni les conteneurs et ne demande pas de sudo ; elle n’arrête ni ne relance aucun service. Les contrôles de propreté, d’opération Git inachevée, d’atelier géré actif et les verrous restent appliqués. Les fichiers personnels et le tmp partagé sont exclus localement via `info/exclude`, même sur une ancienne branche ; les changements de code suivis ou non suivis restent détectés.

### Choisir une commande pour rejoindre une branche

| Commande | Branche locale ou uniquement distante | Branche absente partout | Terminal appelant |
| --- | --- | --- | --- |
| `change_branch.sh` | Crée ou réutilise le worktree dédié | Refuse | Se déplace dans le worktree |
| `worktree_open.sh` | Crée ou réutilise le worktree dédié | Refuse | Reste dans son dossier ; ouvre l’atelier |
| `worktree_reach.sh` | Crée ou réutilise le worktree dédié | Crée une branche depuis la base locale et son worktree | Reste dans son dossier ; ouvre ou affiche l’atelier |
| `worktree_new.sh` | Refuse une branche existante | Crée une branche et son worktree | Reste dans son dossier ; ouvre l’atelier |

Sans branche locale, les commandes interrogent le remote configuré avant de choisir la source. Une panne réseau interrompt l’opération et ne compte pas comme une branche absente. Avec `--no-update`, `open` et `reach` restent hors ligne : une référence distante déjà connue peut être utilisée ; une branche jamais récupérée ne sera pas découverte. `--prepare-only` prépare sans ouvrir d’atelier. L’actualisation et la fusion de la base sont conservées lors des ouvertures habituelles, hors options, choix de nettoyage et atelier déjà actif.

## 7. Sauvegarder le travail

Depuis le Bash du worktree :

```bash
patch.sh make
```

Depuis le dépôt principal, pour une tâche existante :

```bash
patch.sh 1234_ma_tache
```

Les deux formes écrivent dans **WT_MAIN_ROOT/doc**. L’archive contient le commit de base, la branche, l’index, les modifications suivies, suppressions, binaires et fichiers nouveaux non ignorés. Les fichiers personnels ignorés ne sont pas inclus automatiquement.

La création vérifie les empreintes et refuse un changement intervenu pendant la lecture. Elle ne nettoie pas le worktree. Une sauvegarde ne remplace pas un commit.

Pour lister les sauvegardes, y compris quand la tâche n’a plus de worktree :

```bash
is_any_patch.sh 1234_ma_tache
is_any_patch.sh 1234_ma_tache done
```

Sans nom de tâche, `is_any_patch.sh` et `patch.sh list` utilisent la tâche courante. `is_any_patch.sh done` conserve la forme courte pour les sauvegardes déjà traitées.

## 8. Restaurer une sauvegarde

Depuis le worktree de la tâche :

```bash
patch.sh
```

La commande affiche les sauvegardes en attente et leur date, puis demande confirmation. Une archive `.wtpatch.zip` liée à une autre branche ou à un autre commit de base reste conservée mais n’est pas proposée à la restauration automatique, notamment après une fusion lors de l’ouverture d’un atelier. Une restauration explicite incompatible reste refusée. Sans terminal interactif, elle les affiche sans restauration. Si aucun patch n’est disponible, elle le signale.

Pour choisir explicitement une archive :

```bash
patch.sh restore doc/NOM_DU_PATCH.wtpatch.zip
```

Ce chemin est résolu vers WT_MAIN_ROOT/doc, même depuis un worktree. Une archive placée ailleurs est refusée. `--yes` supprime la confirmation uniquement pour une restauration explicitement désignée.

La restauration exige notamment la même branche et le même commit de base, une archive intacte et aucune modification locale incompatible. Les fichiers non suivis restants après un `git checkout .` sont acceptés seulement s’ils sont strictement identiques à la sauvegarde. Tout fichier différent ou étranger bloque la restauration. Ne supprime pas ces fichiers pour contourner un refus.

Après vérification du résultat, l’archive est renommée avec le suffixe `.done` dans le dossier central. Aucun merge automatique n’est effectué. Si le travail est déjà présent, il n’est pas réappliqué.

## 9. Vérifier le travail et les services

Pour produire le rapport de la tâche :

```bash
desc_git.sh 1234_ma_tache
```

Le rapport est écrit dans le dossier de documentation central. Une tâche nommée peut ne plus avoir de worktree : la commande lit sa branche locale, ou sa référence distante déjà connue si la branche locale est absente, sans créer de branche ni de worktree. Il commence par les fichiers modifiés, puis présente les commits dont le sujet commence par le nom exact de la tâche et leurs diffs. Les commits déjà intégrés dans la base restent inclus.

Pour vérifier les collisions locales et lancer les tests configurés :

```bash
worktree_check_conflicts.sh
worktree_test.sh file chemin/du_test --no-db-setup
```

Le scope et le chemin de test dépendent du runner configuré. `--db-setup` est un choix explicite de réinitialisation de la base de test. Les exécutions CI sont sérialisées par un verrou commun.

Si un service de la tâche s’est arrêté :

```bash
relance_serveur.sh
relance_console.sh
```

Ces commandes acceptent aussi un nom de tâche depuis le dépôt principal. `worktree_docker.sh status` affiche les états et `worktree_docker.sh logs` suit les journaux du service courant. Pour détacher une connexion Docker sans arrêter le service : Ctrl-P puis Ctrl-Q.

## 10. Préparer un commit puis pousser

Depuis le worktree de la tâche, prépare explicitement les fichiers utiles et relis l’index avec tes commandes Git habituelles. Exécute ensuite, quand tu souhaites réellement ces actions :

```bash
commit.sh 'fix: corriger le comportement'
push.sh
```

Le script de commit ajoute automatiquement le nom de tâche au message. Ne le fournis pas toi-même. Les fichiers personnels sont refusés ; certains messages spéciaux configurés peuvent préparer des fichiers précis avant le commit.

Le push vise la branche courante de tâche et une destination configurée. Il ne pousse pas directement la branche principale. Une destination de développement peut être indiquée si elle existe dans le profil :

```bash
push.sh development
```

`merge_to_master.sh` et `merge_to_dev.sh` sont des audits d’intégration. Ils ne réalisent aucune fusion ni aucun déploiement ; leur fetch par défaut actualise les références. `--no-fetch` utilise les références déjà disponibles.

## 11. Fermer puis reprendre

Commence par afficher les ateliers ouverts :

```bash
worktree_status.sh
```

Le statut indique les onglets actifs de chaque atelier et le total ouvert. Il ignore les anciennes traces de processus terminés et les terminaux manuels non gérés.

Enregistre les buffers de l’éditeur et termine les commandes que tu veux conserver. Depuis le worktree :

```bash
worktree_close.sh
```

Depuis le dépôt principal, pour fermer une seule tâche :

```bash
worktree_close.sh 1234_ma_tache
```

Pour fermer tous les ateliers ouverts, lance sans argument depuis le dépôt principal :

```bash
worktree_close.sh
```

Les ateliers sont fermés successivement avec les mêmes protections. Le premier refus interrompt la suite ; le message précise la tâche bloquante et le nombre de fermetures réussies. Les ateliers déjà fermés le restent. Enregistre les buffers avec `:wall` si nécessaire, traite le blocage signalé, puis relance depuis le principal pour fermer les ateliers restants. S’il n’y en a aucun, la commande le signale sans action. Le terminal et les services du dépôt principal sont conservés.

La fermeture vérifie les activités, peut proposer l’arrêt coopératif de commandes, arrête les services de la tâche et crée une sauvegarde vérifiée dans WT_MAIN_ROOT/doc s’il reste du travail. Un refus ou un blocage laisse la fermeture suspendue ; aucun arrêt forcé n’est effectué.

Pour les terminaux supplémentaires ouverts manuellement dans le worktree, les commandes actives et leurs processus enfants sont également présentés avant une proposition d’arrêt avec confirmation. Un refus les conserve ; une commande qui reste active bloque la fermeture. Aucun arrêt forcé n’est effectué.

Les nouvelles connexions Docker désactivent la transmission des signaux du client au conteneur pour permettre leur fermeture. Pour une ancienne connexion encore active, détache-la avec Ctrl-P puis Ctrl-Q dans son onglet avant de relancer la fermeture ; aucun signal ne lui est envoyé.

Le worktree, la branche, les documents et le journal central restent disponibles. Le dossier de documents du worktree est un lien symbolique vers le dossier central du dépôt principal : les notes et rapports écrits depuis un atelier y sont enregistrés directement. La fonction Bash revient au dépôt principal si le shell appelant est conservé ; un terminal supplémentaire reconnu comme appartenant à l’atelier peut être fermé.

Pour reprendre :

```bash
worktree_reach.sh 1234_ma_tache
```

## 12. Retirer un worktree terminé

Cette action est distincte de la fermeture. Depuis le dépôt principal et uniquement lorsque tu as décidé de retirer le dossier :

```bash
worktree_remove.sh 1234_ma_tache
```

Le script exige un worktree inactif, sans modifications Git ni fichiers non suivis, puis supprime son enregistrement Git et son dossier **sans sauvegarde**. Les fichiers ignorés locaux sont effacés avec le dossier ; seuls les fichiers committés sont conservés dans la branche. Les permissions peuvent nécessiter une opération privilégiée ciblée. La branche et le journal central sont conservés ; aucune branche distante n’est supprimée.

Le nom de tâche est obligatoire et la suppression est réelle, sans option d’aperçu. `worktree_close.sh` ferme seulement l’atelier et conserve son dossier ; `worktree_remove.sh` supprime un dossier ciblé ; `worktree_prune` supprime les dossiers éligibles selon leur ancienneté. Les patchs existants restent dans WT_MAIN_ROOT/doc.
