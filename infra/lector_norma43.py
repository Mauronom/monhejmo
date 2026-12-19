from datetime import date
from decimal import Decimal

CAPCALERA, MOVIMENT, INFORMACIO_ADDICIONAL = "11", "22", "23"


def _data(text):
    """De "AAMMDD" a date."""
    return date(2000 + int(text[0:2]), int(text[2:4]), int(text[4:6]))


def _quantitat(signe, text):
    """Els imports del Norma 43 són en cèntims; el signe "1" és un càrrec i el "2", un abonament."""
    return (1 if signe == "2" else -1) * Decimal(text) / Decimal(100)


def _concepte(text):
    return text.replace('      ', ' ').strip()


def llegir_norma43(text):
    """
    Les tuples (data, concepte, import, saldo) dels moviments d'un text en format Norma 43.
    El saldo s'acumula des del saldo inicial de la capçalera de cada compte. El concepte és la
    primera línia d'informació addicional del moviment o, si no en té, les seves referències.
    """
    moviments = []  # Llistes [data, concepte, import, saldo, té informació addicional]
    saldo = Decimal(0)
    for linia in text.splitlines():
        tipus = linia[0:2]
        if tipus == CAPCALERA:
            saldo = _quantitat(linia[32:33], linia[33:47])
        elif tipus == MOVIMENT:
            import_ = _quantitat(linia[27:28], linia[28:42])
            saldo += import_
            moviments.append([_data(linia[10:16]), _concepte(linia[52:]), import_, saldo, False])
        elif tipus == INFORMACIO_ADDICIONAL and moviments and not moviments[-1][4]:
            moviments[-1][1] = _concepte(linia[4:])
            moviments[-1][4] = True
    return [tuple(m[:4]) for m in moviments]
