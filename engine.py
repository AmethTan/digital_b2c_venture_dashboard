import pandas as pd
import numpy as np
from scipy.stats import qmc, beta

def parse_config(uploaded_file):
    """Reads the uploaded text file and extracts variables."""
    content = uploaded_file.getvalue().decode("utf-8")
    config = {}
    
    for line in content.split('\n'):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if '=' in line:
            key, value = line.split('=')
            key = key.strip()
            value = float(value.strip())
            
            if key == 'iterations':
                value = int(value)
            config[key] = value
            
    return config

def apply_pert(prob_array, a, m, b):
    """Applies PERT distribution."""
    alpha = 1 + 4 * ((m - a) / (b - a))
    beta_param = 1 + 4 * ((b - m) / (b - a))
    return a + (b - a) * beta.ppf(prob_array, alpha, beta_param)

def generate_lhs_samples(config):
    """Generates LHS dataset with Traffic instead of Fixed Costs."""
    iterations = config.get('iterations', 10000)
    
    bounds = {
        'V':   (config['V_min'], config['V_ml'], config['V_max']),
        'Cr':  (config['Cr_min'], config['Cr_ml'], config['Cr_max']),
        'AOV': (config['AOV_min'], config['AOV_ml'], config['AOV_max']),
        'CPA': (config['CPA_min'], config['CPA_ml'], config['CPA_max'])
    }
    
    sampler = qmc.LatinHypercube(d=4)
    lhs_probabilities = sampler.random(n=iterations)
    
    # PERT Mapping (Traffic is rounded to a whole number)
    sim_V = np.round(apply_pert(lhs_probabilities[:, 0], *bounds['V'])).astype(int)
    sim_Cr = apply_pert(lhs_probabilities[:, 1], *bounds['Cr'])
    sim_AOV = apply_pert(lhs_probabilities[:, 2], *bounds['AOV'])
    sim_CPA = apply_pert(lhs_probabilities[:, 3], *bounds['CPA'])
    
    dataset = pd.DataFrame({
        'Scenario ID': [f"{i+1:05d}" for i in range(iterations)],
        'Sim_Traffic': sim_V,
        'Sim_Conversion': sim_Cr,
        'Sim_AOV': sim_AOV,
        'Sim_CPA': sim_CPA
    })
    
    return dataset