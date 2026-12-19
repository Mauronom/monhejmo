from domain import FontMoviments
from infra import RepositoriMovimentsNorma43


def test_norma43_compleix_el_port():
    assert issubclass(RepositoriMovimentsNorma43, FontMoviments)
    assert FontMoviments.__abstractmethods__ == {"llegir"}


# --- Lector dels fitxers .n43 -----------------------------------------------

from datetime import date
from decimal import Decimal


def _repositori(tmp_path, moviments_per_fitxer):
    """Cada fitxer conté les tuples (data, concepte, import, saldo) que es donen, sense passar pel parser."""
    for nom in moviments_per_fitxer:
        (tmp_path / nom).write_text("")
    return RepositoriMovimentsNorma43(llegir_fitxer=lambda path: moviments_per_fitxer[path.name])


def _resum(moviments):
    return [(m.data, m.concepte, m.import_, m.balance, m.banc) for m in moviments]


def test_el_banc_es_el_nom_del_fitxer_fins_al_primer_guio_baix(tmp_path):
    repo = _repositori(tmp_path, {
        "bancu.n43": [(date(2026, 3, 1), "NOMINA", "1000", "1000")],
        "bancd_2026-04.n43": [(date(2026, 4, 2), "LLUM", "-40", "460")],
        "notes.txt": [(date(2026, 4, 3), "NO ES LLEGEIX", "-1", "0")],
    })

    assert _resum(repo.llegir(tmp_path)) == [
        (date(2026, 3, 1), "NOMINA", Decimal("1000"), Decimal("1000"), "bancu"),
        (date(2026, 4, 2), "LLUM", Decimal("-40"), Decimal("460"), "bancd"),
    ]


def test_els_moviments_que_surten_en_diversos_fitxers_del_mateix_banc_es_compten_un_cop(tmp_path):
    repo = _repositori(tmp_path, {
        "bancu.n43": [(date(2026, 3, 1), "NOMINA", "1000", "1000"),
                      (date(2026, 3, 5), "SUPER", "-50", "950")],
        "bancu_2.n43": [(date(2026, 3, 5), "SUPER", "-50", "950"),
                        (date(2026, 3, 9), "GAS", "-30", "920")],
    })

    assert _resum(repo.llegir(tmp_path)) == [
        (date(2026, 3, 1), "NOMINA", Decimal("1000"), Decimal("1000"), "bancu"),
        (date(2026, 3, 5), "SUPER", Decimal("-50"), Decimal("950"), "bancu"),
        (date(2026, 3, 9), "GAS", Decimal("-30"), Decimal("920"), "bancu"),
    ]


def test_dos_moviments_iguals_el_mateix_dia_es_mantenen_si_el_saldo_es_diferent(tmp_path):
    repo = _repositori(tmp_path, {
        "bancu.n43": [(date(2026, 3, 5), "CAFE", "-2", "98"),
                      (date(2026, 3, 5), "CAFE", "-2", "96")],
    })

    assert len(repo.llegir(tmp_path)) == 2


def test_el_mateix_moviment_en_bancs_diferents_no_es_un_duplicat(tmp_path):
    repo = _repositori(tmp_path, {
        "bancu.n43": [(date(2026, 3, 5), "TRASPAS", "100", "100")],
        "bancd.n43": [(date(2026, 3, 5), "TRASPAS", "100", "100")],
    })

    assert len(repo.llegir(tmp_path)) == 2


def test_un_moviment_repetit_dins_un_fitxer_es_mante_encara_que_surti_en_un_altre(tmp_path):
    # Càrrec, devolució i el mateix càrrec: el saldo torna a ser el mateix
    carrec = (date(2026, 3, 5), "BOTIGA", "-12", "88")
    devolucio = (date(2026, 3, 5), "BOTIGA", "12", "100")
    repo = _repositori(tmp_path, {
        "bancu.n43": [carrec, devolucio, carrec],
        "bancu_2.n43": [carrec, devolucio, carrec, (date(2026, 3, 9), "GAS", "-30", "58")],
    })

    assert [m.import_ for m in repo.llegir(tmp_path)] == [Decimal(-12), Decimal(12), Decimal(-12), Decimal(-30)]
