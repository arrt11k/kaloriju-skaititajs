from django.test import SimpleTestCase

from tracker import kalorijas as k


class AprekinuTesti(SimpleTestCase):
    def test_kalorijas_no_gramiem(self):
        self.assertEqual(k.kcal_no_gramiem(372, 60), 223)
        self.assertEqual(k.kcal_no_gramiem(52, 150), 78)

    def test_sadedzinatas_kalorijas(self):
        # 9,8 MET * 80 kg * 0,5 h = 392
        self.assertEqual(k.sadedzinatas_kalorijas("skriesana", 30, 80), 392)

    def test_ieteicamais_merkis(self):
        # Vīrietis 80 kg, 180 cm, 30 g.: BMR = 1780; * 1,55 = 2759 -> 2750
        self.assertEqual(k.ieteicamais_merkis(80, 180, 30, "v", "videja"), 2750)

    def test_ieteicamais_udens(self):
        # 70 kg * 30 ml + 250 ml (viegla aktivitāte) = 2350 ml -> 9 glāzes po 250 ml
        self.assertEqual(k.ieteicamais_udens(70, "viegla"), 9)
        # Robežas: ne mazāk par 4 un ne vairāk par 16 glāzēm
        self.assertEqual(k.ieteicamais_udens(30, "maza"), 4)
        self.assertEqual(k.ieteicamais_udens(200, "augsta"), 16)
