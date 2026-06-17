from typing import Any

import numpy as np
import pandas as pd
import pypsa


def update_indices(n_a: pypsa.Network):
    """
    Update the indices and names in the given PyPSA network to avoid conflicts and ensure uniqueness.
    This function performs the following updates:
    1. Appends "-africa" to the indices of carriers and lines to avoid conflicts.
    2. Renames specific buses to include "-africa" in their names.
    3. Updates the bus names in links to reflect the new bus names.
    4. Renames overlapping links by appending "-africa" to their indices.
    5. Renames overlapping stores by appending "-africa" to their indices.
    Parameters:
    n_a (pypsa.Network): The PyPSA network to be updated.
    Returns:
    pypsa.Network: The updated PyPSA network with modified indices and names.
    """

    # Avoid same indices
    n_a.carriers.index = n_a.carriers.index + "-africa"
    n_a.lines.index = n_a.lines.index + "-africa"

    # Replace bus name
    n_a.buses = n_a.buses.rename(index={"co2 atmosphere": "co2 atmosphere-africa"})
    n_a.buses = n_a.buses.rename(
        index={"process emissions": "process emissions-africa"}
    )
    n_a.buses = n_a.buses.rename(index={"co2 stored": "co2 stored-africa"})
    n_a.buses = n_a.buses.rename(
        index={"solid biomass for industry": "solid biomass for industry-africa"}
    )

    # Replace buses in links
    n_a.links[n_a.links.bus0 == "co2 atmosphere"] = n_a.links[
        n_a.links.bus0 == "co2 atmosphere"
    ].replace("co2 atmosphere", "co2 atmosphere-africa")
    n_a.links[n_a.links.bus1 == "co2 atmosphere"] = n_a.links[
        n_a.links.bus1 == "co2 atmosphere"
    ].replace("co2 atmosphere", "co2 atmosphere-africa")
    n_a.links[n_a.links.bus2 == "co2 atmosphere"] = n_a.links[
        n_a.links.bus2 == "co2 atmosphere"
    ].replace("co2 atmosphere", "co2 atmosphere-africa")
    n_a.links[n_a.links.bus3 == "co2 atmosphere"] = n_a.links[
        n_a.links.bus3 == "co2 atmosphere"
    ].replace("co2 atmosphere", "co2 atmosphere-africa")
    n_a.links[n_a.links.bus4 == "co2 atmosphere"] = n_a.links[
        n_a.links.bus4 == "co2 atmosphere"
    ].replace("co2 atmosphere", "co2 atmosphere-africa")

    # Replace buses in links
    n_a.links[n_a.links.bus0 == "co2 stored"] = n_a.links[
        n_a.links.bus0 == "co2 stored"
    ].replace("co2 stored", "co2 stored-africa")
    n_a.links[n_a.links.bus1 == "co2 stored"] = n_a.links[
        n_a.links.bus1 == "co2 stored"
    ].replace("co2 stored", "co2 stored-africa")
    n_a.links[n_a.links.bus2 == "co2 stored"] = n_a.links[
        n_a.links.bus2 == "co2 stored"
    ].replace("co2 stored", "co2 stored-africa")
    n_a.links[n_a.links.bus3 == "co2 stored"] = n_a.links[
        n_a.links.bus3 == "co2 stored"
    ].replace("co2 stored", "co2 stored-africa")
    n_a.links[n_a.links.bus4 == "co2 stored"] = n_a.links[
        n_a.links.bus4 == "co2 stored"
    ].replace("co2 stored", "co2 stored-africa")

    n_a.links[n_a.links.bus0 == "solid biomass for industry"] = n_a.links[
        n_a.links.bus0 == "solid biomass for industry"
    ].replace("solid biomass for industry", "solid biomass for industry-africa")
    n_a.links[n_a.links.bus1 == "solid biomass for industry"] = n_a.links[
        n_a.links.bus1 == "solid biomass for industry"
    ].replace("solid biomass for industry", "solid biomass for industry-africa")
    n_a.links[n_a.links.bus2 == "solid biomass for industry"] = n_a.links[
        n_a.links.bus2 == "solid biomass for industry"
    ].replace("solid biomass for industry", "solid biomass for industry-africa")
    n_a.links[n_a.links.bus3 == "solid biomass for industry"] = n_a.links[
        n_a.links.bus3 == "solid biomass for industry"
    ].replace("solid biomass for industry", "solid biomass for industry-africa")
    n_a.links[n_a.links.bus4 == "solid biomass for industry"] = n_a.links[
        n_a.links.bus4 == "solid biomass for industry"
    ].replace("solid biomass for industry", "solid biomass for industry-africa")

    # Replace buses in links
    n_a.links[n_a.links.bus0 == "process emissions"] = n_a.links[
        n_a.links.bus0 == "process emissions"
    ].replace("process emissions", "process emissions-africa")
    n_a.links[n_a.links.bus1 == "process emissions"] = n_a.links[
        n_a.links.bus1 == "process emissions"
    ].replace("process emissions", "process emissions-africa")
    n_a.links[n_a.links.bus2 == "process emissions"] = n_a.links[
        n_a.links.bus2 == "process emissions"
    ].replace("process emissions", "process emissions-africa")
    n_a.links[n_a.links.bus3 == "process emissions"] = n_a.links[
        n_a.links.bus3 == "process emissions"
    ].replace("process emissions", "process emissions-africa")
    n_a.links[n_a.links.bus4 == "process emissions"] = n_a.links[
        n_a.links.bus4 == "process emissions"
    ].replace("process emissions", "process emissions-africa")

    # Replace busses in stores
    n_a.stores[n_a.stores.bus == "co2 atmosphere"] = n_a.stores[
        n_a.stores.bus == "co2 atmosphere"
    ].replace("co2 atmosphere", "co2 atmosphere-africa")
    # n_a.stores[n_a.stores.bus == "process emissions"]

    # Replace busses in stores
    n_a.stores[n_a.stores.bus == "co2 stored"] = n_a.stores[
        n_a.stores.bus == "co2 stored"
    ].replace("co2 stored", "co2 stored-africa")
    # n_a.stores[n_a.stores.bus == "solid biomass for industry"]

    # Replace busses in loads
    n_a.loads[n_a.loads.bus == "co2 atmosphere"] = n_a.loads[
        n_a.loads.bus == "co2 atmosphere"
    ].replace("co2 atmosphere", "co2 atmosphere-africa")
    n_a.loads[n_a.loads.bus == "process emissions"] = n_a.loads[
        n_a.loads.bus == "process emissions"
    ].replace("process emissions", "process emissions-africa")
    n_a.loads[n_a.loads.bus == "co2 stored"] = n_a.loads[
        n_a.loads.bus == "co2 stored"
    ].replace("co2 stored", "co2 stored-africa")
    n_a.loads[n_a.loads.bus == "solid biomass for industry"] = n_a.loads[
        n_a.loads.bus == "solid biomass for industry"
    ].replace("solid biomass for industry", "solid biomass for industry-africa")

    # rename overlapping links
    overlapping_indices = n_e.links.index.intersection(n_a.links.index)
    overlapping_indices
    n_a.links = n_a.links.rename(
        index={link: link + "-africa" for link in overlapping_indices}
    )

    # rename overlapping stores
    overlapping_indices = n_e.stores.index.intersection(n_a.stores.index)
    overlapping_indices
    n_a.stores = n_a.stores.rename(
        index={store: store + "-africa" for store in overlapping_indices}
    )

    # rename overlapping loads
    overlapping_indices = n_e.loads.index.intersection(n_a.loads.index)
    overlapping_indices
    n_a.loads = n_a.loads.rename(
        index={load: load + "-africa" for load in overlapping_indices}
    )

    return n_a


def remove_global_constraints(n_a: pypsa.Network):
    # Remove global constraints
    n_a.remove("GlobalConstraint", "CO2Limit")
    # n_a.remove("GlobalConstraint", "lc_limit")

    return n_a


def set_exogenous_export_zero(n_a: pypsa.Network):

    # Set exogenous exports to zero
    n_a.loads.loc["H2 export load", "p_set"] = (
        0.0  # Works if the export load is static. If not, it might have to be adjusted in `n_a.loads_t.p_set.loc[:, "H2 export load"]`
    )

    return n_a


if __name__ == "__main__":
    if "snakemake" not in globals():
        from helper import mock_snakemake

        snakemake = mock_snakemake(
            "preprocess_networks",
            country_a="dz",
        )

    n_e = pypsa.Network(snakemake.input.eur)
    n_a = pypsa.Network(snakemake.input.afr)

    bus0 = n_a.links[n_a.links.carrier == "CO2 pipeline"].bus0.values
    bus1 = n_a.links[n_a.links.carrier == "CO2 pipeline"].bus1.values

    missing_buses = np.unique(np.concatenate([bus0, bus1]))

    n_a.add(
        "Bus",
        missing_buses,
        x=np.zeros(len(missing_buses)),
        y=np.zeros(len(missing_buses)),
        carrier="co2 stored",
    )

    n_a = update_indices(n_a)
    n_a = remove_global_constraints(n_a)

    n_a = set_exogenous_export_zero(n_a)

    n_a.export_to_netcdf(snakemake.output.afr)
