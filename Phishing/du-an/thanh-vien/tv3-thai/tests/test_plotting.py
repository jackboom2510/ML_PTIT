"""Plot only fabricated aggregate data, using a headless backend."""
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
try:
    import numpy
    import matplotlib
except ModuleNotFoundError:
    DEPS=False
else:
    matplotlib.use('Agg')
    from kaggle_tv3.plotting import plot_report
    DEPS=True


@unittest.skipUnless(DEPS,'matplotlib/numpy missing')
class PlotTest(unittest.TestCase):
    def test_generates_aggregate_only(self):
        audit={'class_counts':{s:{p:{'0':10,'1':5} for p in ('train','validation','test')} for s in ('A','B')}}
        results=[{'model':m,'source':s,'target':t,'f1':.6,'average_precision':.7,'fpr':.1,
                  'tn':9,'fp':1,'fn':2,'tp':3} for m in ('RF','SVM','CNN') for s in ('A','B') for t in ('A','B')]
        with tempfile.TemporaryDirectory() as d:
            paths=plot_report(audit,results,[{'source':'A','train_loss_by_epoch':[.7,.5]}],d,show=False)
            self.assertEqual(len(paths),8)
            self.assertTrue(all(Path(p).is_file() for p in paths))
            with self.assertRaises(FileExistsError): plot_report(audit,results,output_dir=d,show=False)

if __name__=='__main__':unittest.main()
