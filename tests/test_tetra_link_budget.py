import math
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from tetra_450mhz_link_budget import (  # noqa: E402
    EIRP_DBM,
    FREQ_MHZ,
    LAMBDA_M,
    MAPL_DB,
    TX_POWER_DBM,
    fresnel_radius_m,
    fspl_db,
    generate_plot,
    itu_p526_knife_edge_loss_db,
)


class TestTetraLinkBudget(unittest.TestCase):
    def test_canonical_hardware_profile_constants(self):
        self.assertAlmostEqual(FREQ_MHZ, 450.0, places=3)
        self.assertAlmostEqual(LAMBDA_M, 0.6662, places=4)
        self.assertAlmostEqual(TX_POWER_DBM, 43.9794, places=3)
        self.assertAlmostEqual(EIRP_DBM, 48.6594, places=3)
        self.assertAlmostEqual(MAPL_DB, 153.6594, places=3)

    def test_fspl_scaling_and_reference(self):
        pl_5 = float(fspl_db(np.array([5.0]))[0])
        pl_10 = float(fspl_db(np.array([10.0]))[0])
        # Doubling range adds 20*log10(2) = 6.0206 dB
        self.assertAlmostEqual(pl_10 - pl_5, 20.0 * math.log10(2.0), places=4)
        self.assertAlmostEqual(pl_10, 32.44 + 20.0 * math.log10(10.0) + 20.0 * math.log10(450.0), places=4)

    def test_fresnel_zone_radius_and_symmetry(self):
        f1_mid = fresnel_radius_m(5.0, 5.0)
        self.assertAlmostEqual(f1_mid, 40.81, places=2)
        self.assertAlmostEqual(0.6 * f1_mid, 24.49, places=2)
        self.assertAlmostEqual(fresnel_radius_m(3.0, 7.0), fresnel_radius_m(7.0, 3.0), places=9)

    def test_itu_p526_knife_edge_diffraction(self):
        self.assertAlmostEqual(float(itu_p526_knife_edge_loss_db(np.array([-1.0]))[0]), 0.0, places=6)
        # Grazing incidence (nu = 0) yields ~6.03 dB per ITU-R P.526 formula
        j0 = float(itu_p526_knife_edge_loss_db(np.array([0.0]))[0])
        self.assertAlmostEqual(j0, 6.03, places=2)
        nu_grid = np.linspace(0.0, 5.0, 51)
        j_grid = itu_p526_knife_edge_loss_db(nu_grid)
        self.assertTrue(np.all(np.diff(j_grid) > 0), "Diffraction loss must strictly increase for nu >= 0")

    def test_generate_plot_writes_valid_png(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_png = Path(tmpdir) / "tetra_test.png"
            generate_plot(str(out_png))
            self.assertTrue(out_png.exists())
            data = out_png.read_bytes()
            self.assertGreater(len(data), 10_000)
            self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))


if __name__ == "__main__":
    unittest.main()
