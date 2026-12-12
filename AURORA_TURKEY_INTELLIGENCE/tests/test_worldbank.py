from src.aurora_turkey.worldbank import INDICATORS

def test_indicator_catalog():
    assert "SP.POP.TOTL" in INDICATORS
    assert "NY.GDP.MKTP.CD" in INDICATORS
