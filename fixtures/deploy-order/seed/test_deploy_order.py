import unittest
from deploy_order import deploy_order


class DeploymentOrderTests(unittest.TestCase):
    def test_independent_services(self):
        self.assertEqual(deploy_order({"web": [], "api": []}), ["api", "web"])
