# Workflow worktree — index des outils

[Version HTML](README.html) · [Version TXT](README.txt) · [Configuration du .env](env/README.md)

Inventaire actualisé le 20 novembre 2026 : **31 commandes et 2 fichiers de support Bash** au format `.sh`, ainsi que la commande `worktree_prune` sans extension (alias de `worktree_prune.sh`). Les versions Markdown servent de source ; chaque page existe aussi en HTML et TXT. Les liens du Markdown permettent de naviguer dans un lecteur Markdown ou sur une forge Git. Pour lire la documentation dans un navigateur local, ouvre la [version HTML](README.html).

## Lire dans l’ordre

- [Prérequis et installation](doc/installation.md) — préparer le poste, configurer les outils et vérifier l’installation.
- [Workflow quotidien](doc/workflow.md) — préparer le terminal, rejoindre une tâche, travailler, sauvegarder, restaurer et terminer.
- [Référence des scripts](doc/scripts.md) — arguments, effets et exemples des commandes actuelles.
- [Configuration du .env](env/README.md) — rôle et syntaxe de chaque variable, commandes du serveur et de la console.
- [Modèle de configuration](.env.example) — exemple générique, à adapter seulement pour une nouvelle installation.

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

## Démarrer la session principale

- [zz.sh](doc/scripts.md#zzsh) — vérifier les ateliers fermés, actualiser master, relancer Docker et ouvrir Codex, le shell Docker, l’audit d’intégration et le rapport automatique des tâches.
- [Rapport opérationnel des tâches](doc/workflow.md#rapport-operationnel-des-taches) — analyser d’abord les mails ouverts ou non lus hors filtres, puis présenter les actions et les tâches selon la priorité Scrum.

## Rejoindre et gérer les ateliers

- [worktree_reach.sh](doc/scripts.md#worktree_reachsh) — créer, ouvrir ou afficher une tâche ; avant la réouverture, actualiser sa branche distante en avance rapide ; sans argument, afficher le terminal principal.
- [worktree_new.sh](doc/scripts.md#worktree_newsh) — créer explicitement une nouvelle branche et son worktree.
- [worktree_open.sh](doc/scripts.md#worktree_opensh) — ouvrir une branche existante dans son worktree.
- [worktree_open_current.sh](doc/scripts.md#worktree_open_currentsh) — ouvrir l’atelier du worktree courant.
- [worktree_switch.sh](doc/scripts.md#worktree_switchsh) — choisir un worktree ouvert et afficher son terminal.
- [worktree_status.sh](doc/scripts.md#worktree_statussh) — afficher l’état Git des worktrees, leurs ateliers ouverts ou fermés et le total ouvert.
- [worktree_close.sh](doc/scripts.md#worktree_closesh) — fermer un atelier ; sans argument depuis le principal, fermer tous les ateliers ouverts en conservant les worktrees.
- [worktree_remove.sh](doc/scripts.md#worktree_removesh) — supprimer explicitement un worktree fermé et son dossier, sans sauvegarde.
- [worktree_prune / worktree_prune.sh](doc/scripts.md#worktree_prunesh) — retirer les worktrees inactifs depuis 20 jours ; `--dry-run` affiche les candidats.
- [change_branch.sh](doc/scripts.md#change_branchsh) — créer ou rejoindre le worktree dédié d’une branche locale ou distante, actualiser la base puis la fusionner.

## Sauvegarder et examiner le travail

- [patch.sh](doc/scripts.md#patchsh) — créer, lister ou restaurer une sauvegarde.
- [is_any_patch.sh](doc/scripts.md#is_any_patchsh) — lister les sauvegardes d’une tâche, même sans worktree.
- [desc_git.sh](doc/scripts.md#desc_gitsh) — produire le rapport des commits de la tâche, avec les fichiers modifiés en tête.
- [worktree_check_conflicts.sh](doc/scripts.md#worktree_check_conflictssh) — repérer les fichiers modifiés ailleurs et simuler une fusion.

## Exécuter et relancer les services

- [sync_incwo_db.sh](doc/sync_incwo_db.md) — comparer la structure MySQL locale aux métadonnées Incwo, produire les rapports SQL/Markdown, tenter la préparation des mots de passe locaux via `PASSWORD` du `.env` (avertissement non bloquant), puis les deux dumps après succès ; `--apply` teste sur une copie isolée puis applique les changements conservateurs.
- [worktree_lance_master.sh](doc/scripts.md#worktree_lance_mastersh) — ouvrir les onglets des services du dépôt principal.
- [worktree_docker.sh](doc/scripts.md#worktree_dockersh) — gérer les services Docker d’un worktree.
- [relance_serveur.sh](doc/scripts.md#relance_serveursh) — remettre en service et attacher le serveur ciblé.
- [relance_console.sh](doc/scripts.md#relance_consolesh) — remettre en service et attacher la console ciblée.
- [relance_docker.sh](doc/scripts.md#relance_dockersh) — alias actuel de la relance du serveur.
- [docker_stop_all.sh](doc/scripts.md#docker_stop_allsh) — arrêter les conteneurs selon le contexte courant.
- [worktree_test.sh](doc/scripts.md#worktree_testsh) — lancer le runner de tests configuré depuis la tâche.

## Git et sessions

- [pull.sh](doc/scripts.md#pullsh) — faire un pull en avance rapide dans le dossier courant.
- [commit.sh](doc/scripts.md#commitsh) — committer l’index préparé dans le worktree de tâche.
- [push.sh](doc/scripts.md#pushsh) — pousser la branche de tâche vers une destination configurée, ou master vers dev-b avec `development`.
- [merge_to_master.sh](doc/scripts.md#merge_to_mastersh) — auditer l’intégration dans la branche principale, sans fusion.
- [merge_to_dev.sh](doc/scripts.md#merge_to_devsh) — auditer l’intégration dans une branche de développement, sans fusion.
- [relance_codex.sh](doc/scripts.md#relance_codexsh) — reprendre l’agent dans le worktree courant.
- [vim_session.sh](doc/scripts.md#vim_sessionsh) — ouvrir une session d’éditeur existante ou les notes de la tâche.
- [put_branch_in_idea.sh](doc/scripts.md#put_branch_in_ideash) — écrire le marqueur de branche configuré.

## Fichiers de support Bash

- [worktree_shell.sh](doc/scripts.md#worktree_shellsh) — à charger avec `source` pour les fonctions du terminal.
- [worktree_bashrc.sh](doc/scripts.md#worktree_bashrcsh) — fichier chargé automatiquement par les onglets gérés.

## Conventions de ce guide

Les exemples utilisent `1234_ma_tache` et `t_2345_mon_ticket`. Les préfixes de branches, chemins, services, ports et titres d’onglets viennent du `.env` des outils. `WT_MAIN_ROOT` désigne le dépôt principal ; les scripts Python le lisent dans `.env`, sans l’exporter automatiquement dans ton terminal Bash.

Les patchs et leurs fichiers `.done` se trouvent toujours dans **WT_MAIN_ROOT/doc**, commun à toutes les tâches. Le code et les opérations Git d’une tâche restent dans son worktree. Les journaux d’agent utilisent le dossier central configuré.

Les commandes d’ouverture conservent le dossier du terminal de lancement. `change_branch.sh` fait un véritable `cd` grâce à la fonction Bash. La fermeture peut fermer le shell appelant s’il s’agit d’un onglet supplémentaire de l’atelier ; lorsqu’il est conservé, la fonction revient au dépôt principal.

La référence couvre les `.sh` présents et la commande `worktree_prune` sans extension. Lors de la vérification initiale du 15 octobre, les aides des 28 commandes alors présentes ont été exécutées sans action ; les comportements ont été recoupés avec les modules appelés. Cette vérification documentaire n’a démarré aucun service, ouvert aucun atelier ni exécuté de commit, push ou fusion.

## Installer et vérifier

Le fichier `.env` placé à côté des scripts contient les réglages propres à l’installation, y compris les définitions complètes des conteneurs applicatifs et CI. Avec WT_COMPOSE_CONFIG et WT_CI_COMPOSE_CONFIG renseignés, les outils génèrent leurs fichiers Compose sans dépendre des fichiers Compose du projet. Il est ignoré par Git et reste privé. `.env.example` fournit un profil générique à adapter ; conserve ton `.env` existant lors d’une mise à jour.

```bash
# Pour une nouvelle installation uniquement :
cp .env.example .env
python3 _wt_config.py --check
```

Le format est `CLE=valeur`, avec des guillemets pour une valeur contenant des espaces. Les listes, objets et chaînes multilignes utilisent du JSON entouré de guillemets simples. Les valeurs ne sont jamais exécutées comme du shell : pas de `source .env`, de substitution de commande ni d’expansion de variables. Les chemins relatifs de `WT_MAIN_ROOT` partent du dossier des outils ; les chemins projet partent de cette racine. `WT_CONFIG_FILE` sélectionne un autre fichier ; une variable `WT_*` exportée prend le pas sur ce fichier.

Les paramètres sont regroupés par usage :

- `WT_MAIN_ROOT`, `WT_PROJECT_NAME`, `WT_WORKTREE_PREFIX`, `WT_STATE_DIR` : dépôt et stockage local.
- `WT_BASE_BRANCH`, `WT_REMOTE`, `WT_FEATURE_PREFIX`, `WT_TICKET_PREFIX` : conventions Git. Les noms des commandes historiques contenant `master` restent des alias de la branche configurée.
- `WT_PROFILE_FILES`, `WT_PROFILE_OVERRIDE`, `WT_AGENT_INSTRUCTIONS`, `WT_COPY_FILES`, `WT_LEGACY_ROOT_ALIASES` : instructions et fichiers personnels des ateliers.
- `WT_JOURNAL_DIR`, `WT_PERSONAL_NAMES`, `WT_PERSONAL_PREFIXES`, `WT_SHARED_TEMP_DIR`, `WT_NOTES_TEMPLATE` : journaux centralisés, exclusions des commits, fichiers temporaires et notes.
- `WT_ROLE_TITLES`, `WT_MAIN_ROLE_TITLES`, `WT_TERMINAL_PROFILE_NAMESPACE`, `WT_TERMINAL_PROFILE_TITLE` : onglets et profil GNOME.
- `WT_COMPOSE_CONFIG`, `WT_CI_COMPOSE_CONFIG` : définitions Docker complètes (images, services, volumes, réseaux et paramètres applicatifs ou CI) ; voir la [configuration Docker](env/README.md#definition-docker-complete-dans-le-env).
- `WT_COMPOSE_FILE`, `WT_COMPOSE_ENV_FILE`, `WT_DOCKER_PROJECT`, `WT_DOCKER_PREFIX`, `WT_APP_SERVICES`, `WT_INFRA_SERVICES`, `WT_MODES` : Compose et services. Le `.env` des outils est distinct du fichier d’environnement transmis à Compose.
- `WT_CONTAINER_PATH`, `WT_MAIN_PORT`, `WT_PORT_START`, `WT_PORT_END`, `WT_DEBUG_PORT`, `WT_INTERNAL_PORT`, `WT_INTERNAL_DEBUG_PORT` : montages et ports.
- `WT_CONSOLE_SERVICE`, `WT_SHELL_SERVICE`, `WT_PROXY_SERVICE`, `WT_HTTP_SERVICE`, `WT_TLS_SERVICE`, `WT_DEBUG_SERVICE` : services affectés aux rôles internes du workflow.
- `WT_SERVER_COMMANDS`, `WT_CONSOLE_COMMAND` : commandes applicatives de lancement dans les conteneurs ; voir la [référence de chaque variable](env/README.md).
- `WT_SERVER_PROBE`, `WT_INFRA_PROBE` : commandes de disponibilité, sous forme de tableaux d’arguments ; aucune dépendance à un langage ou à une base de données dans le moteur.
- `WT_APP_NETWORKS`, `WT_EXTERNAL_NETWORKS`, `WT_PRIVATE_NETWORK`, `WT_SHARED_NETWORK`, `WT_APP_ALIAS`, `WT_ALIAS_SERVICES` : réseaux privés et infrastructure commune.
- `WT_PROXY_TEMPLATE`, `WT_PROXY_CONFIG_PATH`, `WT_PROXY_VOLUME`, `WT_VOLUMES`, `WT_VOLUME_PREFIX`, `WT_RUNTIME_DIRS`, `WT_SHARED_CONFIG_FILES` : proxy et fichiers du runtime. Le marqueur `@PORT@` du modèle est remplacé par le port attribué.
- `WT_RUNTIME_LABEL`, `WT_WORKTREE_LABEL` : reconnaissance des conteneurs ; conserver les valeurs lors d’une migration de runtimes existants.
- `WT_CI_*` : Compose, commande de test, cache et dépendances de l’exécution CI.
- `WT_SPECIAL_COMMITS`, `WT_PUSH_TARGETS`, `WT_FORCE_PUSH_REMOTES`, `WT_AUDIT_TARGETS` : conventions Git optionnelles, fichiers associés à des messages spéciaux et éventuelle commande préalable à une destination de push.

Les contrôles refusent une configuration invalide. Les commandes externes restent des listes d’arguments, sans `eval`. Le protocole interne conserve les rôles `console` et `server`, mais leurs libellés, services et sondes sont configurables.

## Utilisation

Depuis un terminal Bash, charge le fichier à son emplacement réel :

```bash
source /chemin/vers/tools/worktree_shell.sh
worktree_reach.sh 1234_ma_tache
worktree_reach.sh                 # Afficher le terminal principal existant
worktree_close.sh 1234_ma_tache
```

### Voir les ateliers ouverts et les fermer

```bash
worktree_status.sh                # État Git, onglets actifs et nombre d’ateliers ouverts
worktree_close.sh 1234_ma_tache   # Fermer uniquement cette tâche
```

Sans argument, `worktree_close.sh` ferme la tâche courante lorsqu’il est lancé dans son worktree. Depuis WT_MAIN_ROOT, il ferme tous les ateliers de tâches ouverts, un par un. Les ateliers déjà fermés sont ignorés ; le terminal et les services du principal restent disponibles.

La fermeture collective s’arrête au premier refus (buffers Vim non enregistrés, commande active non arrêtée ou sauvegarde impossible). Le message indique la tâche bloquante et le nombre de fermetures réussies. Corrige le blocage, puis relance la même commande depuis le principal : les ateliers encore ouverts sont de nouveau détectés. Aucune branche ni aucun worktree n’est supprimé.

Le statut et la fermeture collective reconnaissent aussi un Codex relancé dans un autre terminal du worktree, même sans les anciens onglets ou avec une nouvelle conversation. Un simple shell sans Codex ne suffit pas à déclarer un atelier ouvert.

`worktree_reach.sh` crée ou rattache le worktree si nécessaire, ouvre un atelier fermé, ou affiche un atelier vivant. À la réouverture d’un worktree existant fermé, il récupère sa branche distante et l’intègre uniquement en avance rapide avant la fusion éventuelle de la base. Une divergence arrête le traitement. Les modifications locales passent par le menu de conservation ; les collisions entre worktrees sont signalées sans bloquer les choix de sauvegarde/nettoyage ou d’élimination, qui restent limités au worktree choisi. Si Codex s’est terminé, normalement ou en erreur, dans un atelier vivant, la commande ferme uniquement son superviseur inactif et ouvre une nouvelle fenêtre Codex ; les autres onglets restent disponibles, sans actualisation Git ni activation Docker. Une session Codex encore active reste ouverte. Si elle a été relancée dans un autre terminal, `worktree_reach.sh` et `worktree_switch.sh` affichent ce terminal actuel, indépendamment de l’identifiant de conversation. `--prepare-only` ne relance aucun onglet. `--no-update` évite l’actualisation Git lors d’une ouverture. Sans tâche, la commande affiche le terminal principal existant sans actualisation ni démarrage du runtime.

Lors de l’actualisation par `worktree_reach.sh`, la recherche des collisions porte uniquement sur les autres worktrees modifiés au cours des sept derniers jours, seuil inclus. L’activité correspond aux dates des fichiers et répertoires, de HEAD et de son journal Git ; les liens vers les dossiers partagés ne sont pas suivis et un rafraîchissement de l’index par `git status` ne compte pas comme une modification. Les autres commandes conservent leur contrôle sans limite d’âge.

Si le transcript Codex est absent, illisible, lié à une autre tâche, hors du `CODEX_HOME` actif, incohérent entre ses identifiants, ou sans arrêt normal confirmé par le lanceur isolé, le lancement démarre une nouvelle session qui lit le journal central et le suivi, puis attend les instructions. Un message explique pourquoi la reprise est abandonnée. L’ancien transcript et le journal restent conservés ; il n’est pas nécessaire de lancer manuellement `codex resume`.

Dans un worktree de tâche, chaque lancement Codex recharge les exports de `~/.bashrc` dans un Bash interactif (délai maximal de 15 secondes), sans afficher ni enregistrer les valeurs. Il utilise automatiquement `--no-daemon` pour éviter l’ancien environnement du serveur partagé. Une ancienne conversation de ce serveur repart dans une nouvelle conversation qui lit le même journal et le suivi ; une session isolée arrêtée normalement peut ensuite être reprise. Aucun serveur partagé n’est arrêté. Depuis un autre terminal placé dans le worktree, `doc/tools/relance_codex.sh` suffit ; si Codex y est déjà actif, son terminal est affiché sans doublon.

Le chemin du dépôt et le nom affiché viennent du `.env` des outils : `HOME`, `APPLICATION`, `WT_MAIN_ROOT` et `WT_PROJECT_NAME` (voir [la référence](env/README.md#home-et-application-chemins-et-nom-du-projet)). Les trois premiers onglets ouverts par `zz.sh` portent le titre `${APPLICATION}/master`. Le dernier, `${APPLICATION}/rapport tâches`, lance une nouvelle session Codex avec le prompt personnel indiqué par `WT_REPORT_PROMPT` dans le `.env` des outils : elle génère `doc/rapport_taches.html`, puis demande son ouverture dans Firefox. Le `.env` doit renseigner `WT_REPORT_PROMPT` et ce prompt doit être lisible avant le démarrage ; il est conservé hors du dépôt tools. Le rapport occupe la sixième position si deux onglets étaient déjà ouverts, sinon il est simplement ajouté en dernier. Avec `zz.sh --no-report`, l’onglet rapport est désactivé et son prompt n’est pas requis ; cette option se combine avec `--shell`, `--console` ou `--server`, dans n’importe quel ordre. Ceux des ateliers ouverts par `worktree_reach.sh` portent uniquement le nom de la tâche, sans suffixe de rôle d’onglet.

Lors de l’inventaire Docker, un conteneur peut disparaître entre la liste et son inspection, par exemple si un autre atelier le recrée. Pour une erreur explicite « no such object » ou « no such container », les outils signalent la disparition et relisent l’inventaire complet, avec deux reprises au maximum. Ils ne réutilisent pas la sortie partielle pour décider des ports disponibles. Une erreur persistante ou toute autre erreur Docker reste bloquante ; cette récupération ne supprime aucun conteneur.

Si un démarrage Docker échoue avec `all predefined address pools have been fully subnetted`, les outils nettoient automatiquement les réseaux privés inutilisés des projets d’ateliers, puis retentent le même démarrage une seule fois. Le nettoyage sélectionne les labels Compose du projet d’atelier et de son réseau privé. Docker conserve les réseaux référencés par un conteneur, même arrêté ; les réseaux du principal, les réseaux partagés, les volumes et les images sont préservés. Les autres erreurs et un second échec restent bloquants. Cette récupération couvre aussi les relances du serveur et de la console.

`change_branch.sh <tâche>` rejoint toujours un worktree dédié. Si la branche locale existe sans worktree, la commande lui en rattache un dans le répertoire development voisin ; si elle existe uniquement sur le remote configuré, elle la récupère et crée son suivi local dans ce nouveau worktree. Un worktree existant est réutilisé. Si la branche occupe encore le dépôt principal et que la commande part de ce dépôt, elle revient d’abord sur la branche de référence pour la libérer. Le principal reste sur `master` dans le profil personnel.

La création réutilise le mécanisme de `worktree_open.sh` et la préparation locale habituelle : configuration privée, documents, profils, hooks, journal central et tmp partagé. Elle n’ouvre aucun atelier et ne lance aucun serveur. Une branche introuvable, une destination occupée ou une erreur distante interrompt le parcours sans création depuis la base.

La commande contrôle la propreté Git, actualise ensuite la branche de référence dans le dépôt principal par `git pull --ff-only`, effectue un véritable `cd` dans le terminal appelant puis fusionne cette référence dans la branche de tâche avec `git merge --no-edit`. Les autres worktrees conservent leurs branches et fichiers. Un échec avant le déplacement laisse le terminal dans son dossier initial ; un conflit de fusion le laisse dans le worktree cible pour résolution. Sans argument, la commande revient dans le dépôt principal, sans pull ni fusion. La fonction Bash de `worktree_shell.sh` est nécessaire pour déplacer le terminal.

La commande ne consulte pas les processus locaux ni les conteneurs et ne demande pas de sudo ; elle n’arrête ni ne relance aucun service. Les contrôles de propreté, d’opération Git inachevée, d’atelier géré actif et les verrous restent appliqués. Les fichiers personnels et le tmp partagé sont exclus localement via `info/exclude`, même sur une ancienne branche ; les changements de code suivis ou non suivis restent détectés.

`worktree_open.sh` et `worktree_reach.sh` utilisent la même découverte des branches uniquement distantes et leur suivi local. `open` refuse une branche absente partout ; `reach` peut créer une nouvelle tâche ; `new` refuse toute branche existante. Ces commandes ouvrent l’atelier sans déplacer le terminal appelant. Avec `--no-update`, aucune découverte distante n’est effectuée. Voir le [tableau des commandes](doc/workflow.md#choisir-une-commande-pour-rejoindre-une-branche).

Le rapport automatique des tâches commence par le résultat et l’analyse de **merge_to_master.sh 4** dans une section **Merge to master**, avec une fiche séparée par tâche (titre lié, branche vérifiée, dates et cases Vu/Fait). Pour chaque tâche, les rubriques suivantes ne retiennent que les mails et interventions strictement postérieurs à l’horodatage complet de son dernier commit métier intégré ; les dates absentes restent explicitement incertaines. Vient ensuite **Analyse des mails** : messages ouverts dans Thunderbird ou non lus, hors règles actives de sortie de l’INBOX, regroupés par sujet avec lien vers la tâche et action attendue. Viennent ensuite les cinq prochaines actions, les changements et les catégories de tâches, selon la priorité Scrum. « Mon intervention » affiche uniquement les tâches également citées dans « Depuis le précédent rapport » ; les autres restent dans les effectifs et l’instantané. Après application des critères de sélection, chaque tâche apparaît uniquement dans la première rubrique qui la référence, par ID exact, y compris les mails, les actions et les changements. Les rubriques suivantes omettent ses doublons ; les effectifs et les données complètes restent dans l’instantané. Le titre reprend le nom de la tâche, suivi de sa branche vérifiée entre parenthèses en petits caractères gris si elle est connue. Les résultats d’intégration sont réservés à cette section d’audit, dont les fiches ne réservent aucun ID pour le dédoublonnage des rubriques opérationnelles suivantes. Voir les [règles du rapport](doc/workflow.md#rapport-operationnel-des-taches) et le [réglage obligatoire du prompt avec un exemple court](env/README.md#consignes-personnelles-du-rapport-des-taches).

`desc_git.sh <tâche>` produit le rapport Git dans le dossier de documentation central, même sans worktree rattaché : il lit la branche locale ou, à défaut, sa référence distante déjà connue. Sans argument, `desc_git.sh` décrit le worktree courant. Le rapport commence par les fichiers modifiés, puis détaille les commits dont le sujet commence par le nom exact de la tâche, y compris ceux déjà intégrés dans la branche principale. La commande ne change pas de branche et ne crée pas de worktree.

`is_any_patch.sh [tâche] [done]` liste les sauvegardes de la tâche demandée, ou du worktree courant si aucun nom n’est donné. `done` sélectionne les sauvegardes traitées ; la forme `is_any_patch.sh done` reste disponible. La recherche utilise uniquement `WT_MAIN_ROOT/doc`, commun à toutes les tâches. Une tâche nommée ne nécessite ni branche ni worktree ; aucun n’est créé. La commande n’applique aucune sauvegarde.

Le dossier de documents des worktrees est un lien symbolique vers celui du dépôt principal (`WT_MAIN_ROOT/WT_DOCUMENTS_DIR`). Les écritures de notes et rapports sont donc centralisées. Les anciens dossiers sont sauvegardés dans `worktree-doc-backups/` avant remplacement ; en cas de contenus divergents, la version dont la date de modification est la plus récente est conservée à l’emplacement habituel et les deux versions sont sauvegardées. Des dates identiques ou des types incompatibles bloquent la migration sans écrasement. Les nouvelles sessions Codex autorisent ce dossier central et le journal avec `--add-dir`. Les reprises réutilisent les accès enregistrés dans la session, sans répéter cette option : Codex 0.178/0.179 la refuse lors de la reprise ([bug connu](https://github.com/openai/codex/issues/69148)).

Tous les patchs, archives et fichiers `.done` sont stockés exclusivement dans `WT_MAIN_ROOT/doc`, indépendamment du worktree courant et de `WT_DOCUMENTS_DIR`. La création, les listes, les restaurations et les sauvegardes automatiques d’ouverture/fermeture utilisent ce même emplacement et le même verrou. Une restauration avec `doc/<patch>` depuis un worktree vise ce dossier central ; un chemin absolu extérieur est refusé.

`patch.sh` sans argument propose les sauvegardes en attente du worktree courant et demande confirmation avant restauration. Après `git checkout .`, les fichiers non suivis restants sont acceptés uniquement s’ils sont strictement identiques à la sauvegarde ; toute modification différente ou étrangère bloque la restauration. Sans terminal interactif, aucune restauration automatique.

Les commandes Git, sauvegardes, sessions d’éditeur et d’agent, relances de services et tests sont disponibles via leurs scripts `--help`. La fermeture conserve le worktree, ses fichiers et son journal central. Elle demande confirmation avant d’arrêter une commande active ; aucun arrêt forcé.

Après une mise à jour, recharge `worktree_shell.sh` dans les terminaux ouverts. Les noms de variables internes utilisent le préfixe `WT_` ; les nouveaux ateliers doivent utiliser la même version des scripts que leurs superviseurs.

## Vérification

### Retirer les worktrees inactifs

```bash
worktree_prune --dry-run       # aperçu, seuil de 20 jours
worktree_prune                # suppression après 20 jours sans activité
worktree_prune 30             # seuil personnalisé
```

**Par défaut : `days=20` et `--dry-run` désactivé.** Sans argument, la commande supprime réellement les worktrees éligibles : leur enregistrement Git et leur répertoire physique complet, **sans sauvegarde ni archive**. Les fichiers ignorés locaux sont effacés avec le dossier ; ils ne sont pas conservés dans la branche. Les modifications Git et fichiers non suivis bloquent la suppression. Ajoute `--dry-run` pour afficher seulement les candidats. Les branches, journaux centraux et cibles des liens vers les documents partagés sont conservés.

`worktree_prune.sh` est également disponible. Utilise le PATH des outils ou le chemin `doc/tools/worktree_prune`.

L'activité est estimée par la date de modification la plus récente des fichiers et répertoires locaux (fichiers ignorés compris), de HEAD, de l'index, du reflog du worktree, des journaux centraux `.jsont`/`.jsonl` et des traces de son atelier. Les liens des dossiers partagés ne sont pas suivis. Une simple lecture passée ne laisse pas nécessairement de trace. La date du dernier commit seule ne suffit pas.

Le dépôt principal, le worktree courant, les tâches actives (processus ou conteneurs), verrouillées, modifiées ou impossibles à vérifier sont conservés. Seules les branches de tâches conformes au nommage configuré sont traitées. Aucune sauvegarde n’est créée ; l’âge, l’activité et la stabilité du contenu sont recontrôlés sous verrou avant la suppression. Les branches, les journaux centraux et les documents partagés sont conservés. Aucun fetch, arrêt de processus ou nettoyage global des métadonnées Git. Une vérification de processus protégé peut nécessiter une lecture ciblée avec sudo, comme `worktree_remove.sh`.

Les refus préalables sont affichés comme `CONSERVÉ`. Une suppression qui échoue est signalée par `ÉCHEC` et un code de sortie non nul ; les autres tâches continuent à être examinées.

```bash
python3 -m unittest discover -s tests -v
python3 -m compileall -q .
```

Les tests emploient des dépôts temporaires et simulent Docker et les actions graphiques. Un test ouvre une socket locale pour vérifier la détection d’un port occupé. Le profil générique est testé séparément avec un autre nom de projet, une autre branche principale et d’autres services.

Les outils métier et de base de données, les documents et anciennes copies sont conservés hors de cette boîte à outils, dans le dossier voisin `tools-projet/`. Le générateur des guides personnels se trouve également dans ce dossier.

## Actualiser la documentation locale

L’index canonique est ce README. La référence couvre uniquement les `.sh` actuels. Après une modification de commande ou de variable, actualise le workflow, sa fiche et la référence du .env, puis génère les formats HTML et TXT depuis la racine du projet :

```bash
python3 doc/tools-projet/render_worktree_docs.py --root doc/tools --pages README
python3 doc/tools-projet/render_worktree_docs.py --root doc/tools/env --pages README
python3 doc/tools-projet/render_worktree_docs.py --root doc/tools/doc --pages index installation workflow scripts sync_incwo_db
```
