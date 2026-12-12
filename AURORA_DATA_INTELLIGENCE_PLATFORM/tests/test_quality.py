import pandas as pd
from src.aurora.quality import profile_data, validate_schema

def test_profile_counts_rows_and_duplicates():
    df = pd.DataFrame({"id": [1, 1], "value": [2, 2]})
    profile = profile_data(df)
    assert profile["row_count"] == 2
    assert profile["duplicate_rows"] == 1

def test_schema_validation():
    df = pd.DataFrame({"a": [1]})
    assert validate_schema(df, ["a"]) is True
