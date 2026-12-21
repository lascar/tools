#!/usr/bin/env python3
"""Préparation et fusion pour la fonction Bash change_branch.sh."""
import argparse
import contextlib
from pathlib import Path
import subprocess
import sys

from _wt_common import MAIN, STATE, ToolError, context, git, key, locked, read_json, run, task_branch, value, worktrees, BASE_BRANCH, ensure_personal_excludes
import _wt_atelier as atelier
import _wt_docker as runtime
import _wt_sessions as sessions


def target_for(task):
    branch = task_branch(task)
    rows = [row for row in worktrees() if row.get('branch') == 'refs/heads/' + branch]
    if len(rows) != 1:
        raise ToolError('Aucun worktree unique pour %s. Rattache d’abord cette branche à un worktree.' % branch)
    row = rows[0]
    if 'locked' in row or 'prunable' in row:
        raise ToolError('Worktree verrouillé ou indisponible.')
    root = Path(row['worktree'])
    if root == MAIN or context(root, task=True)[1] != branch:
        raise ToolError('La branche ne correspond pas au worktree de tâche attendu.')
    return root, branch


def select(task):
    """Reutiliser ou rattacher un worktree sans placer la tache dans le principal."""
    source = context()[0]
    branch = task_branch(task)
    rows = [row for row in worktrees() if row.get('branch') == 'refs/heads/' + branch]
    if rows and Path(rows[0]['worktree']) != MAIN:
        target_for(task)
        return
    with guarded(MAIN):
        for path in sorted(set((source, MAIN))):
            clean(path)
        if context(MAIN)[1] != BASE_BRANCH:
            if source != MAIN:
                raise ToolError(f'Le dépôt principal doit déjà être sur {BASE_BRANCH}.')
            # Liberer une branche ouverte dans le principal avant de la rattacher.
            run(['git', '-C', MAIN, 'checkout', BASE_BRANCH], stdout=sys.stderr)
        # Reutiliser la creation standard (branche locale ou uniquement distante).
        # stdout reste reserve au chemin de la phase prepare pour la fonction Bash.
        from worktree_tools import ensure_worktree
        with contextlib.redirect_stdout(sys.stderr):
            root = ensure_worktree(task, git_stdout=sys.stderr)
            sessions.prepare(root, new=False)


def clean(root):
    ensure_personal_excludes(root)
    changes = git(root, 'status', '--porcelain', '--untracked-files=all').stdout
    if changes:
        raise ToolError('Changements non committés dans %s :\n%s' % (root, changes))
    # Certaines opérations (rebase, cherry-pick vide) laissent un index propre.
    for marker in ('MERGE_HEAD', 'CHERRY_PICK_HEAD', 'REVERT_HEAD', 'rebase-merge', 'rebase-apply', 'sequencer', 'BISECT_LOG'):
        if Path(value(root, 'rev-parse', '--path-format=absolute', '--git-path', marker)).exists():
            raise ToolError('Opération Git en cours dans %s : %s.' % (root, marker))


def idle(root):
    for role, title in atelier.ROLES:
        record = read_json(atelier.directory(root) / (role + '.json'), {})
        if atelier.alive(record) or atelier.alive(record, 'child_'):
            raise ToolError('Atelier actif dans %s : %s. Ferme-le avant de continuer.' % (root, title))
    if runtime.read_state(root).get('status') == 'activating':
        raise ToolError('Démarrage Docker en cours dans %s.' % root)


@contextlib.contextmanager
def guarded(root):
    # Même ordre que l’ouverture d’atelier : atelier puis runtime.
    with locked(atelier.directory(root) / 'atelier.lock'), locked(STATE / 'runtime.lock'):
        yield


def prepare(task):
    source = context()[0]
    root, branch = target_for(task)
    with guarded(root):
        if context(MAIN)[1] != BASE_BRANCH:
            raise ToolError(f'Le dépôt principal doit déjà être sur {BASE_BRANCH} ; aucun changement de branche automatique.')
        for path in set((source, MAIN, root)):
            clean(path)
        idle(root)
        # stdout est réservé au chemin pour la fonction shell, pas aux sorties Git.
        run(['git', '-C', MAIN, 'pull', '--ff-only'], stdout=sys.stderr, timeout=120)
        if target_for(task) != (root, branch):
            raise ToolError('Le worktree a changé pendant le pull.')
        clean(root)
        idle(root)
    print(root)


def merge(task):
    root, branch = target_for(task)
    if Path.cwd().resolve() != root:
        raise ToolError('La fusion doit être lancée depuis la racine du worktree cible.')
    with guarded(root):
        if context(MAIN)[1] != BASE_BRANCH:
            raise ToolError(f'Le dépôt principal n’est plus sur {BASE_BRANCH} ; fusion refusée.')
        clean(MAIN)
        clean(root)
        idle(root)
        print(f'Fusion de {BASE_BRANCH} dans %s (%s).' % (branch, root), flush=True)
        result = run(['git', '-C', root, 'merge', '--no-edit', BASE_BRANCH], check=False)
        if result.returncode:
            raise ToolError('Fusion interrompue dans %s. Consulte git status ; aucun conflit résolu automatiquement.' % root)


def home():
    # Un checkout local peut avoir placé une tâche dans le dépôt principal.
    if context(MAIN)[1] != BASE_BRANCH:
        with locked(STATE / 'worktree-create.lock'):
            run(['git', '-C', MAIN, 'checkout', BASE_BRANCH], stdout=sys.stderr)
    print(MAIN)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=('select', 'prepare', 'merge', 'home'))
    parser.add_argument('task', nargs='?')
    args = parser.parse_args()
    if args.phase != 'home' and not args.task:
        parser.error('la tâche est obligatoire pour select, prepare et merge')
    if args.phase == 'home' and args.task:
        parser.error('home ne prend pas de tâche')
    try:
        if args.phase == 'home':
            home()
        else:
            {'select': select, 'prepare': prepare, 'merge': merge}[args.phase](args.task)
    except (ToolError, OSError, subprocess.TimeoutExpired, ValueError) as error:
        print('ERREUR : %s' % error, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
