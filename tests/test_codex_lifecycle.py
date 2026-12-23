"""Relances Codex isolées : processus et terminaux fictifs, aucun appel Incwo."""
import contextlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _wt_common as common
import _wt_sessions as sessions
import _wt_atelier as atelier
import worktree_tools as cli


class CodexLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='codex-lifecycle-')
        self.addCleanup(self.temp.cleanup)
        self.main = Path(self.temp.name) / 'main'
        self.root = Path(self.temp.name) / 'task'
        self.main.mkdir(); self.root.mkdir()
        self.state = self.main / 'state'
        self.folder = self.state / 'ateliers' / common.key(self.root)
        self.scope = contextlib.ExitStack()
        self.addCleanup(self.scope.close)
        for module in (sessions, atelier):
            self.scope.enter_context(patch.object(module, 'MAIN', self.main))
            self.scope.enter_context(patch.object(module, 'STATE', self.state))
            self.scope.enter_context(patch.object(module, 'context',
                return_value=(self.root, 'feature/1234_task', '1234_task')))
        self.scope.enter_context(patch.object(sessions, 'codex_binary', return_value='/bin/codex'))
        self.scope.enter_context(patch.object(sessions, 'codex_environment', return_value={'PATH': '/usr/bin'}))

    def transcript(self, number=1):
        identifier = '00000000-0000-0000-0000-%012d' % number
        home = self.main / 'codex-home'
        transcript = home / 'sessions' / ('rollout-date-' + identifier + '.jsonl')
        transcript.parent.mkdir(parents=True, exist_ok=True)
        transcript.write_text(json.dumps({'type': 'session_meta', 'payload': {
            'id': identifier, 'cwd': str(self.root)}}) + '\n')
        alias = self.main / 'sessions_codex/1234_task.jsonl'
        alias.parent.mkdir(exist_ok=True)
        alias.unlink(missing_ok=True)
        alias.symlink_to(transcript)
        self.scope.enter_context(patch.dict(os.environ, CODEX_HOME=str(home)))
        return identifier, alias

    def fake_proc(self, number, name='codex', root=None, screen=None):
        base = Path(self.temp.name) / 'proc'
        proc = base / str(number)
        proc.mkdir(parents=True)
        executable = Path(self.temp.name) / 'bin' / name
        executable.parent.mkdir(exist_ok=True)
        executable.touch()
        (proc / 'exe').symlink_to(executable)
        (proc / 'cwd').symlink_to(root or self.root)
        (proc / 'cmdline').write_bytes((name + '\0resume\0changed-session\0').encode())
        (proc / 'stat').write_text('%s (%s) %s' % (number, name,
            ' '.join(['S', '42'] + ['0'] * 17 + [str(number * 100)])))
        (proc / 'environ').write_bytes(('GNOME_TERMINAL_SERVICE=:1.42\0'
            'GNOME_TERMINAL_SCREEN=/org/gnome/Terminal/screen/' +
            (screen or '00000000_0000_0000_0000_%012d' % number) + '\0').encode())
        return proc

    def use_fake_proc(self):
        base = Path(self.temp.name) / 'proc'
        base.mkdir(exist_ok=True)
        def path(value):
            value = str(value)
            return base / value[6:] if value.startswith('/proc/') else base if value == '/proc' else Path(value)
        self.scope.enter_context(patch.object(atelier, 'Path', side_effect=path))

    def test_legacy_or_failed_session_starts_new_without_reusing_writer(self):
        identifier, _ = self.transcript()
        for previous in ({}, {'worktree': str(self.root), 'isolated': True,
                'session_id': identifier, 'status': 'finished', 'exit_code': 1}):
            common.atomic(self.folder / 'codex-session.json', previous)
            args = sessions.codex_command(self.root)
            self.assertNotIn('resume', args)
            self.assertIn('--no-daemon', args)
            self.assertIn('--add-dir', args)
            self.assertIn('1234_task.jsont', args[-1])

    def test_safe_resume_and_repeated_no_daemon_flag(self):
        identifier, _ = self.transcript()
        common.atomic(self.folder / 'codex-session.json', {'worktree': str(self.root),
            'isolated': True, 'status': 'finished', 'exit_code': 0, 'session_id': identifier})
        args = sessions.codex_command(self.root, extra=('--no-daemon',))
        self.assertIn('resume', args)
        self.assertEqual(args.count('--no-daemon'), 1)
        self.assertNotIn('--add-dir', args)

    def test_changed_conversation_invalidates_old_safe_resume(self):
        identifier, _ = self.transcript()
        common.atomic(self.folder / 'codex-session.json', {'worktree': str(self.root),
            'isolated': True, 'status': 'finished', 'exit_code': 0, 'session_id': identifier})
        self.transcript(2)
        self.assertNotIn('resume', sessions.codex_command(self.root))

    def test_manual_codex_in_new_terminal_is_visible_without_an_atelier(self):
        self.fake_proc(10)
        self.use_fake_proc()
        self.assertEqual(atelier.open_roles(self.root), ['codex'])
        self.assertEqual(atelier.terminal_target(self.root),
                         (':1.42', '00000000-0000-0000-0000-000000000010'))

    def test_reach_finds_external_session_without_git_docker_or_new_atelier(self):
        self.fake_proc(10)
        self.use_fake_proc()
        args = cli.parser().parse_args(['worktree_reach', '1234_task'])
        with patch.object(cli, 'context'), \
                patch.object(cli, 'worktrees', return_value=[{'worktree': str(self.root),
                    'branch': 'refs/heads/feature/1234_task'}]), \
                patch.object(cli, 'ensure_worktree', return_value=self.root), \
                patch.object(cli, 'update_from_master') as update, \
                patch.object(sessions, 'prepare') as prepare, \
                patch.object(atelier, 'open_atelier') as opened, \
                patch.object(atelier, 'worktree_switch') as switch:
            cli.open_command(args)
        switch.assert_called_once_with(self.root)
        for operation in (update, prepare, opened):
            operation.assert_not_called()

    def test_switch_menu_includes_external_session_with_changed_conversation(self):
        self.fake_proc(10)
        self.use_fake_proc()
        with patch.object(cli, 'MAIN', self.main), \
                patch.object(cli, 'worktrees', return_value=[{'worktree': str(self.root),
                    'branch': 'refs/heads/feature/1234_task'}]), \
                patch.object(atelier, 'master_terminal_target', side_effect=common.ToolError('absent')), \
                patch.object(cli.os, 'isatty', return_value=True), \
                patch('builtins.input', return_value='1'), \
                patch.object(atelier, 'worktree_switch') as switch:
            cli.switch_menu()
        switch.assert_called_once_with(self.root)

    def test_relaunch_registry_wins_over_original_terminal_and_conversation(self):
        self.fake_proc(10, name='python3')
        self.fake_proc(11)
        self.fake_proc(20, name='python3')
        self.use_fake_proc()
        common.atomic(self.folder / 'atelier.json', {'generation': 'original'})
        common.atomic(self.folder / 'codex.json', {'pid': 20, 'start': '2000',
            'worktree': str(self.root), 'role': 'codex', 'status': 'ready', 'generation': 'original'})
        common.atomic(self.folder / 'codex-session.json', {'pid': 10, 'start': '1000',
            'child_pid': 11, 'child_start': '1100', 'worktree': str(self.root),
            'role': 'codex', 'status': 'running', 'session_id': 'a-different-conversation'})
        self.assertIn('codex', atelier.open_roles(self.root))
        self.assertEqual(atelier.terminal_target(self.root)[1],
                         '00000000-0000-0000-0000-000000000010')

    def test_server_other_worktree_and_reused_pid_are_ignored(self):
        self.fake_proc(10, name='python3')
        server = self.fake_proc(11)
        (server / 'cmdline').write_bytes(b'codex\0app-server\0')
        self.fake_proc(12, root=self.main)
        common.atomic(self.folder / 'codex-session.json', {'pid': 10, 'start': 'old',
            'worktree': str(self.root), 'status': 'starting'})
        self.use_fake_proc()
        self.assertIsNone(atelier.codex_process(self.root))
        self.assertEqual(atelier.open_roles(self.root), [])

    def test_active_session_is_displayed_without_starting_a_duplicate(self):
        self.fake_proc(10)
        self.use_fake_proc()
        with patch.object(atelier, 'worktree_switch') as switch, \
                patch.object(atelier.subprocess, 'Popen') as spawn:
            self.assertEqual(atelier.run_codex(self.root, new=True), 0)
        switch.assert_called_once_with(self.root)
        spawn.assert_not_called()

    def test_parallel_launcher_is_refused_before_starting_a_child(self):
        with common.locked(self.folder / 'codex-launch.lock'), \
                patch.object(atelier.subprocess, 'Popen') as spawn:
            with self.assertRaisesRegex(common.ToolError, 'Opération déjà en cours'):
                atelier.run_codex(self.root)
        spawn.assert_not_called()

    def test_clean_exit_records_new_native_session_and_allows_next_resume(self):
        child = Mock(pid=9999999)
        child.poll.return_value = None
        initial_sigint = signal.getsignal(signal.SIGINT)
        def spawn(*args, **kwargs):
            self.assertEqual(signal.getsignal(signal.SIGINT), initial_sigint)
            return child
        def wait():
            running = common.read_json(self.folder / 'codex-session.json')
            self.assertEqual(running['status'], 'running')
            self.assertEqual(running['child_pid'], child.pid)
            self.transcript()
            return 0
        child.wait.side_effect = wait
        with patch.object(atelier.subprocess, 'Popen', side_effect=spawn) as started:
            self.assertEqual(atelier.run_codex(self.root), 0)
        self.assertEqual(signal.getsignal(signal.SIGINT), initial_sigint)
        args = started.call_args.args[0]
        self.assertIn('--no-daemon', args)
        saved = common.read_json(self.folder / 'codex-session.json')
        self.assertEqual(saved['status'], 'finished')
        self.assertEqual(saved['session_id'], '00000000-0000-0000-0000-000000000001')
        self.assertNotIn('PATH', saved)
        self.assertIn('resume', sessions.codex_command(self.root))

    def test_failed_spawn_keeps_a_visible_error_and_no_safe_resume(self):
        with patch.object(atelier.subprocess, 'Popen', side_effect=OSError('fixture')):
            with self.assertRaisesRegex(OSError, 'fixture'):
                atelier.run_codex(self.root)
        self.assertEqual(common.read_json(self.folder / 'codex-session.json')['status'], 'error')

    def test_zero_exit_without_new_transcript_cannot_certify_legacy_session(self):
        self.transcript()
        child = Mock(pid=9999999)
        child.wait.return_value = 0
        with patch.object(atelier.subprocess, 'Popen', return_value=child):
            atelier.run_codex(self.root)
        self.assertNotIn('session_id', common.read_json(self.folder / 'codex-session.json'))
        self.assertNotIn('resume', sessions.codex_command(self.root))

    def test_real_external_launcher_is_found_and_closed_by_exact_process(self):
        # Un autre processus représente relance_codex dans un autre terminal.
        # Son enfant simule Codex : aucun serveur ni terminal graphique réel.
        script = '''
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import _wt_sessions as sessions
import _wt_atelier as atelier
root, main, state = map(Path, sys.argv[2:])
for module in (sessions, atelier):
    module.MAIN, module.STATE = main, state
    module.context = lambda *a, **k: (root, 'feature/1234_task', '1234_task')
sessions.codex_environment = lambda binary: {}
sessions.codex_command = lambda *a, **k: [sys.executable, '-c', 'import time; time.sleep(20)']
atelier.run_codex(root)
'''
        env = dict(os.environ, GNOME_TERMINAL_SERVICE=':1.42',
            GNOME_TERMINAL_SCREEN='/org/gnome/Terminal/screen/00000000_0000_0000_0000_000000000042')
        launcher = subprocess.Popen([sys.executable, '-c', script,
            str(Path(atelier.__file__).parent), str(self.root), str(self.main), str(self.state)],
            cwd=self.root, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        def cleanup():
            if launcher.poll() is None:
                launcher.terminate()
            launcher.wait(timeout=5)
            launcher.stderr.close()
        self.addCleanup(cleanup)
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            record = common.read_json(self.folder / 'codex-session.json', {})
            if record.get('status') == 'running':
                break
            if launcher.poll() is not None:
                self.fail('Le lanceur isolé a échoué : ' + launcher.stderr.read().decode())
            time.sleep(.02)
        self.assertEqual(record.get('status'), 'running')
        self.assertEqual(atelier.open_roles(self.root), ['codex'])
        self.assertEqual(atelier.terminal_target(self.root)[1],
                         '00000000-0000-0000-0000-000000000042')
        # Le verrou de lancement est encore tenu par ce vrai processus.
        with patch.object(atelier, 'worktree_switch') as switch, \
                patch.object(atelier.subprocess, 'Popen') as spawn:
            self.assertEqual(atelier.run_codex(self.root), 0)
        switch.assert_called_once_with(self.root)
        spawn.assert_not_called()
        atelier.close_codex(self.root, self.folder, timeout=3)
        launcher.wait(timeout=5)
        self.assertIsNone(atelier.codex_process(self.root))
        saved = common.read_json(self.folder / 'codex-session.json')
        self.assertEqual(saved['exit_code'], -signal.SIGTERM)


class CodexEnvironmentTests(unittest.TestCase):
    def test_bash_exports_replace_old_token_without_printing_startup_output(self):
        response = Mock(returncode=0, stdout=b'bruit de demarrage\n\0WORKTREE_CODEX_ENV\0'
            b'PATH=/new/bin\0INCWO_MCP_TOKEN=fresh-fixture\0GNOME_TERMINAL_SERVICE=:1.42\0')
        with patch.object(Path, 'is_file', return_value=True), \
                patch.dict(os.environ, INCWO_MCP_TOKEN='old-fixture'), \
                patch.object(sessions.subprocess, 'run', return_value=response) as run:
            env = sessions.codex_environment('/nvm/bin/codex')
        self.assertEqual(env['INCWO_MCP_TOKEN'], 'fresh-fixture')
        self.assertEqual(env['PATH'], '/nvm/bin:/new/bin')
        self.assertEqual(env['GNOME_TERMINAL_SERVICE'], ':1.42')
        self.assertEqual(run.call_args.kwargs['timeout'], 15)

    def test_failed_or_timed_out_shell_never_exposes_its_output(self):
        for failure in (Mock(returncode=1, stdout=b'secret-fixture'),
                subprocess.TimeoutExpired('bash', 15, output=b'secret-fixture')):
            with self.subTest(failure=type(failure).__name__), \
                    patch.object(Path, 'is_file', return_value=True), \
                    patch.object(sessions.subprocess, 'run') as run:
                if isinstance(failure, BaseException):
                    run.side_effect = failure
                else:
                    run.return_value = failure
                with self.assertRaises(common.ToolError) as raised:
                    sessions.codex_environment('/bin/codex')
                self.assertNotIn('secret-fixture', str(raised.exception))


if __name__ == '__main__':
    unittest.main()
