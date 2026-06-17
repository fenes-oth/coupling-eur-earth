import numpy as np
import pandas as pd
import pypsa
from helper import load_costs
from geopy.distance import geodesic
import re


def parse_scenario(s):
    """Extract country_a, country_e, carrier from scenario string or set."""
    if isinstance(s, set):
        s = next(iter(s))  # get the first (and only) element from the set
    # s_clean = s.strip("{}'")
    match = re.search(r"country_a~(.*?)/country_e~(.*?)/carrier~(.*)", s)
    if match:
        return match.group(1), match.group(2), match.group(3)
    else:
        raise ValueError(f"Could not parse scenario string: {s}")


def merge_networks(n_a: pypsa.Network, n_e: pypsa.Network):
    """See details on the `n.merge()` function on the [release notes](https://pypsa.readthedocs.io/en/latest/references/release-notes.html#pypsa-0-28-0-8th-may-2024): "The function requires disjunct component indices and identical snapshots and snapshot weightings"

    Parameters
    ----------
    n_a : pypsa.Network
        _description_
    n_e : pypsa.Network
        _description_

    Returns
    -------
    _type_
        _description_
    """

    n = n_e.merge(n_a)

    return n


def add_single_link(
    n, costs, bus0, bus1, carrier, tech
):  # to calculate the distance btw. two countries for add_transport_options()
    coord0 = (
        n.buses.loc[bus0, "y"],
        n.buses.loc[bus0, "x"],
    )  # till now there are no lon and lat values
    coord1 = (n.buses.loc[bus1, "y"], n.buses.loc[bus1, "x"])
    distance_km = geodesic(coord0, coord1).km

    # Basic investment costs per km
    capital_cost = costs.loc[tech, "capital_cost"] * distance_km

    # If HVDC, add additional inverter pair
    if "HVDC" in tech:
        capital_cost += costs.loc["HVDC inverter pair", "capital_cost"]

    marginal_cost = costs.loc[tech, "marginal_cost"]  # depending on the tech
    efficiency = costs.loc[tech, "efficiency"]

    n.add(
        "Link",
        f"{carrier} {bus0} to {bus1}",
        bus0=bus0,
        bus1=bus1,
        p_nom_extendable=True,
        efficiency=efficiency,
        capital_cost=capital_cost,
        marginal_cost=marginal_cost,
        carrier=carrier,
    )

    n.add(
        "Link",
        f"{carrier} {bus1} to {bus0}",
        bus0=bus1,
        bus1=bus0,
        p_nom_extendable=True,
        efficiency=costs.loc[tech, "efficiency"],
        capital_cost=capital_cost,
        marginal_cost=marginal_cost,
        carrier=carrier,
    )


def add_transport_options(n: pypsa.Network, costs):

    bus_country_e_name = {
        "fr": "FR0 0", 
        "es": "ES6 0", 
        "gr": "GR0 0", 
        "it": "IT0 0", 
    }

    bus_country_a_name = {
        "dz": "DZ.10_1_AC",
        "ma": "MA.12_1_AC",
        "eg": "EG.2_1_AC", #bevore it was EG.16_1_AC // changed on 18.11.25
        "tn": "TN.1_1_AC", #beavore it was TN_22_1_AC // changed on 18.11.25
    }

    carrier_name = {
        "electricity": "DC-trade",
        "hydrogen": "H2 pipeline",
    }

    technology_name = {
        "electricity": "HVDC submarine",
        "hydrogen": "H2 (g) submarine pipeline",
    }

    add_single_link(
        n,
        costs,
        bus_country_a_name[country_a],
        bus_country_e_name[country_e],
        carrier_name[carrier],
        technology_name[carrier],
    )  

    return n



if __name__ == "__main__":
    if "snakemake" not in globals():
        from helper import mock_snakemake

        snakemake = mock_snakemake(
            "couple_eu_afr",
            scenarios="country_a~dz/country_e~es/carrier~electricity",
        )

    country_a, country_e, carrier = parse_scenario(snakemake.wildcards.scenarios)

    # Note: when debugging, append ../ to the path
    country_a_path = "res/coupling/prenetworks/" + country_a + ".nc"

    n_e = pypsa.Network(snakemake.input.eur)
    n_a = pypsa.Network(country_a_path)
    Nyears = n_e.snapshot_weightings.objective.sum() / 8760.0  # jahresgewichtung

    costs = load_costs(
        snakemake.input.tech_costs,
        snakemake.params.costs,
        snakemake.params.electricity,
        Nyears,
    )
    n = merge_networks(n_a, n_e)

    n = add_transport_options(n, costs)

    n.export_to_netcdf(snakemake.output.coupled)
