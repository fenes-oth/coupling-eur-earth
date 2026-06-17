import os
from shutil import copyfile, move
from scripts.helper import retrieve_data, rename_file
from snakemake.utils import Paramspace
import pandas as pd
import yaml

configfile: "config.yaml"

# Read scenario definitions to construct wildcard and instance patterns from them
coupling_scenarios = Paramspace(pd.read_csv("scenarios/coupling_scenarios.csv", dtype=str))

wildcard_constraints:
    ll="[a-z0-9\.]+",
    simpl="[a-zA-Z0-9]*|all",
    clusters="[0-9]+m?|all",
    opts="[-+a-zA-Z0-9]*",
    sopts="[-+a-zA-Z0-9\.\s]*",
    discountrate="[-+a-zA-Z0-9\.\s]*",

rule retrieve_cost_data:
    params:
        version=config['costs']['version'],
    output:
        costs="res/costs_{cost_year}.csv",
    resources:
        mem_mb=1000,
    retries: 2
    script:
        "scripts/retrieve_cost_data.py"

rule preprocess_networks:
    input:
        afr = "input/coupling/pypsa-earth/{country_a}/{country_a}.nc", 
        eur = "input/coupling/pypsa-eur/eur.nc",
    output:
        afr = "res/coupling/prenetworks/{country_a}.nc",
    script:
        "scripts/preprocess_networks.py"

rule move_eur:
    input:
        eur = "input/coupling/pypsa-eur/eur.nc",
    output:
        eur = "res/coupling/prenetworks/eur.nc",
    shell:
        """
        cp {input.eur} {output.eur}
        """

rule couple_eu_afr:
    params:
        costs=config["costs"],
        electricity=config["electricity"],
    input:
        eur = "input/coupling/pypsa-eur/eur.nc",
        # For workflow to work
        afr =  expand("res/coupling/prenetworks/{country_a}.nc", country_a=coupling_scenarios["country_a"].unique()),
        tech_costs = "res/costs_2030.csv"#to do add flexible years
    output:
        coupled = "res/coupling/prenetworks/{scenarios}.nc",
    script:
        "scripts/couple_eu_afr.py"

rule solve_network:
    input:
        network = "res/coupling/prenetworks/{scenarios}.nc",
        scenarios = "scenarios/coupling_scenarios.csv"
    output:
        network = "res/coupling/postnetworks/{scenarios}.nc",
    script:
        "scripts/solve_network.py"


rule solve_all_networks:
    input:
        # Combined networks
        expand("res/coupling/postnetworks/{scenarios}.nc", scenarios=coupling_scenarios.instance_patterns),
        # European network only
        "res/coupling/postnetworks/eur.nc",
        # African networks only
        expand("res/coupling/postnetworks/{country_a}.nc", country_a=coupling_scenarios["country_a"].unique()),

