from datetime import date
from decimal import Decimal
from infra.lector_norma43 import llegir_norma43


def _capcalera(saldo_centims, signe="2"):
    # 11 + banc + oficina + compte + data inici + data fi + signe + saldo inicial + divisa + mode + nom
    return f"11{'1234'}{'5678'}{'0000000001'}260301260331{signe}{saldo_centims:014d}978" + "3" + "TITULAR INVENTAT"


def _moviment(data, signe, centims):
    # 22 + lliure + oficina + data operació + data valor + concepte comú + propi + signe + import + document + referències
    return f"22    5678{data}{data}01000{signe}{centims:014d}0000000000" + "REF1      REF2"


def _info(text):
    return "2301" + text


FINAL = ["33123456780000000001000000000000000000000000000000000000002000000000100000978",
         "88999999999999999999000001"]


def test_llegeix_data_concepte_import_i_saldo_acumulat_des_del_saldo_inicial():
    text = "\n".join([_capcalera(100000),
                      _moviment("260305", "1", 2550), _info("COMPRA SUPER      INVENTAT"),
                      _moviment("260310", "2", 120000), _info("NOMINA"), _info("SEGONA LINIA"),
                      *FINAL])

    assert llegir_norma43(text) == [
        (date(2026, 3, 5), "COMPRA SUPER INVENTAT", Decimal("-25.50"), Decimal("974.50")),
        (date(2026, 3, 10), "NOMINA", Decimal("1200.00"), Decimal("2174.50")),
    ]


def test_el_saldo_inicial_pot_ser_negatiu():
    text = "\n".join([_capcalera(5000, signe="1"), _moviment("260305", "2", 10000), _info("INGRES")])

    assert llegir_norma43(text)[0][3] == Decimal("50.00")


def test_cada_compte_del_fitxer_comenca_pel_seu_saldo_inicial():
    text = "\n".join([_capcalera(100000), _moviment("260305", "1", 1000), _info("A"),
                      _capcalera(50000), _moviment("260306", "1", 1000), _info("B")])

    assert [saldo for *_, saldo in llegir_norma43(text)] == [Decimal("990.00"), Decimal("490.00")]


def test_un_moviment_sense_informacio_addicional_fa_servir_les_referencies_com_a_concepte():
    text = "\n".join([_capcalera(0), _moviment("260305", "1", 1000)])

    assert llegir_norma43(text)[0][1] == "REF1 REF2"
