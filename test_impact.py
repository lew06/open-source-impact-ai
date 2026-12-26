import argparse
import unittest
from datetime import datetime, timezone
from urllib.error import HTTPError
from impact import repository_slug, report, render

NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)


class ImpactTests(unittest.TestCase):
    def test_repository_formats(self):
        self.assertEqual(repository_slug('https://github.com/owner/repo.git'), 'owner/repo')
        self.assertEqual(repository_slug('owner/repo'), 'owner/repo')
        with self.assertRaises(argparse.ArgumentTypeError):
            repository_slug('https://example.com/owner/repo')

    def test_normal_report(self):
        def fixture(path, params=None):
            if not params:
                return {'full_name': 'owner/repo', 'stargazers_count': 42}, ''
            self.assertEqual(params['since'], '2025-10-03T00:00:00Z')
            return [{'author': {'login': 'alex'}}, {'author': None}], ''
        data = report('owner/repo', getter=fixture, now=NOW)
        self.assertEqual(data['metrics']['commits_observed'], 2)
        self.assertEqual(data['metrics']['linked_commit_authors_observed'], 1)
        self.assertTrue(data['metrics']['activity_complete'])
        self.assertIn('Stars: 42', render(data))

    def test_pagination_cap(self):
        def getter(path, params=None):
            if not params:
                return {}, ''
            return [{'author': None}] * 100, '<https://api.github.com/example>; rel="next"'
        data = report('owner/repo', getter=getter, now=NOW)
        self.assertEqual(data['metrics']['commits_observed'], 300)
        self.assertFalse(data['metrics']['activity_complete'])
        self.assertIn('At least 300', data['findings'][0])

    def test_api_failure_is_not_zero(self):
        def getter(path, params=None):
            if not params:
                return {}, ''
            raise HTTPError('https://api.github.com/example', 403, 'Forbidden', {}, None)
        data = report('owner/repo', getter=getter, now=NOW)
        self.assertIsNone(data['metrics']['commits_observed'])
        self.assertFalse(data['metrics']['activity_complete'])
        self.assertIn('HTTP 403', ' '.join(data['findings']))

    def test_empty_repo(self):
        def getter(path, params=None):
            if not params:
                return {}, ''
            raise HTTPError('https://api.github.com/example', 409, 'Empty', {}, None)
        data = report('owner/repo', getter=getter, now=NOW)
        self.assertEqual(data['metrics']['commits_observed'], 0)
        self.assertTrue(data['metrics']['activity_complete'])


if __name__ == '__main__':
    unittest.main()
