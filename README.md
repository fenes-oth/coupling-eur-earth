# Coupling PyPSA-Eur and PyPSA-Earth

## Setting up

This repository couples PyPSA-Earth and PyPSA-Eur, to investigate common green hydrogen pathways for Europe and African countries.


### STEP 1: Clone repository

Clone the **coupling-eur-earth** repository

```
git clone git@github.com:fenes-oth/coupling-eur-earth.git
```

### STEP 2: Set up conda environment

First, change the directory to h2g-africa, then run `conda env create --file environment.yaml` to create the environment. Then, you need to activate it by using `conda activate coupling-eur-earth`.

### STEP3: Add input data manually

Download the `input` data folder from Zenodo (https://doi.org/10.5281/zenodo.20728792), and unzip it. Then, move the `input` folder to the root of the project. Note, it should not be `input/input/` but only `input`.

### STEP 4: Run the workflow

To couple PyPSA-Earth and PyPSA-Eur, run
```
snakemake -c1 solve_all_networks
```
which will trigger the rules `preprocess_networks`, `couple_eu_afr` and `solve_network`. as a prequesite, you manually need to include the networks to be coupled as defined in the rule `preprocess_networks` in the `Snakefile`. See [here](https://gitlab.oth-regensburg.de/EI/Labore/fenes/energiespeicher/h2g-africa/-/merge_requests/68#note_160526) on further information and the network files.
Subsequently, you can analyze the output in `notebooks/analyse-coupling.ipynb`.



## Further analysis of coupled networks

This readme specifies information on coupling PyPSA-Earth and PyPSA-Eur

### Preliminary remarks
- All graphics refer to 2050



### Notebook local_energy_prices.ipynb ###

- Ready for immediate use
- Focus on changes in local electricity prices due to coupling
- Results represent the LMP

- These graphics can be seen:
- Change in electricity price per export country (independence vs. partnership)
    - Values for partnership case are from the respective “lowest system cost” country pairs with an HVDC connection
- Change in electricity price per export country (independence vs. partnership) for each HVDC country pairing
- Comparison of average current price (2023-2025) with electricity price per export country (independence vs. partnership) for each HVDC country pairing (2050)
    - NOTE: Average current prices are real electricity prices for end customers



### Notebook sensitivity_analysis.ipynb ###

- Not ready for immediate use 
- Only initial considerations with dummy values
- Basic framework can be used for real values
- Interesting for illustrating interest rates

- These graphics can be seen:
- Heat map for comparing: For example, system costs and import costs
- Heat map for comparing: For example, system costs and interest rates



### Notebook fair_partnerships_new.ipynb ###

- Ready for immediate use
- Focus on energy balances across maximum generation capacity and domestic need 
- Overview and individual presentation for Morocco 
- Maximum export potential results exclusively from generation using solar and wind energy - Primary energy is set equal to final energy in this case 
- Domestic need is derived from final energy demand
- Domestic need includes, among other things, a 100% supply for the population 
- These graphics can be seen:
    - Maximum generation capacities (renewable energies) per export country, broken down by individual generation carriers
    - Comparison of domestic demand and maximum export potential per export country (additional comparison with final energy demand in Europe and Germany)
    - Comparison of domestic demand and maximum export potential in Morocco 



### Notebook analyse-coupling.ipynb ###

- Not ready for immediate use
- Focus on comparison of energy balance and (system) costs between Europe and Africa and the independence and partnership case 
- Currently still outdated values based on the old network structure 
- To use it, the new network structure must be implemented (see Notebook total_system_cost_all.ipynb)

- These graphics can be seen:
    - Comparison of electricity balance between the independence and partnership scenarios
    - Comparison of electricity balance between Europe and Africa (Partnership Effect)
    - Comparison of CAPEX between Europe and Africa (Partnership Effect)
    - Comparison of system costs between Europe and Africa
    - Comparison of system costs between the independence and partnership scenarios



### Notebook energy_links_data.ipynb ###

- Ready for immediate use
- Focus on transmission lines - recommended, all existing, and all planned 
- Recommended ones based on the country connections with the lowest system costs

- These graphics can be seen:
    - Marking of all selected export countries
    - Marking of all selected export and import countries
    - Marking of all selected export and import countries - zoomed out
    - Drawing of all scenarios for country connections
    - Drawing of the "best" scenarios for country connections, based on the lowest system costs 
    - Drawing of all existing and planned transmission lines btw North Africa and South Europa 



### Notebook total_system_cost_all.ipynb ###

- Ready for immediate use
- Partnership Case and Fair Partnership Case refer to the connection between the African country and the European country that results in the lowest system costs when combined.
- Focus on change of system cost and energy export based on the system costs

- These graphics can be seen:
    - Main graphic: Overview of all scenarios - based on the change of system costs
    - Exported Energy between Tunesia and european countries
    - Exported Energy between Algeria and european countries
    - Maximum and fair change in system costs in Algeria compared to the independent case
    - Maximum and fair change in system costs in Egypt compared to the independent case
    - Maximum and fair change in system costs in Morocco compared to the independent case
    - Maximum and fair change in system costs in Tunisia compared to the independent case

