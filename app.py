import streamlit as st
import pandas as pd
import io
import zipfile
from engine import parse_config, generate_lhs_samples
from metrics import calculate_business_model, calculate_aggregated_metrics

# ---------------------------------------------------------
# PAGE SETUP
# ---------------------------------------------------------
st.set_page_config(page_title="B2C Venture Viability", layout="wide")
st.title("Digital B2C Venture Viability Dashboard v2")

# ---------------------------------------------------------
# SESSION STATE (App Memory)
# ---------------------------------------------------------
if 'config' not in st.session_state:
    st.session_state.config = None
if 'raw_data' not in st.session_state:
    st.session_state.raw_data = None
if 'calculated_data' not in st.session_state:
    st.session_state.calculated_data = None
if 'metrics' not in st.session_state:
    st.session_state.metrics = None

# ---------------------------------------------------------
# SIDEBAR (User Defined Deterministic Variables)
# ---------------------------------------------------------
st.sidebar.header("Operational Parameters")
starting_capital = st.sidebar.number_input("Starting Capital (RM)", min_value=0, value=200000, step=10000)
fixed_burn = st.sidebar.number_input("Fixed Monthly Burn (RM)", min_value=0, value=45000, step=1000)
# Display as a percentage (0 to 100) in the UI
vc_margin_pct = st.sidebar.slider("Variable Cost per Unit (% of AOV)", min_value=0, max_value=100, value=40, step=1, format="%d%%")
# Convert to decimal for the math engine
vc_margin = vc_margin_pct / 100.0

st.sidebar.divider()

# Traffic Toggle Logic
st.sidebar.subheader("Traffic / Demand")
use_sim_traffic = st.sidebar.checkbox("Simulate Traffic (Use Config File)", value=True)
# This box disables itself if the checkbox above is ticked
traffic_input = st.sidebar.number_input("Fixed Target Traffic", min_value=0, value=50000, step=1000, disabled=use_sim_traffic)

st.sidebar.divider()

# Marketing Toggle Logic
st.sidebar.subheader("Marketing Cost")
use_sim_marketing = st.sidebar.checkbox("Simulate Marketing (Performance Based)", value=True)
# This box disables itself if the checkbox above is ticked
marketing_budget = st.sidebar.number_input("Fixed Marketing Budget (RM)", min_value=0, value=20000, step=1000, disabled=use_sim_marketing)


# ---------------------------------------------------------
# 1. CONFIGURATION & GENERATION
# ---------------------------------------------------------
st.subheader("1. Configuration")
uploaded_file = st.file_uploader("Upload Model Configuration (.txt)", type=["txt"])

if uploaded_file is not None:
    st.session_state.config = parse_config(uploaded_file)
else:
    st.session_state.config = None

generate_disabled = st.session_state.config is None

if st.button("Generate", disabled=generate_disabled):
    with st.spinner("Simulation in process..."):
        st.session_state.raw_data = generate_lhs_samples(st.session_state.config)
        st.session_state.calculated_data = None 
        st.session_state.metrics = None
    st.toast("Sampling complete")

# ---------------------------------------------------------
# 2. CALCULATION
# ---------------------------------------------------------
st.subheader("2. Run Calculations")
calc_disabled = st.session_state.raw_data is None

if st.button("Calculate", disabled=calc_disabled):
    with st.spinner("Calculating business outcomes..."):
        # Pass all the new sidebar variables into the math engine
        st.session_state.calculated_data = calculate_business_model(
            st.session_state.raw_data, 
            starting_capital, 
            fixed_burn, 
            traffic_input, 
            marketing_budget, 
            vc_margin, 
            use_sim_traffic, 
            use_sim_marketing
        )
        st.session_state.metrics = calculate_aggregated_metrics(st.session_state.calculated_data)
    st.success("Calculation completed. Your sample data is ready.")

# ---------------------------------------------------------
# 3. DISPLAY & DOWNLOAD
# ---------------------------------------------------------
if st.session_state.calculated_data is not None and st.session_state.metrics is not None:
    st.subheader("3. Simulation Results")
    
    st.write("### Sample Data (First 100 Iterations)")
    st.dataframe(st.session_state.calculated_data.head(100))
    
    st.write("### Boardroom Metrics")
    col1, col2 = st.columns(2)
    with col1:
        st.write("**Probability of Survival**")
        st.dataframe(st.session_state.metrics['survival'], hide_index=True)
        st.write("**Sensitivity Analysis (Spearman Rank)**")
        st.dataframe(st.session_state.metrics['sensitivity'], hide_index=True)
    with col2:
        st.write("**Net Cash Flow Percentiles**")
        st.dataframe(st.session_state.metrics['percentiles'], hide_index=True)
        
    st.write("**Aggregated Statistics**")
    st.dataframe(st.session_state.metrics['aggregations'])

    # --- ZIP FILE PREPARATION ---
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zip_file:
        zip_file.writestr("simulated_sample_data.csv", st.session_state.calculated_data.to_csv(index=False))
        
        metrics_text = "SURVIVAL PROBABILITIES\n"
        metrics_text += st.session_state.metrics['survival'].to_csv(index=False)
        metrics_text += "\nSENSITIVITY ANALYSIS\n"
        metrics_text += st.session_state.metrics['sensitivity'].to_csv(index=False)
        metrics_text += "\nPERCENTILES\n"
        metrics_text += st.session_state.metrics['percentiles'].to_csv(index=False)
        metrics_text += "\nAGGREGATIONS\n"
        metrics_text += st.session_state.metrics['aggregations'].to_csv()
        
        zip_file.writestr("output_metrics.csv", metrics_text)
        
    def download_callback():
        st.toast("Download completed.")

    st.download_button(
        label="Download CSV",
        data=buf.getvalue(),
        file_name="B2C_Venture_Simulation_Results.zip",
        mime="application/zip",
        on_click=download_callback
    )