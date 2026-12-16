import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from eval_molsc_bench import eval_task2


class Task2SummaryTests(unittest.TestCase):
    def summary(self, rows):
        output = io.StringIO()
        with TemporaryDirectory() as folder, redirect_stdout(output):
            path = Path(folder) / 'task2.json'
            path.write_text(json.dumps(rows))
            eval_task2(path)
        return [line.split(' = ')[1] for line in output.getvalue().splitlines()
                if line.startswith('  ')]

    def test_property_only_with_no_direction(self):
        row = {
            'gt': {'psa': {'axis_kind': 'property', 'scaffold_value': 1, 'expected': 1}},
            'parsed': {'psa': 1},
        }
        self.assertEqual(self.summary([row]), ['100.0', '0.0000', 'N/A', 'N/A', 'N/A'])

    def test_empty_and_unparseable_inputs(self):
        self.assertEqual(self.summary([]), ['N/A'] * 5)
        self.assertEqual(self.summary([{'response': ''}]), ['0.0'] + ['N/A'] * 4)

    def test_populated_metrics_include_zero_accuracy(self):
        row = {
            'gt': {
                'psa': {'axis_kind': 'property', 'scaffold_value': 1, 'expected': 2},
                'BMS': {'axis_kind': 'alert', 'scaffold_value': False, 'expected': True},
                'x': {'axis_kind': 'bioactivity', 'scaffold_value': 1, 'expected': 3},
            },
            'parsed': {'psa': 3, 'BMS': False, 'x': 5},
        }
        self.assertEqual(self.summary([row]), ['100.0', '1.0000', '0.0000', '2.0000', '0.6667'])


if __name__ == '__main__':
    unittest.main()
