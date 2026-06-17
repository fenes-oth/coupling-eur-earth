import numpy as np
import pandas as pd
import pypsa
import xarray as xr
import logging


def remove_links_for_region(n: pypsa.Network):
    """Remove specific links if region is 'afr'"""

    n.remove("Link", n.links[n.links.carrier == "CO2 pipeline"].index)


def solve_network(n: pypsa.Network):
    """Solve the network

    Parameters
    ----------
    n : pypsa.Network
        Network to solve

    Returns
    -------
    pypsa.Network
        Solved network
    """

    solver_name = snakemake.config["solver"]["name"]
    options = snakemake.config["solver_options"][snakemake.config["solver"]["options"]]

    print("solving model")
    n.optimize(
        n.snapshots,
        solver_name=solver_name,
        solver_options=options
    )
    # , "barHomogeneous":1, "FeasibilityTol": 1.e-5,
    print("network was solved succesfully")

    return n


def get_unique_country_a_from_csv(path):
    df = pd.read_csv(path)
    return set(str(c) for c in df["country_a"].unique())


def get_country_a_from_scenarios(s):
    # Only parse if scenarios is a long string (contains 'country_a~')
    if isinstance(s, str) and "country_a~" in s:
        from couple_eu_afr import parse_scenario

        country_a, _, _ = parse_scenario(s)
        return country_a
    # Otherwise, return None (do not remove links)
    return None



logging.basicConfig(level=logging.ERROR)  # global default (optional)



if __name__ == "__main__":
    if "snakemake" not in globals():
        from helper import mock_snakemake

        snakemake = mock_snakemake(
            "solve_network",
            #scenarios="country_a~dz/country_e~es/carrier~electricity",
            scenarios="tn",
        )

    n = pypsa.Network(snakemake.input.network)

    # Get allowed country_a from scenarios CSV
    allowed_country_a = get_unique_country_a_from_csv(snakemake.input.scenarios)
    country_a = get_country_a_from_scenarios(snakemake.wildcards.scenarios)

    # Remove links only if country_a is in allowed_country_a and scenarios is a long string
    if country_a and country_a in allowed_country_a:
        remove_links_for_region(n)

    # Solve network
    n = solve_network(n)

    n.export_to_netcdf(snakemake.output.network)
