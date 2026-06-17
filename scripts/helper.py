"""This Module contains several useful functions that can
be used to configure logging and snakemake.
"""

import os
import glob
from pathlib import Path
import logging
import urllib
import time
import requests
import calendar
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import snakemake as sm
from tqdm.auto import tqdm
from snakemake.script import Snakemake
from progressbar import ProgressBar
from currency_converter import CurrencyConverter

logger = logging.getLogger(__name__)


def mock_snakemake(
    rulename,
    root_dir=None,
    configfiles=None,
    submodule_dir="workflow/submodules/pypsa-eur",
    **wildcards,
):
    """
    This function is expected to be executed from the 'scripts'-directory of '
    the snakemake project. It returns a snakemake.script.Snakemake object,
    based on the Snakefile.

    If a rule has wildcards, you have to specify them in **wildcards.

    Parameters
    ----------
    rulename: str
        name of the rule for which the snakemake object should be generated
    root_dir: str/path-like
        path to the root directory of the snakemake project
    configfiles: list, str
        list of configfiles to be used to update the config
    submodule_dir: str, Path
        in case PyPSA-Eur is used as a submodule, submodule_dir is
        the path of pypsa-eur relative to the project directory.
    **wildcards:
        keyword arguments fixing the wildcards. Only necessary if wildcards are
        needed.
    """
    import os

    import snakemake as sm
    from pypsa.definitions.structures import Dict
    from snakemake.api import Workflow
    from snakemake.common import SNAKEFILE_CHOICES
    from snakemake.script import Snakemake
    from snakemake.settings.types import (
        ConfigSettings,
        DAGSettings,
        ResourceSettings,
        StorageSettings,
        WorkflowSettings,
    )

    script_dir = Path(__file__).parent.resolve()
    if root_dir is None:
        root_dir = script_dir.parent
    else:
        root_dir = Path(root_dir).resolve()

    workdir = None
    user_in_script_dir = Path.cwd().resolve() == script_dir
    if str(submodule_dir) in __file__:
        # the submodule_dir path is only need to locate the project dir
        os.chdir(Path(__file__[: __file__.find(str(submodule_dir))]))
    elif user_in_script_dir:
        os.chdir(root_dir)
    elif Path.cwd().resolve() != root_dir:
        logger.info(
            "Not in scripts or root directory, will assume this is a separate workdir"
        )
        workdir = Path.cwd()

    try:
        for p in SNAKEFILE_CHOICES:
            p = root_dir / p
            if os.path.exists(p):
                snakefile = p
                break
        if configfiles is None:
            configfiles = []
        elif isinstance(configfiles, str):
            configfiles = [configfiles]

        resource_settings = ResourceSettings()
        config_settings = ConfigSettings(configfiles=map(Path, configfiles))
        workflow_settings = WorkflowSettings()
        storage_settings = StorageSettings()
        dag_settings = DAGSettings(rerun_triggers=[])
        workflow = Workflow(
            config_settings,
            resource_settings,
            workflow_settings,
            storage_settings,
            dag_settings,
            storage_provider_settings=dict(),
            overwrite_workdir=workdir,
        )
        workflow.include(snakefile)

        if configfiles:
            for f in configfiles:
                if not os.path.exists(f):
                    raise FileNotFoundError(f"Config file {f} does not exist.")
                workflow.configfile(f)

        workflow.global_resources = {}
        rule = workflow.get_rule(rulename)
        dag = sm.dag.DAG(workflow, rules=[rule])
        wc = Dict(wildcards)
        job = sm.jobs.Job(rule, dag, wc)

        def make_accessable(*ios):
            for io in ios:
                for i, _ in enumerate(io):
                    io[i] = os.path.abspath(io[i])

        make_accessable(job.input, job.output, job.log)
        snakemake = Snakemake(
            job.input,
            job.output,
            job.params,
            job.wildcards,
            job.threads,
            job.resources,
            job.log,
            job.dag.workflow.config,
            job.rule.name,
            None,
        )
        # create log and output dir if not existent
        for path in list(snakemake.log) + list(snakemake.output):
            Path(path).parent.mkdir(parents=True, exist_ok=True)

    finally:
        if user_in_script_dir:
            os.chdir(script_dir)
    return snakemake


def rename_file(input_directory, output_path):
    files = glob.glob(os.path.join(str(input_directory), "API_*"))

    if len(files) == 1:
        original_filename = files[0]
        os.rename(original_filename, output_path)
    else:
        print(
            "Fehler: Es wurde keine oder mehr als eine Datei mit dem Präfix 'API_' gefunden."
        )


def get_chunk_size(total_size):
    """
    Get chunk size based on the file size provided,
    for downloading data from url.
    """
    if total_size >= 1e9:  # Greater than or equal to 1 GB
        chunk_size = 1024 * 1024  # 1 MB
    elif total_size >= 1e6:  # Greater than or equal to 1 MB
        chunk_size = 1024  # 1 KB
    else:
        chunk_size = 1  # 1 byte
    chunk_size = min(
        chunk_size, total_size
    )  # Ensure chunk size is not larger than total size
    return chunk_size


def retrieve_data(url, filename, access_token):
    """
    retrieve data from url and store in given filename

    parameters
    ----------
    url : str
        url to retrieve data from
    filename : str/path
        filename to store data in
    token : str
        token to access data (needed for H2_fuel_stations data)
    """
    time_a = time.perf_counter()
    token = access_token

    if token is not None:  # for E-HRS data we need to authenticate with a token
        header = {"Authorization": f"Bearer {token}"}
        response = requests.get(url, stream=True, headers=header, timeout=500)

    else:
        try:
            response = requests.get(url, stream=True, timeout=500)
            # if by mistake h2 url comes into this else block, it will execute without any error
            # but the data will not be downloaded, so here we check if the status code is 200
            response.raise_for_status()  # if status code is not 200, it will raise an exception
        except requests.exceptions.HTTPError as error:
            print(
                f"Erorr: {response.text}.Please provide a valid token to access the data"
            )
            raise error

    content_length = response.headers.get("content-length")
    if content_length is None:
        # some websites do not provide content-length in response header
        # so we have to calculate the file size manually
        print(f"The download of {filename} will start in a while, Please wait")
        print(
            "The content-length is not provided, now its calculating the file size..."
        )
        total_size = int(len(response.content))
    else:
        total_size = int(response.headers.get("content-length", 0))

    chunk_size = get_chunk_size(total_size)

    with open(filename, "wb") as file, tqdm(
        desc="File", total=int(total_size), unit_scale=True, unit_divisor=1024
    ) as progress:
        for chunk in response.iter_content(chunk_size=chunk_size):
            if chunk:
                file.write(chunk)
                progress.update(len(chunk))
    time_b = time.perf_counter()

    print(
        f"download of {filename} successful, took {int(np.round(time_b-time_a,0))} seconds"
    )
currency_converter = CurrencyConverter(
    fallback_on_missing_rate=True,
    fallback_on_wrong_date=True,
)

def get_yearly_currency_exchange_average(
    initial_currency: str,
    output_currency: str,
    year: int,
    default_exchange_rate: float = None,
):
    if calendar.isleap(year):
        days_per_year = 366
    else:
        days_per_year = 365
    currency_exchange_rate = 0.0
    initial_date = datetime(year, 1, 1)
    for day_index in range(days_per_year):
        date_to_use = initial_date + timedelta(days=day_index)
        try:
            rate = currency_converter.convert(
                1, initial_currency, output_currency, date_to_use
            )
        except Exception:
            if default_exchange_rate is not None:
                rate = default_exchange_rate
            else:
                raise  # fails if no default value is found
        currency_exchange_rate += rate

    currency_exchange_rate /= days_per_year
    return currency_exchange_rate

def convert_currency_and_unit(
    cost_dataframe, output_currency: str, default_exchange_rate: float = None
):
    currency_list = currency_converter.currencies
    cost_dataframe["value"] = cost_dataframe.apply(
        lambda x: (
            x["value"]
            * get_yearly_currency_exchange_average(
                x["unit"][0:3],
                output_currency,
                int(x["currency_year"]),
                default_exchange_rate,
            )
            if x["unit"][0:3] in currency_list
            else x["value"]
        ),
        axis=1,
    )
    cost_dataframe["unit"] = cost_dataframe.apply(
        lambda x: (
            x["unit"].replace(x["unit"][0:3], output_currency)
            if x["unit"][0:3] in currency_list
            else x["unit"]
        ),
        axis=1,
    )
    return cost_dataframe    

def calculate_annuity(n, r):
    """
    Calculate the annuity factor for an asset with lifetime n years and
    discount rate of r, e.g. annuity(20, 0.05) * 20 = 1.6.
    """
    if isinstance(r, pd.Series):
        return pd.Series(1 / n, index=r.index).where(
            r == 0, r / (1.0 - 1.0 / (1.0 + r) ** n)
        )
    elif r > 0:
        return r / (1.0 - 1.0 / (1.0 + r) ** n)
    else:
        return 1 / n


def load_costs(tech_costs, config, elec_config, Nyears=1):
    """
    Set all asset costs and other parameters.
    """
    costs = pd.read_csv(tech_costs, index_col=["technology", "parameter"]).sort_index()

    # correct units to MW and output_currency
    costs.loc[costs.unit.str.contains("/kW"), "value"] *= 1e3
    costs.unit = costs.unit.str.replace("/kW", "/MW")
    costs = convert_currency_and_unit(costs, config["output_currency"])
    costs = costs.value.unstack().fillna(config["fill_values"])

    for attr in ("investment", "lifetime", "FOM", "VOM", "efficiency", "fuel"):
        overwrites = config.get(attr)
        if overwrites is not None:
            overwrites = pd.Series(overwrites)
            costs.loc[overwrites.index, attr] = overwrites
            logger.info(
                f"Overwriting {attr} of {overwrites.index} to {overwrites.values}"
            )

    costs["capital_cost"] = (
        (
            calculate_annuity(costs["lifetime"], costs["discount rate"])
            + costs["FOM"] / 100.0
        )
        * costs["investment"]
        * Nyears
    )

    costs.at["OCGT", "fuel"] = costs.at["gas", "fuel"]
    costs.at["CCGT", "fuel"] = costs.at["gas", "fuel"]

    costs["marginal_cost"] = costs["VOM"] + costs["fuel"] / costs["efficiency"]

    costs = costs.rename(columns={"CO2 intensity": "co2_emissions"})
    # rename because technology data & pypsa earth costs.csv use different names
    # TODO: rename the technologies in hosted tutorial data to match technology data
    costs = costs.rename(
        {
            "hydrogen storage": "hydrogen storage tank",
            "hydrogen storage tank": "hydrogen storage tank",
            "hydrogen storage tank type 1": "hydrogen storage tank",
            "hydrogen underground storage": "hydrogen storage underground",
        },
    )

    costs.at["OCGT", "co2_emissions"] = costs.at["gas", "co2_emissions"]
    costs.at["CCGT", "co2_emissions"] = costs.at["gas", "co2_emissions"]

    costs.at["solar", "capital_cost"] = (
        config["rooftop_share"] * costs.at["solar-rooftop", "capital_cost"]
        + (1 - config["rooftop_share"]) * costs.at["solar-utility", "capital_cost"]
    )
    costs.loc["csp"] = costs.loc["csp-tower"]

    def costs_for_storage(store, link1, link2=None, max_hours=1.0):
        capital_cost = link1["capital_cost"] + max_hours * store["capital_cost"]
        if link2 is not None:
            capital_cost += link2["capital_cost"]
        return pd.Series(
            dict(capital_cost=capital_cost, marginal_cost=0.0, co2_emissions=0.0)
        )

    max_hours = elec_config["max_hours"]
    costs.loc["battery"] = costs_for_storage(
        costs.loc["battery storage"],
        costs.loc["battery inverter"],
        max_hours=max_hours["battery"],
    )
    costs.loc["H2"] = costs_for_storage(
        costs.loc["hydrogen storage tank"],
        costs.loc["fuel cell"],
        costs.loc["electrolysis"],
        max_hours=max_hours["H2"],
    )

    for attr in ("marginal_cost", "capital_cost"):
        overwrites = config.get(attr)
        if overwrites is not None:
            overwrites = pd.Series(overwrites)
            costs.loc[overwrites.index, attr] = overwrites
            logger.info(
                f"Overwriting {attr} of {overwrites.index} to {overwrites.values}"
            )

    return costs

def progress_retrieve(url, file, disable=False):
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    # Hotfix - Bug, tqdm not working with disable=False
    disable = True

    if disable:
        response = requests.get(url, headers=headers, stream=True)
        with open(file, "wb") as f:
            f.write(response.content)
    else:
        response = requests.get(url, headers=headers, stream=True)
        total_size = int(response.headers.get("content-length", 0))
        chunk_size = 1024

        with tqdm(
            total=total_size,
            unit="B",
            unit_scale=True,
            unit_divisor=1024,
            desc=str(file),
        ) as t:
            with open(file, "wb") as f:
                for data in response.iter_content(chunk_size=chunk_size):
                    f.write(data)
                    t.update(len(data))