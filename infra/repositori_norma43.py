from collections import Counter
from pathlib import Path
from domain import Moviment, FontMoviments


def _llegir_fitxer_n43(path):
    """Les tuples (data, concepte, import, saldo) d'un fitxer Norma 43, amb norma43parser."""
    from norma43parser import Norma43Parser, DateFormat
    parser = Norma43Parser(DateFormat.ENGLISH)  # Utilitza AAAAMMDD
    with open(path, "r", encoding="latin-1", errors="ignore") as f:
        doc = parser.parse(f.read())
    return [(line.transaction_date,
             line.extra_information[0].replace('      ', ' ').strip(),
             line.amount,
             line.balance)
            for account in doc.accounts for line in account.movement_lines]


class RepositoriMovimentsNorma43(FontMoviments):
    """
    Font de moviments que llegeix els fitxers Norma 43 (.n43) del directori, amb noms
    <banc>.n43 o <banc>_<el que sigui>.n43: el banc és el nom del fitxer fins al primer "_".
    Un moviment que surt en diversos fitxers del mateix banc (mateixa data, concepte, import
    i saldo) es compta un sol cop. Si un fitxer el té repetit (un càrrec, la devolució i el
    mateix càrrec deixen el mateix saldo), es compta tantes vegades com el fitxer on més surt.
    """

    def __init__(self, llegir_fitxer=_llegir_fitxer_n43):
        self._llegir_fitxer = llegir_fitxer

    def llegir(self, directori):
        acceptats, moviments = Counter(), []
        fitxers = sorted(p for p in Path(directori).iterdir() if p.suffix.lower() == ".n43")
        for path in fitxers:
            banc = path.stem.split("_")[0]
            en_aquest_fitxer = Counter()
            for data, concepte, import_, saldo in self._llegir_fitxer(path):
                moviment = Moviment(data, concepte, import_, saldo, banc)
                clau = (banc, moviment.data, moviment.concepte, moviment.import_, moviment.balance)
                en_aquest_fitxer[clau] += 1
                if en_aquest_fitxer[clau] > acceptats[clau]:
                    moviments.append(moviment)
            acceptats |= en_aquest_fitxer
        return sorted(moviments, key=lambda m: m.data)
