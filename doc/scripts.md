# Référence des scripts .sh actuels

[Retour au README des outils](../README.md) · [Workflow quotidien](workflow.md) · [Version TXT](scripts.txt)

Inventaire du 27 octobre 2026 : **32 fichiers `.sh`**, dont 30 commandes et 2 fichiers de support Bash. `worktree_prune` est également disponible sans extension. La liste correspond au dossier parent, sans scripts déplacés ni anciennes copies. Les arguments ont été recoupés avec les aides actuelles et les modules appelés.

Les exemples supposent que le dossier des outils est dans le `PATH`. `<tâche>` représente un nom tel que `1234_ma_tache` ; les tickets suivent la forme `t_2345_mon_ticket`. Ne recopie pas les chevrons de la syntaxe dans une commande réelle.

La racine principale, les conventions Git et les services viennent du `.env`. Les noms historiques contenant `master` restent des noms de commandes ; ils utilisent la branche principale configurée. Les patchs, archives et fichiers `.done` restent exclusivement dans WT_MAIN_ROOT/doc.

## Noms de branches acceptés

Les arguments de tâche acceptent `<numéro>_<nom>`, `t_<numéro>_<nom>` et le nom complet d’une branche technique `test/<nom>`, par exemple `test/couverture-e2e`. Voir les [branches techniques de test](workflow.md#branches-techniques-de-test) pour le suivi distant, les fichiers locaux et les options d’ouverture sans actualisation.

## Démarrer la session principale

### zz.sh

```text
doc/tools/zz.sh [--shell | --console | --server] [--no-report]
```

Lanceur personnel de Pascal, anciennement `open_bo.sh`. À appeler depuis le dépôt principal ou via le `PATH` des outils. Rejoint le dépôt physique défini par `WT_MAIN_ROOT` et exige la branche `master`, sans changer de branche. Une session graphique GNOME et les commandes `git`, `python3`, `docker` et `gnome-terminal` sont nécessaires.

Les opérations se succèdent dans cet ordre :

1. Vérifier que tous les ateliers de tâches sont fermés, hors dépôt principal. Un onglet géré encore vivant suffit à bloquer ; les terminaux ouverts manuellement hors des outils ne sont pas détectés. En cas de blocage, afficher les noms, branches et chemins concernés puis quitter avant le pull et toute action Docker. Aucun atelier n’est fermé automatiquement. Utiliser `worktree_status.sh`, puis `worktree_close.sh` depuis le principal pour les fermer.
2. Actualiser `master` avec `git pull --ff-only`. Une divergence ou un échec interrompt le lancement.
3. Exécuter `docker_stop_all.sh` et attendre sa réussite. Depuis `master`, cet arrêt concerne les conteneurs reconnus du projet principal, de la CI et des runtimes worktree ; les services d’autres tâches sont donc concernés.
4. Démarrer les services Docker fondamentaux et le runtime principal.
5. Ouvrir quatre onglets GNOME : **Codex**, **shell Docker**, **Merge** et **Rapport des tâches**. L’onglet Merge lance `merge_to_master.sh`, dont le rôle actuel est d’auditer l’intégration sans effectuer de fusion. La mise à jour interactive éventuelle de Codex ne bloque pas l’ouverture des autres onglets.

Le deuxième onglet ouvre un shell Docker par défaut (`--shell`). `--console` le remplace par la console Rails et `--server` par le serveur. Chaque onglet conserve un Bash interactif après la sortie de sa commande. Les onglets sont ajoutés à la fenêtre GNOME appelante lorsqu’elle est identifiée ; sinon une nouvelle fenêtre est ouverte.

Par défaut, le prompt personnel indiqué par `WT_REPORT_PROMPT` dans le `.env` des outils doit être lisible ; son absence bloque le lancement avant le pull et les actions Docker. Le quatrième onglet, nommé `${APPLICATION}/rapport tâches`, démarre automatiquement une nouvelle session Codex, sans reprise ni bifurcation, qui lit et exécute ce prompt. Celui-ci prévoit la lecture des consignes du projet, la revue Incwo/Git/production, la génération de `doc/rapport_taches.html` et son ouverture dans un nouvel onglet Firefox, sous réserve des autorisations graphiques. Le prompt et le rapport restent hors du dépôt tools. Si deux onglets existaient déjà dans la fenêtre appelante, le rapport sera le sixième ; dans une nouvelle fenêtre, il sera le quatrième. Les trois premiers onglets portent le titre `${APPLICATION}/master`.

Avec `--no-report`, seuls les trois onglets Codex, Docker et Merge sont ouverts : aucune session de rapport ne démarre et le paramètre `WT_REPORT_PROMPT` et son fichier ne sont pas requis. Cette option se combine avec un seul mode `--shell`, `--console` ou `--server`, dans n’importe quel ordre. Sans cette option, le rapport reste automatique.

Le prompt définit le contenu du rapport : résultat et analyse de **merge_to_master.sh 4** dans une section **Merge to master**, avec une fiche séparée par tâche (titre lié, branche vérifiée, dates et cases Vu/Fait) en premier, puis uniquement les mails et interventions postérieurs au dernier commit métier intégré de chaque tâche, avec heure et fuseau (comparaisons impossibles signalées). Vient ensuite **Analyse des mails** (onglets Thunderbird ou non-lus hors filtres, liens vers les tâches et actions attendues), puis cinq actions selon le rang Scrum, changements et catégories de tâches, avec « Tâches en cours mais hors scrum » en dernier. La section « Mon intervention » est limitée aux tâches de cette catégorie également citées dans « Depuis le précédent rapport », sans retirer les autres de la collecte ni de l’instantané. Après application des critères de sélection, chaque tâche apparaît uniquement dans la première rubrique qui la référence, par ID exact, y compris les mails, les actions et les changements. Les rubriques suivantes omettent ses doublons ; les effectifs et les données complètes restent dans l’instantané. Le titre reprend le nom de la tâche, suivi de sa branche vérifiée entre parenthèses en petits caractères gris si elle est connue. Les résultats d’intégration sont réservés à la section d’audit, dont les fiches ne réservent aucun ID pour le dédoublonnage des rubriques opérationnelles suivantes. Pour les tâches hors Scrum, le prompt autorise uniquement la note interne « cette tâche n'est pas dans mon scrum », après lecture complète des notes et sans doublon avec la graphie sans accent. Ces règles sont appliquées par la session Codex, pas par le lanceur Bash. Voir les [règles du rapport opérationnel](workflow.md#rapport-operationnel-des-taches).

Les deux sessions Codex reçoivent l’accès aux dossiers centraux `doc` et `sessions_codex`. L’onglet Codex principal reçoit explicitement l’accès aux dossiers centraux `doc` et `sessions_codex`, ainsi que la consigne de lire `AGENTS.md`, puis `AGENTS-pascal.md`, et de reprendre `sessions_codex/master.jsont`.

```bash
doc/tools/zz.sh
doc/tools/zz.sh --console
doc/tools/zz.sh --server
doc/tools/zz.sh --no-report
doc/tools/zz.sh --console --no-report
doc/tools/zz.sh --no-report --server
doc/tools/zz.sh --help
```

## Rejoindre et gérer les ateliers

### worktree_reach.sh

```text
worktree_reach.sh [tâche] [--no-update] [--prepare-only] [--mode mode]
```

Commande habituelle pour rejoindre une tâche. Crée la branche si elle manque, rattache un worktree si nécessaire, ouvre un atelier fermé ou affiche un atelier vivant. Une création part de la base locale ; une ouverture existante suit l’actualisation habituelle, sauf option ou choix contraire. Un atelier vivant est affiché sans actualisation Git ni activation Docker. Si son onglet Codex est terminé, normalement ou en erreur, ou si son superviseur a disparu, même avec un ancien statut « running », la commande rouvre uniquement Codex dans un nouvel onglet de la fenêtre de cet atelier, retrouvée grâce à un autre onglet vivant ; elle ferme le superviseur inactif encore présent si nécessaire. Si aucune fenêtre ne peut être retrouvée, elle ouvre une nouvelle fenêtre Codex. Les autres onglets restent ouverts, sans actualisation Git ni activation Docker. Cette récupération exige un état d’atelier cohérent et aucun Codex encore vivant pour ce worktree ; un ancien état Codex, s’il existe, doit appartenir à la génération actuelle. Un processus Codex encore vivant ne subit aucune relance. `--prepare-only` ne relance aucun onglet.

Avant de créer un worktree sans branche locale, `worktree_reach.sh` et `worktree_open.sh` vérifient la branche homonyme sur le remote configuré, même si sa référence n’a jamais été récupérée. Si elle existe, ils la récupèrent et créent la branche locale avec son suivi distant, en conservant ses commits. Une panne réseau ou un échec du fetch interrompt l’ouverture. `worktree_new.sh` vérifie également le remote et refuse une branche qui y existe déjà. Sans remote configuré, la création locale habituelle reste disponible avec `reach` et `new`.

Avec `--no-update`, aucune consultation distante ni aucun fetch n’est effectué : une référence distante déjà connue peut être utilisée ; une branche inconnue reste refusée par `open`, tandis que `reach` conserve sa création depuis la base locale. Pour découvrir une branche jamais récupérée, utiliser l’ouverture avec actualisation. La vérification distante est bornée à 30 secondes et la récupération à 120 secondes.

Pour rouvrir un atelier existant fermé, sans `--no-update`, le script récupère d’abord la version distante de la branche de tâche. Il l’intègre uniquement en fast-forward (`--ff-only`, sans commit de fusion), immédiatement si le worktree est propre ou après le choix de conservation s’il contient du travail local. Il utilise son upstream configuré, ou `origin` et le même nom de branche en l’absence de suivi. Une branche locale non publiée reste utilisable ; une erreur réseau ou une divergence entre les commits locaux et distants arrête l’ouverture sans fusion automatique de ces historiques. Le contrôle distant est limité à 60 secondes et le fetch à 120 secondes. Si le choix effectué autorise la fusion de la base, le script récupère également `origin/master`, avance le master local en avance rapide si nécessaire, puis fusionne la base récupérée dans la branche de tâche si elle ne la contient pas déjà. La branche de tâche est avancée avant cette fusion de la base. Un master local divergent provoque également un arrêt. Ces noms suivent les réglages du profil.

Avec --no-update, cette ouverture évite le fetch, la mise à jour du master local et la fusion dans la tâche. Un atelier déjà vivant est affiché ou son onglet Codex en échec ou disparu est rouvert, même sans cette option. Une branche nouvellement créée part de la base locale sans cette actualisation.

Les vérifications de collisions effectuées par cette commande ne retiennent que les autres worktrees modifiés depuis sept jours au maximum, limite incluse. Les dates des fichiers et répertoires, HEAD et son reflog déterminent cette activité. Les liens partagés ne sont pas suivis et la date de l’index Git est exclue. Ce filtre couvre la mise à jour de la base, la fusion, les choix de nettoyage et mergetool ; les contrôles des autres commandes gardent leur portée habituelle.

Si GitHub refuse l’authentification SSH pendant le fetch (Permission denied (publickey)), cette étape échoue avant la mise à jour du master local et la fusion dans la tâche. Pour rejoindre l’atelier sans attendre le rétablissement de l’accès, relancer avec --no-update ; les nouveautés distantes ne seront pas intégrées.

Après activation réussie du serveur, l’URL `http://localhost:3000` du point 5 du fichier `<tâche>_suivi.txt` est remplacée par l’adresse réelle de l’atelier, avec son port et son protocole HTTP/HTTPS. Cette adresse est réajustée lors d’une activation ultérieure si elle change ; les autres lignes du suivi sont conservées. Avec `--prepare-only`, aucun serveur n’est activé et le modèle conserve son adresse jusqu’à l’activation.

Au premier lancement de Codex dans le nouvel atelier, le message initial désigne explicitement `doc/<tâche>_suivi.txt` (ou le dossier documentaire configuré) et demande de le lire, puis d’attendre les instructions de Pascal sans exécuter ses étapes. Un suivi absent doit être signalé. Cette consigne s’applique aussi aux nouvelles sessions forcées et au démarrage automatique sur une nouvelle session si le transcript est absent ou inutilisable. La reprise vérifie le dossier et la tâche, le `CODEX_HOME` actif, le nom du fichier et la cohérence de ses identifiants avec les métadonnées. Un échec de ces contrôles est expliqué puis déclenche une nouvelle session ; le transcript et le journal central restent conservés. Un transcript valide n’est repris qu’après un arrêt normal confirmé par notre lanceur isolé. Sinon, une nouvelle conversation relit le journal central et le suivi, sans essayer de reprendre une conversation encore détenue par un ancien serveur.

Sans tâche, affiche le terminal principal existant. Le dossier du terminal appelant est conservé. L’affichage d’un atelier partiellement ouvert ne crée pas un deuxième atelier complet. L’onglet Codex terminé en erreur ou fermé par accident est récupéré selon les règles ci-dessus ; un état incohérent ou un terminal principal introuvable reste signalé comme une erreur.

```bash
worktree_reach.sh 1234_ma_tache
worktree_reach.sh 1234_ma_tache --no-update
worktree_reach.sh
```

### worktree_prune.sh

La commande `worktree_prune` et son alias `worktree_prune.sh` acceptent les mêmes arguments.

```text
worktree_prune [days=20] [--dry-run]
worktree_prune.sh [days=20] [--dry-run]
```

Arguments et valeurs par défaut :

- `days` : argument positionnel facultatif, **20 jours** par défaut ; entier strictement positif.
- `--dry-run` : option **désactivée par défaut**. Si elle est présente, affiche les candidats sans suppression.
- Sans aucun argument, `worktree_prune` équivaut à `worktree_prune 20` : **suppression réelle sans sauvegarde**, des worktrees éligibles.

La suppression retire à la fois l’enregistrement Git du worktree **et son répertoire physique avec tout son contenu local**. Aucune archive n’est créée. La branche conserve les fichiers committés, mais pas les fichiers ignorés locaux : ceux-ci sont effacés avec le dossier. Les modifications Git et fichiers non suivis bloquent la suppression. Le résultat n’est considéré comme réussi que lorsque le répertoire et l’enregistrement Git ont disparu. Les cibles des liens symboliques vers les documents partagés restent intactes.

Retire les worktrees de tâches sans activité locale depuis le nombre de jours indiqué (entier strictement positif). `--dry-run` affiche les candidats sans suppression. Protège le dépôt principal, le worktree courant, les tâches ouvertes, modifiées, verrouillées et les situations impossibles à vérifier. L'activité correspond au maximum des dates de modification des fichiers locaux, des métadonnées Git propres au worktree, des journaux centraux et des traces d'atelier. Les liens vers les dossiers partagés ne sont pas parcourus. Une lecture passée seule n'est pas toujours détectable.

Utilise la même suppression sans sauvegarde que `worktree_remove.sh`. Recontrôle l’âge, l’activité et la stabilité du contenu sous verrou avant suppression. Conserve les branches, journaux et documents partagés. Les refus sont détaillés ; une suppression en échec donne un code de sortie non nul.

Exemples depuis le dépôt principal ou un worktree de tâche :

```bash
worktree_prune --dry-run      # aperçu avec le seuil par défaut de 20 jours
worktree_prune 30 --dry-run   # aperçu avec un seuil de 30 jours
worktree_prune 30             # retirer les worktrees éligibles sans sauvegarde
```

### worktree_new.sh

```text
worktree_new.sh <tâche> [--prepare-only] [--mode mode]
```

Crée explicitement une nouvelle branche et son worktree depuis la branche principale locale, puis prépare l’atelier. Refuse une branche déjà connue ou une destination occupée. Ne fait pas de fetch. `--prepare-only` prépare sans fenêtre ni activation Docker et conserve le dossier appelant.

### worktree_open.sh

```text
worktree_open.sh <tâche> [--no-update] [--prepare-only] [--mode mode]
```

Ouvre une branche existante, locale ou déjà connue dans les références distantes. Réutilise son worktree ou le rattache si nécessaire. Sans `--no-update`, actualise d’abord la branche de tâche depuis son upstream en fast-forward, puis actualise la base distante, met à jour la base locale en avance rapide et fusionne dans la tâche lorsque le choix effectué le prévoit.

Un travail local déclenche le menu de conservation, sauvegarde/nettoyage, élimination ou annulation. Les choix 2 (patch vérifié puis nettoyage) et 3 (élimination explicite) signalent les mêmes chemins modifiés dans les autres worktrees, sans bloquer le traitement du worktree choisi ni modifier ces autres worktrees. Le choix 2 exige une archive créée et vérifiée avant le nettoyage ; les protections contre une édition pendant le choix ou la sauvegarde restent bloquantes. Après les choix 2 et 3, la branche de tâche est avancée vers sa version distante récupérée, mais `master` n’est pas fusionné. Avec le choix 1, un stash préserve les fichiers et l’index pendant cette avance rapide et l’éventuelle fusion de la base, puis le travail est réappliqué. Un échec laisse le stash disponible et indique comment le récupérer. Les fichiers ignorés sont protégés contre un écrasement par les commits distants. Le patch du choix 2 conserve son commit de base d’origine : si la branche a avancé, sa restauration automatique peut refuser un HEAD différent ; ne pas forcer sa réapplication sans revue. Avec le choix 1, si la branche contient déjà `origin/master` et sa branche distante après récupération, aucune mise de côté ni fusion n’est effectuée : les modifications d’un même chemin dans un autre worktree ne bloquent pas cette ouverture. Si une fusion est nécessaire, les modifications du même chemin dans d’autres worktrees déclenchent un avertissement avec les fichiers et branches concernés, sans bloquer l’actualisation de la base locale, la fusion ou la résolution par mergetool. Les autres worktrees ne sont pas modifiés. Les conflits Git dans le worktree traité restent à résoudre. Un conflit non résolu ou un échec de préparation empêche l’ouverture. `--prepare-only` garde les contrôles et l’éventuelle actualisation, sans fenêtre ni Docker.

### worktree_open_current.sh

```text
worktree_open_current.sh
```

Ouvre l’atelier du worktree de tâche courant. Exige d’être dans ce worktree. N’effectue pas l’actualisation Git de `worktree_open.sh` ; l’ouverture peut proposer les patchs en attente puis activer les services.

### worktree_switch.sh

```text
worktree_switch.sh [tâche]
```

Sans argument, propose un menu numéroté des worktrees dont l’onglet Codex est ouvert, ainsi que le terminal principal s’il est disponible. Saisir un numéro active le terminal correspondant ; Entrée, `0` ou `q` annule. Avec une tâche en argument, affiche directement son onglet d’agent déjà ouvert. Utilise la session GNOME existante, sans créer de fenêtre, modifier Git ou activer Docker.

Pour le principal, recherche un shell dont le dossier physique est la racine principale et préfère le plus ancien. Pour une tâche, retrouve le Codex vivant du worktree : le lanceur actuel est prioritaire sur l’ancien onglet, et une CLI lancée directement depuis le worktree est aussi détectée. Un changement de conversation ou de terminal ne retire pas la tâche du menu.

### worktree_status.sh

```text
worktree_status.sh
```

Affiche les worktrees enregistrés, leurs branches et leurs changements Git suivis ou non suivis. Pour chaque tâche, indique `atelier OUVERT` avec les onglets actifs ou `atelier fermé`, puis donne le nombre total d’ateliers ouverts. Un onglet géré encore vivant suffit, même sans Codex ; les anciens états et PID périmés sont ignorés. Les terminaux ouverts manuellement en dehors des outils ne sont pas comptés. Lecture seule ; ne lance pas de service et ne nettoie rien. Pour les états Docker, utilise `worktree_docker.sh status`.

### worktree_close.sh

```text
worktree_close.sh [tâche]
```

Avec une tâche, ferme uniquement l’atelier nommé. Sans argument depuis un worktree de tâche, ferme cet atelier. Sans argument depuis le dépôt principal, ferme successivement tous les ateliers de worktree ouverts détectés par `worktree_status.sh`, en conservant le terminal et les services du principal. Les ateliers fermés sont ignorés. Vérifie les buffers et commandes actives, propose si nécessaire l’arrêt coopératif de commandes, arrête les services ciblés puis sauvegarde les changements en patch dans WT_MAIN_ROOT/doc avant la fermeture finale.

Pour les terminaux supplémentaires ouverts manuellement dans le worktree, les commandes actives et leurs processus enfants sont également présentés avant une proposition d’arrêt avec confirmation. Un refus les conserve ; une commande qui reste active bloque la fermeture. Aucun arrêt forcé n’est effectué.

Les nouvelles connexions Docker désactivent la transmission des signaux du client au conteneur pour permettre leur fermeture. Pour une ancienne connexion encore active, détache-la avec Ctrl-P puis Ctrl-Q dans son onglet avant de relancer la fermeture ; aucun signal ne lui est envoyé.

Un refus, une commande non arrêtée ou un échec de sauvegarde bloque la suite. Lors d’une fermeture collective, le premier blocage interrompt les fermetures restantes et indique combien ont déjà réussi ; les ateliers déjà fermés le restent. Le worktree, sa branche et son journal central sont conservés. La fonction Bash ramène au principal si le shell reste ouvert ; un terminal supplémentaire de l’atelier peut être fermé.

### worktree_remove.sh

```text
worktree_remove.sh <tâche>
```

À lancer depuis le dépôt principal, hors du dossier à retirer, après décision explicite de suppression. Vérifie l’identité du worktree, l’absence d’activité, les changements Git et la stabilité du contenu. Supprime ensuite l’enregistrement Git et le répertoire physique avec son contenu, **sans sauvegarde ni archive**. Les fichiers ignorés locaux sont effacés ; la branche conserve seulement les fichiers committés. Les cibles des liens symboliques vers les dossiers partagés sont conservées.

Conserve la branche et le journal central. Ne supprime aucune branche distante. Refuse une cible ambiguë, verrouillée, active ou un worktree contenant des modifications Git ou des fichiers non suivis. Un retrait partiel ou un problème de permissions peut nécessiter une intervention privilégiée ciblée. Un dossier déjà désenregistré n’est traité que si son ancien marqueur Git permet de l’identifier ; son contenu résiduel est alors effacé sans sauvegarde.

`<tâche>` est obligatoire : aucune tâche n’est sélectionnée par défaut. Il n’y a pas d’option `--dry-run` pour cette commande ; l’exécution supprime réellement le dossier ciblé. Pour fermer l’atelier tout en conservant le dossier, utilise `worktree_close.sh <tâche>`. `worktree_prune` applique la même suppression aux worktrees éligibles selon leur ancienneté.

### change_branch.sh

```text
change_branch.sh [tâche]
```

`change_branch.sh <tâche>` rejoint toujours un worktree dédié. Si la branche locale existe sans worktree, la commande lui en rattache un dans le répertoire development voisin ; si elle existe uniquement sur le remote configuré, elle la récupère et crée son suivi local dans ce nouveau worktree. Un worktree existant est réutilisé. Si la branche occupe encore le dépôt principal et que la commande part de ce dépôt, elle revient d’abord sur la branche de référence pour la libérer. Le principal reste sur `master` dans le profil personnel.

La création réutilise le mécanisme de `worktree_open.sh` et la préparation locale habituelle : configuration privée, documents, profils, hooks, journal central et tmp partagé. Elle n’ouvre aucun atelier et ne lance aucun serveur. Une branche introuvable, une destination occupée ou une erreur distante interrompt le parcours sans création depuis la base.

La commande contrôle la propreté Git, actualise ensuite la branche de référence dans le dépôt principal par `git pull --ff-only`, effectue un véritable `cd` dans le terminal appelant puis fusionne cette référence dans la branche de tâche avec `git merge --no-edit`. Les autres worktrees conservent leurs branches et fichiers. Un échec avant le déplacement laisse le terminal dans son dossier initial ; un conflit de fusion le laisse dans le worktree cible pour résolution. Sans argument, la commande revient dans le dépôt principal, sans pull ni fusion. La fonction Bash de `worktree_shell.sh` est nécessaire pour déplacer le terminal.

La commande ne consulte pas les processus locaux ni les conteneurs et ne demande pas de sudo ; elle n’arrête ni ne relance aucun service. Les contrôles de propreté, d’opération Git inachevée, d’atelier géré actif et les verrous restent appliqués. Les fichiers personnels et le tmp partagé sont exclus localement via `info/exclude`, même sur une ancienne branche ; les changements de code suivis ou non suivis restent détectés.

### patch.sh

```text
patch.sh
patch.sh make [--include chemin]
patch.sh <tâche> [--include chemin]
patch.sh list
patch.sh restore doc/<patch> [--yes]
```

Sans argument, propose les sauvegardes en attente de la tâche courante et demande confirmation avant restauration. Les archives `.wtpatch.zip` d’une autre branche ou d’un autre commit de base sont signalées et conservées, sans proposition de restauration automatique. Ce filtre s’applique aussi à l’ouverture d’un atelier après actualisation : un ancien patch ne bloque pas l’ouverture. Sans terminal interactif, affiche les propositions sans les appliquer. L’absence de sauvegarde est signalée.

`make` sauvegarde le worktree courant. Un nom de tâche sauvegarde son worktree existant depuis un autre dossier du projet. Les archives sont uniques, vérifiées et stockées dans WT_MAIN_ROOT/doc. Elles comprennent l’index, les changements suivis, suppressions, binaires et fichiers nouveaux non ignorés. `--include` ajoute explicitement un chemin local normalement exclu ; à réserver aux fichiers que tu souhaites réellement sauvegarder.

`list` affiche les sauvegardes en attente de la tâche courante. `restore` vérifie l’archive, la branche, le commit de base, les collisions et l’état local. Les fichiers non suivis déjà présents sont compatibles seulement s’ils correspondent strictement au manifeste. Un autre changement bloque la restauration. La vérification est répétée sous verrou.

Après restauration vérifiée, le fichier est renommé `.done` dans le dossier central. `doc/<patch>` est résolu vers ce dossier, même depuis un worktree ; un chemin absolu extérieur est refusé. Aucun merge automatique. `--yes` exige une archive désignée avec `restore` ; il ne s’applique pas à la forme sans argument.

```bash
patch.sh make
patch.sh
patch.sh restore doc/NOM_DU_PATCH.wtpatch.zip
```

### is_any_patch.sh

```text
is_any_patch.sh [tâche] [done]
```

Liste les sauvegardes de la tâche nommée dans WT_MAIN_ROOT/doc. Aucune branche ni aucun worktree n’est nécessaire pour une tâche explicite. Sans tâche, utilise le worktree courant. Sans `done`, liste les sauvegardes en attente ; avec `done`, liste celles déjà traitées. La forme historique `is_any_patch.sh done` reste valide.

Aucun patch appliqué, déplacé ou renommé. Une liste vide signifie qu’aucune sauvegarde de cet état n’a été trouvée.

```bash
is_any_patch.sh 1234_ma_tache
is_any_patch.sh 1234_ma_tache done
is_any_patch.sh done
```

### desc_git.sh

```text
desc_git.sh [tâche]
```

Décrit la tâche nommée avec ou sans worktree ; sans argument, utilise le worktree courant. Sans worktree, lit la branche locale ou, à défaut, sa référence distante déjà connue, sans créer de branche ni de worktree. Une branche inconnue ou un worktree existant verrouillé reste refusé. Écrit `<tâche>_git.txt` dans le dossier de documentation central `WT_MAIN_ROOT/WT_DOCUMENTS_DIR`, y compris depuis un worktree.

Le rapport commence par les fichiers modifiés, triés et dédoublonnés, puis détaille les commits accessibles depuis HEAD dont le sujet commence par le nom exact de tâche suivi d’un espace, de deux-points ou de la fin du sujet. Il inclut les commits déjà intégrés dans la branche principale, les suppressions et les anciens/nouveaux chemins de renommage. Les fusions utilisent les différences combinées pour limiter les fichiers importés.

Ne remplace pas les notes de la tâche. Ne décrit pas les modifications locales non committées. Aucun checkout, fetch ou merge.

### worktree_check_conflicts.sh

```text
worktree_check_conflicts.sh [chemins...] [--against référence]
```

Cherche les modifications des mêmes chemins dans les autres worktrees, en tenant compte de l’index, des changements non indexés et des fichiers non suivis. Sans chemin, examine les fichiers actuellement changés.

`--against` ajoute une simulation Git de fusion avec la référence indiquée, sans appliquer le résultat aux fichiers ni changer de branche. Peut créer des objets internes de simulation dans Git. Un code de sortie non nul peut signaler une collision ou un conflit simulé. L’absence de collision locale ne garantit pas une future fusion sans conflit.

## Services et tests

### sync_incwo_db.sh

```bash
sync_incwo_db.sh
sync_incwo_db.sh --apply
```

Sans argument, compare la structure de `facile_building` avec les métadonnées Incwo sans modifier la structure. Avant les dumps finaux, tente de préparer les mots de passe des deux comptes locaux avec `PASSWORD` du fichier privé `doc/tools/.env`, selon la procédure Rails documentée. Un échec de cette étape est signalé dans le rapport et ne bloque pas les dumps. Après toute exécution réussie, crée les dumps complets et de structure dans `doc/`, même lorsqu'aucun changement n'est nécessaire. Les noms existants sont conservés ; les nouveaux dumps reçoivent alors un suffixe horaire.

Les rapports du jour sont `doc/rapport_sync_db_AAAA-MM-JJ.sql` et `doc/rapport_sync_db_AAAA-MM-JJ.md`. Le résumé indique les changements, les écarts laissés manuels, les vérifications encore à faire et les chemins des sauvegardes. Les preuves et une copie de chaque rapport sont archivées par exécution.

`--apply` exige une collecte fraîche, une sauvegarde et un essai sur un MySQL isolé avant toute application. Le script vérifie les valeurs préexistantes et les définitions SQL. Les conversions numériques, temporelles ou d'identifiants et les tables sans définition fiable restent manuelles. Un compteur de changements automatiques à zéro ne prouve pas une structure identique à la production.

Prérequis d'application : Python 3.11+, Docker, MySQL 8.0 et tables InnoDB. Une application suspend temporairement les clients applicatifs du profil et active la lecture seule du serveur local ; l'état et les services sont restaurés après traitement.

Voir [le guide complet de synchronisation](sync_incwo_db.md) pour les options, les contrôles, les sauvegardes, la reprise après erreur et les tests. Cette commande ne lance aucune opération Git.

### worktree_lance_master.sh

```text
worktree_lance_master.sh [--mode mode]
```

Depuis le terminal GNOME du dépôt principal sur la branche principale configurée, active ses services et ajoute les onglets de console et de serveur dans cette même fenêtre. Le dossier appelant reste disponible. Les libellés et services viennent du profil.

Sans mode explicite, conserve le mode existant, sinon utilise le mode prévu par l’implémentation. Chaque appel ouvre de nouveaux onglets. Ctrl-P puis Ctrl-Q détache un service sans l’arrêter.

### worktree_docker.sh

```text
worktree_docker.sh <action> [--worktree chemin] [--mode mode] [--infrastructure]
```

Actions actuelles :

- `status` : afficher les états et montages des runtimes ; l’URL n’est affichée que pour un runtime actif.
- `activate` : configurer et démarrer le runtime ciblé, avec ses montages, ports et volumes propres.
- `stop` : arrêter ses services ; `--infrastructure` demande aussi l’arrêt des services communs et est refusé si un autre worktree les utilise.
- `console` : attacher la console de la cible.
- `attach` : attacher le serveur du mode actif.
- `shell` : ouvrir un shell applicatif dans un conteneur temporaire du runtime.
- `logs` : suivre les logs du serveur.
- `restart` : redémarrer le service serveur ciblé.

Sans `--worktree`, utilise le contexte courant. Les actions interactives exigent un runtime actif. L’infrastructure commune et les ports sont pilotés par le `.env` ; changer les paramètres d’identité de conteneurs existants demande une migration comprise.

```bash
worktree_docker.sh status
worktree_docker.sh activate --mode http
worktree_docker.sh logs
```

### relance_serveur.sh

```text
relance_serveur.sh [tâche] [--mode mode]
```

Remet en service le serveur courant ou celui d’une tâche existante, après vérification de l’infrastructure. Réutilise l’onglet géré lorsqu’il est disponible ; sinon, attache le service dans le terminal appelant. Ne redémarre pas les autres ateliers.

### relance_console.sh

```text
relance_console.sh [tâche] [--mode mode]
```

Même ciblage que la relance serveur, pour le rôle console. Réutilise l’onglet géré ou attache dans le terminal appelant. La console et son service sont ceux configurés pour le projet.

### relance_docker.sh

```text
relance_docker.sh [tâche] [--mode mode]
```

Dans le code actuel, suit le même chemin de relance que `relance_serveur.sh`. Ce nom ne signifie pas un redémarrage du démon Docker ni un arrêt global des conteneurs.

### docker_stop_all.sh

```text
docker_stop_all.sh [--infrastructure]
```

Le périmètre dépend du contexte. Depuis une tâche, arrête son runtime ; l’arrêt de l’infrastructure commune reste soumis aux protections des autres worktrees.

Sur la branche principale, arrête les conteneurs reconnus du projet principal, de la CI et des runtimes worktree, puis marque leurs états arrêtés. C’est une action globale sur le projet : les services des autres tâches sont concernés. Ne ferme pas leurs fenêtres ni leurs fichiers.

### worktree_test.sh

```text
worktree_test.sh <arguments du runner>
```

Exige un worktree de tâche. Lance la commande CI configurée avec le code de cette tâche, ses montages et un cache séparé. Les exécutions sont sérialisées par un verrou commun.

L’implémentation actuelle accepte `--db-setup` et `--no-db-setup`, ajoute la seconde option si aucune n’est fournie, refuse leur combinaison et contrôle l’empreinte du schéma de test. `--db-setup` peut réinitialiser la base de test : utilise-le explicitement pour cette intention. Les scopes et chemins valides dépendent du runner configuré.

```bash
worktree_test.sh file chemin/du_test --no-db-setup
```

## Git et sessions

### pull.sh

```text
pull.sh
```

Exécute uniquement `git pull --ff-only` dans le dossier courant. Ne sélectionne ni branche ni dépôt à ta place. Refuse les arguments supplémentaires ; `--help` affiche l’usage.

### commit.sh

```text
commit.sh <message> [--no-verify]
```

À lancer sur une branche de tâche, dans son worktree dédié ou dans le dépôt principal après un simple `change_branch.sh`, après préparation explicite de l’index. Le commit sur la branche principale reste refusé. Vérifie les conflits, les fichiers personnels et les erreurs de diff, puis crée le commit avec le préfixe automatique `<nom de tâche> :`.

Les messages ordinaires suivent Conventional Commits, par exemple `fix: corriger le comportement`. Ne fournis pas le nom de tâche. Les messages spéciaux définis dans `WT_SPECIAL_COMMITS` peuvent ajouter leurs fichiers configurés avant le commit ; les protections des fichiers personnels restent vérifiées ensuite. `--no-verify` désactive les hooks Git uniquement sur choix explicite.

```bash
commit.sh 'fix: corriger le comportement'
```

### push.sh

```text
push.sh [destination] [--force-with-lease]
```

Pousse la branche de tâche courante, dans son worktree dédié ou dans le dépôt principal après `change_branch.sh`, vers la destination configurée, par défaut le remote principal. Depuis le dépôt principal sur master, la destination development (alias develop ou developpement) autorise aussi master vers le remote de dev-b, en conservant le nom de branche master. Le push de master vers origin reste interdit. Une destination peut prévoir une commande préalable, définie dans le `.env`.

Pour dev-b, la commande préalable `knock` doit être disponible dans le `PATH`. Sous Debian, installe-la avec `sudo apt-get install --no-install-recommends knockd`, puis relance `push.sh develop` (ou `push.sh development`). Une erreur `No such file or directory: 'knock'` interrompt la commande avant le push. Voir les [prérequis](installation.md).

`--force-with-lease` est limité aux remotes explicitement autorisés ; le SHA distant attendu est relu avant le push. Le script ne fait pas de commit ni de fusion.

### merge_to_master.sh

```text
merge_to_master.sh [jours] [auteur] [cible] [--fetch | --no-fetch]
```

Audit des commits de l’auteur durant la période, sept jours par défaut, et de leur intégration dans la cible principale. Sans auteur, utilise l’e-mail Git configuré. Signale aussi les commits des branches locales absents des références distantes connues.

Actualise les références par fetch et prune par défaut. `--no-fetch` évite cet accès et utilise les références locales. Malgré son nom, ne réalise aucune fusion, aucun push ni déploiement.

Le bloc « Commits des branches locales absents des références origin connues » recherche les commits de chaque branche locale qui ne sont accessibles depuis aucune référence connue du remote configuré (`origin` par défaut). Ce contrôle inclut les commits de fusion et s’applique sans filtre de période ni d’auteur, contrairement à la première partie de l’audit. Avec `--no-fetch`, son résultat dépend de la dernière actualisation des références.

Par exemple, une fusion de master dans une branche de tâche, commitée localement mais jamais poussée, apparaît dans ce bloc. Ce signal indique un commit resté local ; il ne suffit pas à conclure qu’une fonctionnalité manque dans master ou en production. Pour publier ce commit, exécute `doc/tools/push.sh` depuis le worktree de la branche concernée, après vérification de son état. Une fois le push réussi et les références actualisées, le commit disparaît de ce bloc.

Pour le [rapport opérationnel des tâches](workflow.md#rapport-operationnel-des-taches), utiliser une cible explicite et `--no-fetch`, par exemple depuis le worktree du projet :

```bash
doc/tools/merge_to_master.sh 4 pascal master --no-fetch
```

Une ligne `INTÉGRÉ <sha> <horodatage> <message>` prouve l’ascendance du commit dans la cible. L’horodatage d’auteur est au format ISO 8601 avec heure, secondes et fuseau, par exemple `2026-12-18T09:30:45+01:00`, dans les lignes INTÉGRÉ, À INTÉGRER et le bloc des commits locaux. Il correspond au commit, pas au moment de la fusion.

Le rapport commence par la section **Merge to master** : une synthèse courte de cet audit sur quatre jours, puis une fiche séparée par tâche regroupant ses lignes, son résultat et ses limites. Les seuls tests et les marqueurs de mise en production sont distingués des changements métier. Ces fiches ne réservent aucun ID pour le dédoublonnage des rubriques opérationnelles suivantes. Pour chaque tâche, la suite ne retient que les mails et interventions strictement postérieurs au plus récent horodatage de ses commits métier intégrés. Les éléments antérieurs ou égaux restent dans l’instantané exhaustif, sans déclencher d’affichage ou d’action. Sans borne ou heure comparable, conserver l’élément avec la limite explicite, sans inventer de date. La présence sur dev ou en production fait l’objet d’un contrôle distinct ; cet audit Git ne l’effectue pas.

### merge_to_dev.sh

```text
merge_to_dev.sh [jours] [auteur] [cible] [--fetch | --no-fetch]
```

Même audit que `merge_to_master.sh`, avec une cible de développement explicite ou choisie parmi les références définies dans `WT_AUDIT_TARGETS`. Si aucune cible n’est trouvée, demande une référence explicite. Ne fusionne rien.

### relance_codex.sh

```text
relance_codex.sh [--new-session] [-- arguments de l’agent]
```

Prépare le contexte personnel du worktree courant et lance Codex dans le terminal appelant. Recharge les exports de `~/.bashrc` (délai maximal de 15 secondes) et ajoute automatiquement `--no-daemon`. La session associée est reprise si le transcript est valide et si son arrêt normal par le lanceur isolé est confirmé ; sinon, une nouvelle conversation relit le même journal et le suivi. `--new-session` démarre une nouvelle session. Les journaux restent dans le dossier central configuré ; les transcriptions natives ne sont pas réécrites.

Le processus et son terminal sont enregistrés pour ce worktree, sans jeton ni contenu d’environnement. `worktree_reach.sh`, `worktree_switch.sh` et `worktree_status.sh` reconnaissent cette relance même après un changement de conversation. Un Codex déjà vivant est affiché plutôt que dupliqué. Les lancements concurrents sont refusés. Aucun serveur partagé n’est arrêté.

Le dossier de travail est fixé au worktree : les options d’agent qui changeraient ce dossier sont refusées. Un lien cassé, un transcript absent ou illisible, une autre tâche, un autre `CODEX_HOME` ou des identifiants incohérents déclenchent une nouvelle session, avec un message explicatif. Celle-ci lit le journal central et le suivi, puis attend les instructions ; les anciens fichiers restent conservés.

### vim_session.sh

```text
vim_session.sh [doc]
```

Sans argument, ouvre la session d’éditeur de développement existante. Avec `doc`, ouvre la session de documentation ; à défaut de session mais avec des notes, ouvre directement celles de la tâche. Si rien n’est disponible, le signale.

Cette ouverture autonome n’est pas un onglet supervisé par la fermeture de l’atelier. Dans un atelier, l’onglet documentation utilise les mêmes sessions et les contrôles de fermeture des buffers ; l’onglet Bash reste un Bash.

### put_branch_in_idea.sh

```text
put_branch_in_idea.sh
```

Écrit le nom de la branche courante dans le fichier marqueur configuré, `.idea` par défaut. Refuse d’écraser un répertoire IDE existant. Ne change pas de branche et ne configure pas l’IDE.

## Fichiers de support Bash

### worktree_shell.sh

```bash
source /chemin/vers/tools/worktree_shell.sh
```

Définit les fonctions `worktree_reach.sh`, `worktree_open.sh`, `worktree_new.sh`, `worktree_close.sh` et `change_branch.sh` dans le terminal appelant.

Les fonctions d’ouverture conservent le dossier de départ. `change_branch.sh` permet le vrai déplacement du shell dans la tâche. La fonction de fermeture revient au principal lorsque le shell est conservé. Recharge ce fichier après une modification de ces fonctions ; ce n’est pas une commande à exécuter pour ouvrir un atelier.

### worktree_bashrc.sh

Fichier chargé automatiquement par les shells des onglets gérés. Charge la configuration Bash personnelle et installe le mécanisme de fermeture coopérative. Un shell contenant des jobs actifs ou suspendus ne se ferme pas automatiquement.

Lit les variables de fermeture `WT_*` et, si nécessaire, les préfixes historiques autorisés dans la configuration. Ne le lance pas directement pour rejoindre une tâche ; utilise les commandes d’ouverture ou le fichier de fonctions.
