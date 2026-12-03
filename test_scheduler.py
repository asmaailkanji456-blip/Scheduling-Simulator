"""Quick correctness tests: python -m unittest test_scheduler.py"""
import unittest
from pathlib import Path
from scheduler import Process, fcfs, srtf, load_processes


INPUT_FILE = Path(__file__).with_name("input.txt")


class SchedulingTests(unittest.TestCase):
    def test_group_input(self):
        self.assertEqual(len(load_processes(INPUT_FILE)), 6)

    def test_fcfs_group(self):
        x = fcfs(load_processes(INPUT_FILE))
        self.assertAlmostEqual(x["avg"]["waiting"], 15.5)
        self.assertEqual(x["idle"], 0)
        self.assertEqual(x["end"], 38)

    def test_srtf_group(self):
        x = srtf(load_processes(INPUT_FILE))
        self.assertAlmostEqual(x["avg"]["waiting"], 61/6)
        self.assertEqual(x["rows"][4][3], 6)  # P5 completes at t=6.
        self.assertEqual(x["end"], 38)

    def test_initial_and_middle_idle(self):
        jobs = [Process("P1", 2, 1, 1), Process("P2", 6, 2, 1)]
        for solve in (fcfs, srtf):
            result = solve(jobs)
            self.assertEqual(result["idle"], 5)
            self.assertEqual(result["segments"][0], ("IDLE", 0, 2))
            self.assertEqual(result["segments"][2], ("IDLE", 3, 6))

    def test_srtf_preemption(self):
        x = srtf([Process("P1", 0, 5, 2), Process("P2", 1, 1, 3)])
        self.assertEqual(x["segments"], [("P1", 0, 1), ("P2", 1, 2), ("P1", 2, 6)])

    def test_arrival_then_numeric_id_tiebreak(self):
        jobs = [Process("P5", 0, 1, 2), Process("P2", 0, 1, 1)]
        for solve in (fcfs, srtf):
            self.assertEqual(solve(jobs)["segments"][0][0], "P2")


if __name__ == "__main__":
    unittest.main()
