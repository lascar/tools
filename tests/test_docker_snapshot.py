"""Inventaire concurrent : Docker simule, aucune mutation du runtime reel."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _wt_docker as runtime


class DockerSnapshotTests(unittest.TestCase):
    def test_missing_container_reloads_inventory_and_preserves_port_owner(self):
        rows = [{'Config': {'Labels': {'com.docker.compose.project': 'other'}},
                 'NetworkSettings': {'Ports': {'80/tcp': [{'HostPort': '3002'}]}}}]
        with patch.object(runtime, 'docker', side_effect=[
                Mock(stdout='deadbeef'),
                Mock(returncode=1, stdout='[]', stderr='error: no such object: deadbeef\n'),
                Mock(stdout='cafebabe'),
                Mock(returncode=0, stdout=json.dumps(rows))]) as command:
            self.assertEqual(runtime.published_ports(), {3002: {'other'}})
        self.assertEqual(command.call_count, 4)
        self.assertEqual(command.call_args_list[2].args, ('ps', '-q'))

    def test_disappearing_last_container_returns_empty_fresh_inventory(self):
        with patch.object(runtime, 'docker', side_effect=[
                Mock(stdout='deadbeef'),
                Mock(returncode=1, stderr='Error: No such container: deadbeef'),
                Mock(stdout='')]):
            self.assertEqual(runtime.containers(), [])

    def test_repeated_disappearances_stop_after_three_attempts(self):
        with patch.object(runtime, 'docker', side_effect=[
                Mock(stdout='deadbeef'),
                Mock(returncode=1, stderr='error: no such object: deadbeef')] * 3) as command:
            with self.assertRaisesRegex(runtime.ToolError, 'deadbeef'):
                runtime.containers()
        self.assertEqual(command.call_count, 6)

    def test_other_errors_remain_blocking_even_with_partial_valid_json(self):
        for error in ('permission denied', 'daemon unavailable',
                      'error: no such object: deadbeef\npermission denied'):
            with self.subTest(error=error), patch.object(runtime, 'docker', side_effect=[
                    Mock(stdout='deadbeef'), Mock(returncode=1, stdout='[]', stderr=error)]) as command:
                with self.assertRaises(runtime.ToolError):
                    runtime.published_ports()
                self.assertEqual(command.call_count, 2)

    def test_successful_inventory_keeps_project_filter(self):
        rows = [{'Config': {'Labels': {'com.docker.compose.project': runtime.DOCKER_PROJECT}}},
                {'Config': {'Labels': {'com.docker.compose.project': 'unrelated'}}}]
        with patch.object(runtime, 'docker', side_effect=[
                Mock(stdout='abc def'), Mock(returncode=0, stdout=json.dumps(rows))]):
            self.assertEqual(runtime.containers(), rows[:1])
