import unittest
import numpy as np
from scipy import signal
from echo import RATE, detect, synth

class EchoTests(unittest.TestCase):
    def test_variable_lag(self):
        for i,d in enumerate([2.302,2.387,2.456,2.508,2.611,2.744]):
            with self.subTest(delay=d):
                result = detect(synth(d, shift=85-i*26,seed=i),RATE)[0]
                self.assertAlmostEqual(result['candidate_seconds'],d,delta=.0021)

    def test_no_echo(self):
        for seed in range(25):
            self.assertIsNone(detect(synth(strength=0,seed=seed),RATE)[0]['candidate_seconds'])

    def test_ambiguous(self):
        both = synth(2.36,seed=4).astype(float)+synth(2.72,seed=12)
        self.assertIsNone(detect(both,RATE)[0]['candidate_seconds'])

    def test_outside_window(self):
        self.assertIsNone(detect(synth(3.2),RATE)[0]['candidate_seconds'])

    def test_silent_and_short(self):
        for x in [np.zeros(6*RATE),synth()[:RATE]]:
            with self.assertRaises(ValueError):
                detect(x,RATE)

    def test_other_rates(self):
        for rate in [8000,44100,48000]:
            x=signal.resample_poly(synth().astype(float),rate,RATE)
            self.assertAlmostEqual(detect(x,rate)[0]['candidate_seconds'],2.456,delta=.0021)

if __name__=='__main__':
    unittest.main()
