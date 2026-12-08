"""Branches techniques dans des dépôts temporaires, sans runtime réel."""
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

import test_worktrees
import _wt_common as common
import _wt_config as config
import _wt_remove as removal
import _wt_prune as prune
import change_branch
import session_journal
import worktree_tools as cli
import _wt_sessions as sessions
import _wt_docker as docker
import _wt_patch as backup


class TechnicalWorktreeTests(unittest.TestCase):
    branch = 'test/couverture-e2e'

    def setUp(self):
        self.fixture = test_worktrees.WorktreeTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.main = self.fixture.main
        self.git = self.fixture.git
        for module in (removal, prune, change_branch):
            self.fixture.scope.enter_context(patch.object(module, 'MAIN', self.main))
        self.fixture.scope.enter_context(patch.object(change_branch, 'STATE', common.STATE))
        previous = Path.cwd()
        os.chdir(self.main)
        self.addCleanup(os.chdir, previous)

    def create(self):
        return cli.ensure_worktree(self.branch, create=True)

    def test_create_context_and_existing_worktree(self):
        root = self.create()
        self.assertEqual(root, self.main.parent / 'project-couverture-e2e')
        self.assertEqual(common.context(root, task=True), (root, self.branch, 'couverture-e2e'))
        self.assertEqual(cli.existing_worktree(self.branch), root)
        self.assertEqual(self.git(self.main, 'branch', '--show-current'), 'master')

    def test_reach_remote_branch_preserves_commit_and_sets_tracking(self):
        target = self.git(self.main, 'commit-tree', 'HEAD^{tree}', '-p', 'HEAD', '-m', 'remote technical commit')
        self.git(self.main, 'update-ref', 'refs/remotes/origin/' + self.branch, target)
        self.git(self.main, 'config', 'remote.origin.url', str(self.main))
        self.git(self.main, 'config', 'remote.origin.fetch', '+refs/heads/*:refs/remotes/origin/*')
        args = cli.parser().parse_args(['worktree_reach', self.branch, '--prepare-only', '--no-update'])
        cli.open_command(args)
        root = cli.existing_worktree(self.branch)
        self.assertEqual(self.git(root, 'rev-parse', '--abbrev-ref', '@{upstream}'), 'origin/' + self.branch)
        self.assertEqual(self.git(root, 'rev-parse', 'HEAD'), target)
        self.assertNotEqual(target, self.git(self.main, 'rev-parse', 'master'))
        self.assertFalse(self.git(self.main, 'branch', '--list', 'feature/*couverture*'))

    def test_notes_hook_and_codex_share_the_central_journal(self):
        root = self.create()
        sessions.prepare(root, new=True)
        expected = self.main / 'sessions_codex/test/couverture-e2e.jsont'
        self.assertEqual(json.loads(expected.read_text())['branch'], self.branch)
        self.assertEqual(session_journal.journal_location(str(root)), (self.main, self.branch, expected))
        payload = {'hook_event_name': 'UserPromptSubmit', 'cwd': str(root),
                   'session_id': 'technical', 'turn_id': 'turn', 'prompt': 'bonjour'}
        session_journal.process_event(payload)
        session_journal.process_event(payload)
        self.assertEqual([m['content'] for m in json.loads(expected.read_text())['messages']], ['bonjour'])
        self.assertFalse((root / 'sessions_codex').exists())
        self.assertTrue((root / 'doc/couverture-e2e_suivi.txt').is_file())
        with patch.object(sessions, 'codex_binary', return_value='codex'):
            command = sessions.codex_command(root, new=True)
        self.assertIn(str(expected), command[-1])
        self.assertIn('doc/couverture-e2e_suivi.txt', command[-1])

    def test_commit_report_push_and_named_patches(self):
        root = self.create()
        (root / 'tracked.txt').write_text('technical change\n')
        self.git(root, 'add', 'tracked.txt')
        cli.commit(root, 'test: couvrir les parcours')
        subject = self.git(root, 'log', '-1', '--format=%s')
        self.assertEqual(subject, 'couverture-e2e : test: couvrir les parcours')
        cli.describe(self.main, self.branch)
        report = (self.main / 'doc/couverture-e2e_git.txt').read_text()
        self.assertIn(subject, report)
        self.assertIn('Commits sélectionnés : 1', report)
        self.git(root, 'remote', 'add', 'origin', str(self.main))
        with patch.object(cli, 'run', return_value=subprocess.CompletedProcess([], 0)) as run:
            cli.push(root, 'origin')
        self.assertIn('HEAD:refs/heads/' + self.branch, run.call_args.args[0])
        (root / 'tracked.txt').write_text('unfinished\n')
        archive = backup.make(root)
        self.assertEqual(backup.pending(task=self.branch), [archive])

    def test_update_fast_forwards_technical_branch_then_merges_master(self):
        root = self.create()
        self.fixture.root = root
        upstream, target = self.fixture.task_remote()
        self.git(upstream, 'checkout', 'master')
        (upstream / 'base-update.txt').write_text('master update\n')
        self.git(upstream, 'add', 'base-update.txt')
        self.git(upstream, 'commit', '-m', 'base update')
        base_target = self.git(upstream, 'rev-parse', 'HEAD')
        cli.update_from_master(root)
        self.git(root, 'merge-base', '--is-ancestor', target, 'HEAD')
        self.git(root, 'merge-base', '--is-ancestor', base_target, 'HEAD')
        self.assertEqual(self.git(self.main, 'rev-parse', 'master'), base_target)
        self.assertEqual((root / 'base-update.txt').read_text(), 'master update\n')

    def test_runtime_config_and_change_branch_target(self):
        root = self.create()
        generated = docker.generate(root, docker.PORTS[0])
        self.assertTrue(generated.is_file())
        self.assertIn(str(root), generated.read_text())
        self.assertEqual(change_branch.target_for(self.branch), (root, self.branch))

    def test_remove_and_prune_resolve_technical_branch(self):
        root = self.create()
        self.assertEqual(removal.target(self.branch)[:2], (root, self.branch))
        output = io.StringIO()
        with contextlib.redirect_stdout(output), patch.object(prune, 'eligible'):
            prune.prune(dry_run=True)
        self.assertIn('CANDIDAT ' + str(root), output.getvalue())
        self.assertTrue(root.exists())

    def test_invalid_or_ambiguous_names_do_not_create_branches(self):
        before = self.git(self.main, 'for-each-ref', '--format=%(refname)')
        for name in ('test/../escape', 'test/a/b', 'test/', 'test/a..b', 'test/a.lock',
                     'test/a.', 'test/a b', 'test/1234_task', 'test/t_1234_ticket',
                     'test/master', 'origin/test/couverture-e2e', 'couverture-e2e', 'chore/other'):
            with self.subTest(name=name), self.assertRaises(common.ToolError):
                cli.ensure_worktree(name, create=True)
        self.assertEqual(self.git(self.main, 'for-each-ref', '--format=%(refname)'), before)

    def test_incwo_names_and_prefix_guards_remain_unchanged(self):
        for name, branch in (('1234_réglage', 'feature/1234_réglage'),
                             ('t_1234_ticket', 'tickets/t_1234_ticket')):
            self.assertEqual(common.task_branch(name), branch)
            with self.assertRaises(common.ToolError):
                common.task_branch(branch)
        with self.assertRaises(common.ToolError):
            common.task_branch('tickets/1234_wrong')

    def test_technical_prefix_is_configurable_and_distinct(self):
        with patch.object(common, 'TEST_PREFIX', 'qa/'):
            self.assertEqual(common.task_branch('qa/couverture-e2e'), 'qa/couverture-e2e')
            self.assertEqual(common.journal_task('qa/couverture-e2e'), 'qa/couverture-e2e')
        with patch.object(config, 'TEST_PREFIX', config.FEATURE_PREFIX):
            with self.assertRaisesRegex(ValueError, 'distincts'):
                config.validate()

    def test_destination_collision_keeps_existing_files(self):
        destination = self.main.parent / 'project-couverture-e2e'
        destination.mkdir()
        (destination / 'mine').write_text('keep')
        with self.assertRaisesRegex(common.ToolError, 'occupée'):
            self.create()
        self.assertEqual((destination / 'mine').read_text(), 'keep')
        self.assertFalse(self.git(self.main, 'branch', '--list', self.branch))
