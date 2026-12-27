import unittest
from datetime import datetime, timezone
from unittest.mock import patch

import file_util
import parse


class GetVideosTest(unittest.TestCase):
    def setUp(self):
        self.video = {
            'title': 'Example',
            'link': 'https://example.org/1',
            'updated': datetime.now(timezone.utc).strftime(file_util.TIME_FORMAT),
        }
        self.channel = {'url': 'https://example.org/feed', 'videos': [self.video]}
        self.history = []

    def process(self, expected_count):
        with patch('builtins.print') as output:
            parse.get_videos('command', [self.channel], self.history, days=3)
        output.assert_called_with(f'Processed {expected_count} videos')

    @patch('parse.subprocess.call', side_effect=[1, 0])
    def test_retry_failure_and_skip_after_success(self, call):
        self.process(0)
        self.assertEqual(self.history[0]['videos'], [])

        self.process(1)
        self.process(0)
        self.assertEqual(call.call_count, 2)
        self.assertEqual(self.history[0]['videos'], [self.video])

    @patch('parse.subprocess.call', side_effect=[OSError('command failed'), 0])
    def test_command_exception_does_not_prevent_next_video(self, call):
        next_video = dict(self.video, link='https://example.org/2')
        self.channel['videos'].append(next_video)

        self.process(1)
        self.assertEqual(call.call_count, 2)
        self.assertEqual(self.history[0]['videos'], [next_video])
