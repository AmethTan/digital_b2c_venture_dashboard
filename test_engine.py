import pytest
import pandas as pd
from engine import generate_lhs_samples

# ==========================================
# TEST FIXTURE (Provides mock configuration)
# ==========================================
@pytest.fixture
def sample_config():
    """Provides a controlled configuration dictionary for testing."""
    return {
        'iterations': 500,
        'V_min': 20000.0, 'V_ml': 50000.0, 'V_max': 100000.0,
        'Cr_min': 0.015, 'Cr_ml': 0.028, 'Cr_max': 0.045,
        'AOV_min': 35.0, 'AOV_ml': 75.0, 'AOV_max': 150.0,
        'CPA_min': 15.0, 'CPA_ml': 35.0, 'CPA_max': 65.0
    }

# ==========================================
# 1. SHAPE AND DATA TYPE TEST
# ==========================================
def test_output_shape_and_types(sample_config):
    """Verifies the engine outputs the correct number of rows, columns, and data types."""
    df = generate_lhs_samples(sample_config)
    
    # Check row and column counts
    assert len(df) == sample_config['iterations'], "Did not generate correct number of rows."
    assert len(df.columns) == 5, "Dataframe does not have exactly 5 columns."
    
    # Check column names
    expected_cols = ['Scenario ID', 'Sim_Traffic', 'Sim_Conversion', 'Sim_AOV', 'Sim_CPA']
    assert list(df.columns) == expected_cols, "Column names do not match expected output."
    
    # Verify Traffic was properly rounded to integers (whole numbers)
    assert pd.api.types.is_integer_dtype(df['Sim_Traffic']) or df['Sim_Traffic'].dtype == 'int32' or df['Sim_Traffic'].dtype == 'int64', \
        "Traffic was not rounded to a whole number."

# ==========================================
# 2. BOUNDARY CONSTRAINTS TEST (PERT Logic)
# ==========================================
def test_boundary_constraints(sample_config):
    """Verifies that no simulated value ever breaks the user-defined Min/Max boundaries."""
    df = generate_lhs_samples(sample_config)
    
    # Traffic Bounds
    assert df['Sim_Traffic'].min() >= sample_config['V_min']
    assert df['Sim_Traffic'].max() <= sample_config['V_max']
    
    # Conversion Rate Bounds
    assert df['Sim_Conversion'].min() >= sample_config['Cr_min']
    assert df['Sim_Conversion'].max() <= sample_config['Cr_max']
    
    # AOV Bounds
    assert df['Sim_AOV'].min() >= sample_config['AOV_min']
    assert df['Sim_AOV'].max() <= sample_config['AOV_max']
    
    # CPA Bounds
    assert df['Sim_CPA'].min() >= sample_config['CPA_min']
    assert df['Sim_CPA'].max() <= sample_config['CPA_max']

# ==========================================
# 3. EXTREME ITERATION TEST
# ==========================================
def test_single_iteration():
    """Verifies the engine doesn't crash if the user only requests 1 iteration."""
    config = {
        'iterations': 1,
        'V_min': 10.0, 'V_ml': 20.0, 'V_max': 30.0,
        'Cr_min': 0.01, 'Cr_ml': 0.02, 'Cr_max': 0.03,
        'AOV_min': 10.0, 'AOV_ml': 20.0, 'AOV_max': 30.0,
        'CPA_min': 10.0, 'CPA_ml': 20.0, 'CPA_max': 30.0
    }
    
    df = generate_lhs_samples(config)
    assert len(df) == 1
    assert df.iloc[0]['Scenario ID'] == '00001'