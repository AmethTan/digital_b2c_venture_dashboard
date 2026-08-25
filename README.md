# Simulating Venture Viability for Digital B2C Platforms: A Latin Hypercube Sampling Approach

**Live Dashboard:** [Access the Web App Here](https://digitalb2cventurelhsdashboard-uum-spac-internship.streamlit.app/)

This repository contains the Python-based simulation engine and interactive dashboard developed for Stratos Pinnacle Sdn Bhd as part of the SQQXK4988 Practicum (Decision Science, Universiti Utara Malaysia). 

The tool utilizes Latin Hypercube Sampling (LHS) and beta-PERT distributions to simulate 10,000 probabilistic market scenarios for new digital B2C ventures, allowing founders and consultants to stress-test unit economics and marketing budgets before deploying capital.

## Project Objectives
1. To identify key stochastic variables affecting digital B2C platforms
2. To develop a synthetic data generation framework using Latin Hypercube Sampling (LHS)
3. To construct a simulated interactive analytical dashboard
4. To test and validate the effectiveness of the LHS approach

## System Architecture

The simulation is built on a modular, decoupled architecture separating the mathematical engine from the user interface:

*   **`engine.py` (The Simulation Generator):** The Core backend utilizing `scipy.stats.qmc.LatinHypercube` to generate statistically independent arrays of uniformly distributed probabilities, mapped to real-world market boundaries via beta-PERT distributions.
*   **`metrics.py` (The Business & Statistical Aggregator):** Ingests raw simulated data and vectorizes the business physics equations (Gross Revenue, CPA, NCF, Runway) using Pandas. It also extracts macro-level boardroom intelligence (percentiles, survival probability, Spearman's rank sensitivity).
*   **`app.py` (The User Interface):** The Board controller built with Streamlit. It manages sidebar state inputs, triggers the execution of the Core engine, and renders the dataframes and metrics for user interaction.

## How to Use the Live Dashboard

1. Navigate to the [Live Dashboard](https://digitalb2cventurelhsdashboard-uum-spac-internship.streamlit.app/).
2. **Configure Deterministic Variables:** Use the sidebar sliders to input your Starting Capital, Fixed Monthly Burn, and Variable Cost Margin.
3. **Generate Scenarios:** Click the **Generate** button to create 10,000 simulated operational environments based on the LHS model.
4. **Calculate Business Physics:** Click the **Calculate** button to process the simulated scenarios through the financial equations and generate boardroom metrics.
5. **Export:** Use the provided download buttons to extract the raw simulated dataset and output metrics as CSV files for further analysis.

## Running the Dashboard Locally

If you wish to run the code on your local machine, follow these steps:

1. **Clone the repository:**
bash
   git clone [https://github.com/AmethTan/digital_b2c_venture_dashboard.git](https://github.com/AmethTan/digital_b2c_venture_dashboard.git)

2. Navigate to the directory:
bash
    cd digital_b2c_venture_dashboard

3. Install the required dependencies:
bash
    pip install -r requirements.txt

4. Launch the Streamlit app:
bash
    streamlit run app.py








   
