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

    def test_alkohols_un_cigaretes(self):
        # 500 ml alus 5%: 500 * 0,05 * 0,789 = 19,7 g etanola = 2 vienības, 138 kcal
        g = k.etanols_gramos(500, 5)
        self.assertEqual(g, 19.7)
        kops = k.kaitigo_kopsavilkums(3, g)
        self.assertEqual(kops["alkohola_vienibas"], 2.0)
        self.assertEqual(kops["alkohola_kcal"], 138)
        self.assertEqual(kops["dzives_minutes"], 60)
