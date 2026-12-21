"""Vrais dépôts Git temporaires ; aucun serveur ni dépôt réel modifié."""
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import change_branch as cb
import _wt_common as common
import _wt_atelier as atelier
import worktree_tools as cli
import _wt_sessions as sessions
import _wt_docker as runtime


class ChangeBranchTests(unittest.TestCase):
    def git(self, root, *args):
        return subprocess.check_output(['git', '-C', str(root), *args], text=True, stderr=subprocess.PIPE).strip()

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='change-branch-')
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.main = base / 'main'
        self.remote = base / 'remote'
        self.root = base / 'task with spaces'
        self.task = '1234_réglage'
        self.branch = 'feature/' + self.task
        subprocess.run(['git', 'init', '-q', '--initial-branch=master', self.main], check=True)
        self.git(self.main, 'config', 'user.name', 'Fixture')
        self.git(self.main, 'config', 'user.email', 'fixture@example.invalid')
        self.git(self.main, 'config', 'core.hooksPath', '/dev/null')
        (self.main / '.git/info/exclude').write_text('doc/\n')
        (self.main / 'tracked.txt').write_text('base\n')
        self.git(self.main, 'add', '-f', 'tracked.txt')
        self.git(self.main, 'commit', '-qm', 'base')
        subprocess.run(['git', 'clone', '-q', '--bare', self.main, self.remote], check=True)
        self.git(self.main, 'remote', 'add', 'origin', str(self.remote))
        self.git(self.main, 'fetch', '-q', 'origin')
        self.git(self.main, 'branch', '--set-upstream-to=origin/master', 'master')
        self.git(self.main, 'worktree', 'add', '-q', '-b', self.branch, str(self.root))
        state = self.main / 'doc/docker-worktrees'
        for module in (cb, common, atelier, runtime, cli, sessions):
            for attr, val in (('MAIN', self.main), ('STATE', state)):
                p = patch.object(module, attr, val)
                p.start()
                self.addCleanup(p.stop)
        self.old_cwd = Path.cwd()
        os.chdir(self.main)
        self.addCleanup(os.chdir, self.old_cwd)
        self.docker = patch.object(runtime, 'docker', return_value=subprocess.CompletedProcess([], 0, stdout=''))
        self.docker.start()
        self.addCleanup(self.docker.stop)

    def upstream(self, text='remote\n'):
        clone = Path(self.temp.name) / 'upstream'
        subprocess.run(['git', 'clone', '-q', self.remote, clone], check=True)
        self.git(clone, 'config', 'user.name', 'Fixture')
        self.git(clone, 'config', 'user.email', 'fixture@example.invalid')
        (clone / 'tracked.txt').write_text(text)
        self.git(clone, 'add', 'tracked.txt')
        self.git(clone, 'commit', '-qm', 'upstream')
        self.git(clone, 'push', '-q', 'origin', 'master')
        return self.git(clone, 'rev-parse', 'HEAD')

    def prepare(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            cb.prepare(self.task)
        self.assertEqual(output.getvalue().strip(), str(self.root))

    def test_pull_then_merge_and_preserve_branches(self):
        head = self.upstream()
        self.prepare()
        self.assertEqual(self.git(self.main, 'rev-parse', 'HEAD'), head)
        self.assertNotEqual(self.git(self.root, 'rev-parse', 'HEAD'), head)
        os.chdir(self.root)
        cb.merge(self.task)
        self.assertEqual(self.git(self.root, 'rev-parse', 'HEAD'), head)
        self.assertEqual(self.git(self.main, 'branch', '--show-current'), 'master')
        self.assertEqual(self.git(self.root, 'branch', '--show-current'), self.branch)


    def test_personal_excludes_do_not_hide_code_or_tracked_changes(self):
        path = self.main / 'AGENTS-pascal.md'
        path.write_text('tracked profile\n')
        self.git(self.main, 'add', '-f', path.name)
        self.git(self.main, 'commit', '-qm', 'track fixture profile')
        path.write_text('modified profile\n')
        with self.assertRaisesRegex(common.ToolError, 'AGENTS-pascal'):
            cb.clean(self.main)
        self.git(self.main, 'restore', path.name)
        (self.main / 'new_code.rb').write_text('code\n')
        with self.assertRaisesRegex(common.ToolError, 'new_code.rb'):
            cb.clean(self.main)

    def test_dirty_target_refused_before_pull(self):
        for kind in ('unstaged', 'staged', 'untracked'):
            with self.subTest(kind=kind), patch.object(cb, 'run') as run:
                path = self.root / ('new.txt' if kind == 'untracked' else 'tracked.txt')
                path.write_text('local\n')
                if kind == 'staged':
                    self.git(self.root, 'add', 'tracked.txt')
                with self.assertRaisesRegex(common.ToolError, 'non committés'):
                    cb.prepare(self.task)
                run.assert_not_called()
                if kind == 'untracked':
                    path.unlink()
                else:
                    self.git(self.root, 'restore', '--source=HEAD', '--staged', '--worktree', 'tracked.txt')

    def test_dirty_master_refused_before_pull(self):
        (self.main / 'new.txt').write_text('local\n')
        with patch.object(cb, 'run') as run, self.assertRaisesRegex(common.ToolError, 'non committés'):
            cb.prepare(self.task)
        run.assert_not_called()





    def test_live_atelier_refused(self):
        with patch.object(atelier, 'alive', return_value=True), patch.object(cb, 'run') as run:
            with self.assertRaisesRegex(common.ToolError, 'Atelier actif'):
                cb.prepare(self.task)
            run.assert_not_called()



    def test_active_local_process_does_not_block_pull_merge_or_trigger_sudo(self):
        head = self.upstream()
        child = subprocess.Popen(['sleep', '30'], cwd=self.root)
        try:
            with patch('subprocess.run', wraps=subprocess.run) as run:
                self.prepare()
                os.chdir(self.root)
                cb.merge(self.task)
            self.assertEqual(self.git(self.root, 'rev-parse', 'HEAD'), head)
            self.assertIsNone(child.poll())
            self.assertFalse(any(call.args[0][0] == 'sudo' for call in run.call_args_list))
        finally:
            child.terminate()
            child.wait(timeout=5)


    def test_git_operation_refused_with_clean_index(self):
        marker = Path(self.git(self.root, 'rev-parse', '--path-format=absolute', '--git-path', 'CHERRY_PICK_HEAD'))
        marker.write_text(self.git(self.root, 'rev-parse', 'HEAD'))
        with patch.object(cb, 'run') as run, self.assertRaisesRegex(common.ToolError, 'Opération Git'):
            cb.prepare(self.task)
        run.assert_not_called()

    def test_dirty_during_pull_blocks_merge(self):
        def mutate(*args, **kwargs):
            (self.root / 'tracked.txt').write_text('new local work\n')
        with patch.object(cb, 'run', side_effect=mutate), self.assertRaisesRegex(common.ToolError, 'non committés'):
            cb.prepare(self.task)
        self.assertEqual((self.root / 'tracked.txt').read_text(), 'new local work\n')

    def test_merge_conflict_preserved(self):
        (self.root / 'tracked.txt').write_text('task\n')
        self.git(self.root, 'add', 'tracked.txt')
        self.git(self.root, 'commit', '-qm', 'task')
        self.upstream()
        self.prepare()
        os.chdir(self.root)
        with self.assertRaisesRegex(common.ToolError, 'Fusion interrompue'):
            cb.merge(self.task)
        self.assertIn('UU tracked.txt', self.git(self.root, 'status', '--porcelain'))
        self.assertEqual(Path.cwd(), self.root)

    def test_shell_cd_and_failed_prepare_keep_expected_directory(self):
        self.upstream()
        binaries = Path(self.temp.name) / 'bin'
        binaries.mkdir()
        docker = binaries / 'docker'
        docker.write_text('#!/bin/sh\nexit 0\n')
        docker.chmod(0o755)
        (binaries / 'sitecustomize.py').write_text("from pathlib import Path\nimport os\noriginal = Path.iterdir\ndef isolated(self):\n    if str(self) == '/proc':\n        return iter(())\n    return original(self)\nPath.iterdir = isolated\n")
        env = dict(os.environ, PYTHONPATH=str(binaries), WT_MAIN_ROOT=str(self.main), PATH=str(binaries)+':'+os.environ['PATH'])
        script = 'source "$1/worktree_shell.sh"; change_branch.sh "$2"; result=$?; printf "RESULT=%s\\nPWD=%s\\n" "$result" "$PWD"'
        first = subprocess.run(['bash', '--noprofile', '--norc', '-c', script, 'test', str(TOOLS), self.task], cwd=self.main, env=env, text=True, capture_output=True)
        self.assertIn('RESULT=0\nPWD='+str(self.root), first.stdout, first.stderr)
        (self.root / 'new.txt').write_text('local\n')
        second = subprocess.run(['bash', '--noprofile', '--norc', '-c', script, 'test', str(TOOLS), self.task], cwd=self.main, env=env, text=True, capture_output=True)
        self.assertIn('RESULT=1\nPWD='+str(self.main), second.stdout, second.stderr)
        (self.root / 'new.txt').unlink()
        (self.root / 'tracked.txt').write_text('task conflict\n')
        self.git(self.root, 'add', 'tracked.txt')
        self.git(self.root, 'commit', '-qm', 'task conflict')
        upstream = Path(self.temp.name) / 'upstream'
        (upstream / 'tracked.txt').write_text('another upstream change\n')
        self.git(upstream, 'add', 'tracked.txt')
        self.git(upstream, 'commit', '-qm', 'another upstream change')
        self.git(upstream, 'push', '-q', 'origin', 'master')
        third = subprocess.run(['bash', '--noprofile', '--norc', '-c', script, 'test', str(TOOLS), self.task], cwd=self.main, env=env, text=True, capture_output=True)
        self.assertIn('RESULT=1\nPWD='+str(self.root), third.stdout, third.stderr)
        self.assertIn('UU tracked.txt', self.git(self.root, 'status', '--porcelain'))

    def test_shell_without_argument_returns_to_main_and_preserves_dirty_task(self):
        head = self.git(self.main, 'rev-parse', 'HEAD')
        (self.root / 'tracked.txt').write_text('unfinished task\n')
        (self.main / 'untracked.txt').write_text('unfinished main\n')
        env = dict(os.environ, WT_MAIN_ROOT=str(self.main))
        script = 'source "$1/worktree_shell.sh"; change_branch.sh; result=$?; printf "RESULT=%s\\nPWD=%s\\n" "$result" "$PWD"'
        for start in (self.root, self.main):
            result = subprocess.run(['bash', '--noprofile', '--norc', '-c', script, 'test', str(TOOLS)],
                                    cwd=start, env=env, text=True, capture_output=True, timeout=10)
            self.assertIn('RESULT=0\nPWD=' + str(self.main), result.stdout, result.stderr)
        self.assertEqual(self.git(self.main, 'rev-parse', 'HEAD'), head)
        self.assertEqual(self.git(self.main, 'branch', '--show-current'), 'master')
        self.assertEqual(self.git(self.root, 'branch', '--show-current'), self.branch)
        self.assertEqual((self.root / 'tracked.txt').read_text(), 'unfinished task\n')
        self.assertEqual((self.main / 'untracked.txt').read_text(), 'unfinished main\n')

    def test_shell_without_argument_preserves_compatible_dirty_main(self):
        self.git(self.main, 'checkout', '-qb', 'other')
        (self.main / 'tracked.txt').write_text('unfinished main\n')
        env = dict(os.environ, WT_MAIN_ROOT=str(self.main))
        script = 'source "$1/worktree_shell.sh"; change_branch.sh; result=$?; printf "RESULT=%s\\nPWD=%s\\n" "$result" "$PWD"'
        result = subprocess.run(['bash', '--noprofile', '--norc', '-c', script, 'test', str(TOOLS)],
                                cwd=self.root, env=env, text=True, capture_output=True, timeout=10)
        self.assertIn('RESULT=0\nPWD=' + str(self.main), result.stdout)
        self.assertEqual((self.main / 'tracked.txt').read_text(), 'unfinished main\n')
        self.assertEqual(self.git(self.main, 'branch', '--show-current'), 'master')


    def remote_only_branch(self):
        task = '5678_remote_only'
        branch = 'feature/' + task
        # Publier depuis le worktree de fixture sans creer la branche dans main.
        self.git(self.root, 'commit', '--allow-empty', '-qm', 'remote task')
        sha = self.git(self.root, 'rev-parse', 'HEAD')
        self.git(self.root, 'push', '-q', 'origin', 'HEAD:refs/heads/' + branch)
        self.git(self.main, 'update-ref', '-d', 'refs/remotes/origin/' + branch)
        return task, branch, sha












    def test_select_existing_worktree_leaves_prepare_in_charge(self):
        for source in (self.main, self.root):
            os.chdir(source)
            with patch.object(cb, 'run') as run, contextlib.redirect_stdout(io.StringIO()) as output:
                cb.select(self.task)
            self.assertEqual(output.getvalue(), '')
            run.assert_not_called()





    def test_missing_worktree_and_wrong_main_branch_refuse_before_pull(self):
        with patch.object(cb, 'run') as run:
            with self.assertRaisesRegex(common.ToolError, 'Aucun worktree'):
                cb.prepare('9999_missing')
            self.git(self.main, 'checkout', '-qb', 'other')
            with self.assertRaisesRegex(common.ToolError, 'déjà être sur master'):
                cb.prepare(self.task)
            run.assert_not_called()
            self.assertEqual(self.git(self.main, 'branch', '--show-current'), 'other')

    def select_and_update(self, task):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            cb.select(task)
        self.assertEqual(output.getvalue(), '')
        with contextlib.redirect_stdout(io.StringIO()) as output:
            cb.prepare(task)
        root = Path(output.getvalue().strip())
        os.chdir(root)
        cb.merge(task)
        return root

    def test_local_branch_gets_dedicated_worktree_and_master_merge(self):
        task = '5678_parallel'
        branch = 'feature/' + task
        self.git(self.main, 'branch', branch)
        head = self.upstream()
        root = self.select_and_update(task)
        self.assertNotEqual(root, self.main)
        self.assertNotEqual(root, self.root)
        self.assertEqual(self.git(self.main, 'branch', '--show-current'), 'master')
        self.assertEqual(self.git(root, 'branch', '--show-current'), branch)
        self.git(root, 'merge-base', '--is-ancestor', head, 'HEAD')
        self.assertEqual(self.git(self.root, 'branch', '--show-current'), self.branch)

    def test_remote_branch_gets_tracking_worktree_without_docker(self):
        task, branch, sha = self.remote_only_branch()
        head = self.upstream()
        with patch.object(runtime, 'docker', side_effect=AssertionError('Docker forbidden')):
            root = self.select_and_update(task)
        self.assertEqual(self.git(root, 'rev-parse', '--abbrev-ref', '@{upstream}'), 'origin/' + branch)
        for ancestor in (sha, head):
            self.git(root, 'merge-base', '--is-ancestor', ancestor, 'HEAD')
        self.assertEqual(self.git(self.main, 'branch', '--show-current'), 'master')

    def test_branch_in_main_is_released_before_attaching_worktree(self):
        task = '5678_in_main'
        branch = 'feature/' + task
        self.git(self.main, 'checkout', '-qb', branch)
        root = self.select_and_update(task)
        self.assertNotEqual(root, self.main)
        self.assertEqual(self.git(self.main, 'branch', '--show-current'), 'master')
        self.assertEqual(self.git(root, 'branch', '--show-current'), branch)

    def test_dirty_source_refuses_worktree_creation(self):
        task = '5678_dirty'
        self.git(self.main, 'branch', 'feature/' + task)
        (self.main / 'tracked.txt').write_text('unfinished\n')
        before = self.git(self.main, 'worktree', 'list', '--porcelain')
        with self.assertRaisesRegex(common.ToolError, 'non committés'):
            cb.select(task)
        self.assertEqual(self.git(self.main, 'worktree', 'list', '--porcelain'), before)

    def test_remote_lookup_failure_does_not_create_worktree(self):
        self.git(self.main, 'remote', 'set-url', 'origin', str(self.remote / 'missing'))
        before = self.git(self.main, 'worktree', 'list', '--porcelain')
        with self.assertRaisesRegex(common.ToolError, 'Impossible de vérifier'):
            cb.select('5678_missing')
        self.assertEqual(self.git(self.main, 'worktree', 'list', '--porcelain'), before)

    def test_existing_worktree_is_reused_without_duplicate(self):
        before = self.git(self.main, 'worktree', 'list', '--porcelain')
        root = self.select_and_update(self.task)
        self.assertEqual(root, self.root)
        self.assertEqual(self.git(self.main, 'worktree', 'list', '--porcelain'), before)

    def test_shell_enters_new_worktree_and_preserves_main(self):
        task, branch, sha = self.remote_only_branch()
        env = dict(os.environ, WT_MAIN_ROOT=str(self.main))
        script = 'source "$1/worktree_shell.sh"; change_branch.sh "$2"; result=$?; printf "RESULT=%s\\nPWD=%s\\n" "$result" "$PWD"'
        result = subprocess.run(['bash', '--noprofile', '--norc', '-c', script, 'test', str(TOOLS), task],
                                cwd=self.main, env=env, text=True, capture_output=True, timeout=30)
        self.assertIn('RESULT=0', result.stdout, result.stderr)
        rows = [r for r in common.worktrees() if r.get('branch') == 'refs/heads/' + branch]
        self.assertEqual(len(rows), 1)
        self.assertNotEqual(Path(rows[0]['worktree']), self.main)
        self.assertIn('PWD=' + rows[0]['worktree'], result.stdout)
        self.assertEqual(self.git(self.main, 'branch', '--show-current'), 'master')

    def test_personal_files_stay_local_when_attaching_old_branch(self):
        task = '5678_old_branch'
        self.git(self.main, 'branch', 'feature/' + task)
        for name in ('sessions_codex/master.jsont', '.codex/hooks.json', 'AGENTS-pascal.md', 'AGENTS.override.md'):
            path = self.main / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('personal data\n')
        self.select_and_update(task)
        self.assertEqual(self.git(self.main, 'status', '--porcelain', '--untracked-files=all'), '')
        self.assertEqual((self.main / 'sessions_codex/master.jsont').read_text(), 'personal data\n')


if __name__ == '__main__':
    unittest.main()
