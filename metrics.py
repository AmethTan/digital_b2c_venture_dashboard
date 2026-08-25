import pandas as pd
import numpy as np
from scipy.stats import spearmanr

def calculate_business_model(simulated_data, capital, fixed_burn, traffic_input, marketing_budget, vc_margin, use_sim_traffic, use_sim_marketing):
    df = simulated_data.copy()
    
    # 1. Traffic Logic
    if use_sim_traffic:
        actual_traffic = df['Sim_Traffic']
        df['Current Targeted Total Traffic'] = "Simulated"
    else:
        actual_traffic = traffic_input
        df['Current Targeted Total Traffic'] = traffic_input
        
    total_conversions = actual_traffic * df['Sim_Conversion']

    # 2. Record standard deterministic inputs
    df['Current Starting Capital'] = capital
    df['Current Variable Cost per Unit'] = vc_margin
    df['Current Fixed Monthly Burn'] = fixed_burn
    
    # 3. Calculate Revenue
    df['Out_Revenue'] = total_conversions * df['Sim_AOV']
    
    # 4. Marketing Logic & CPA Column Naming
    if use_sim_marketing:
        actual_marketing_cost = df['Sim_CPA'] * total_conversions
        df['Current Marketing Budget'] = "Simulated"
    else:
        actual_marketing_cost = marketing_budget
        df['Current Marketing Budget'] = marketing_budget
        # Create the new Out_CPA column and drop the simulated one
        df['Out_CPA'] = marketing_budget / total_conversions
        df.drop(columns=['Sim_CPA'], inplace=True)
        
    # 5. Calculate Total Cost & NCF
    vc_per_order = df['Sim_AOV'] * vc_margin
    df['Out_Total_Cost'] = (vc_per_order * total_conversions) + actual_marketing_cost + fixed_burn
    df['Out_Net_Cash_Flow'] = df['Out_Revenue'] - df['Out_Total_Cost']
    
    # 6. Calculate Runway
    df['Out_Runway_Months'] = np.where(df['Out_Net_Cash_Flow'] < 0, capital / np.abs(df['Out_Net_Cash_Flow']), 999.0)
    
    # 7. Dynamic Column Rearrangement
    cols = ['Scenario ID', 'Current Starting Capital', 'Current Fixed Monthly Burn', 
            'Current Targeted Total Traffic', 'Current Marketing Budget', 'Current Variable Cost per Unit']
    
    if use_sim_traffic:
        cols.append('Sim_Traffic')
        
    cols.extend(['Sim_Conversion', 'Sim_AOV'])
    
    if use_sim_marketing:
        cols.append('Sim_CPA')
    else:
        cols.append('Out_CPA')
        
    cols.extend(['Out_Revenue', 'Out_Total_Cost', 'Out_Net_Cash_Flow', 'Out_Runway_Months'])
    
    df = df[cols].round(2)
    return df

def calculate_aggregated_metrics(calculated_data):
    """Calculates boardroom statistics."""
    # 1. Basic Aggregations
    cols_to_agg = [c for c in calculated_data.columns if c.startswith('Sim_') or c.startswith('Out_')]
    agg_df = calculated_data[cols_to_agg].agg(['mean', 'median', 'min', 'max']).T
    agg_df = agg_df.round(2)
    
    # 2. Probability of Survival 
    total = len(calculated_data)
    profitable = len(calculated_data[calculated_data['Out_Net_Cash_Flow'] >= 0])
    survive_6m = len(calculated_data[calculated_data['Out_Runway_Months'] >= 6])
    
    survival_df = pd.DataFrame({
        'Metric': ['Probability of Immediate Profitability', 'Probability of 6+ Months Runway'],
        'Probability': [f"{(profitable/total)*100:.2f}%", f"{(survive_6m/total)*100:.2f}%"]
    })
    
    # 3. Sensitivity Analysis (Spearman Rank)
    # Only test variables that actually exist in the final dataframe
    sim_cols = [c for c in ['Sim_Traffic', 'Sim_Conversion', 'Sim_AOV', 'Sim_CPA'] if c in calculated_data.columns]
    
    correlations = []
    for col in sim_cols:
        corr, _ = spearmanr(calculated_data[col], calculated_data['Out_Net_Cash_Flow'])
        correlations.append(corr)
        
    sensitivity_df = pd.DataFrame({
        'Variable': sim_cols,
        'Correlation with NCF': correlations
    }).sort_values(by='Correlation with NCF', ascending=False)
    sensitivity_df['Correlation with NCF'] = sensitivity_df['Correlation with NCF'].round(3)
    
    # 4. Percentile Extraction
    percentiles = [0.05, 0.25, 0.50, 0.75, 0.95]
    ncf_percentiles = calculated_data['Out_Net_Cash_Flow'].quantile(percentiles).round(2)
    percentile_df = pd.DataFrame({
        'Percentile': ['5th (Absolute Worst Case)', '25th', '50th (Median Realistic)', '75th', '95th (Best Case)'],
        'Net Cash Flow (RM)': ncf_percentiles.values
    })
    
    return {
        'aggregations': agg_df,
        'survival': survival_df,
        'sensitivity': sensitivity_df,
        'percentiles': percentile_df
    }