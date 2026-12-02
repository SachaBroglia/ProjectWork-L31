from utils import formatta_euro


def test_formatta_euro_intero():
    assert formatta_euro(1000) == "1.000,00 €"


def test_formatta_euro_decimale():
    assert formatta_euro(67.71) == "67,71 €"


def test_formatta_euro_importo_elevato():
    assert formatta_euro(478483.01) == "478.483,01 €"


def test_formatta_euro_zero():
    assert formatta_euro(0) == "0,00 €"
