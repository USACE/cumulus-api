"""Run inside the production image with no source mounts."""

from importlib.resources import files
from pathlib import Path

import worker
from cumulus_geoproc.processors import geo_procs

# Compare installed plugins with the processor modules copied into the image.
source = Path("pkg/src/cumulus_geoproc/processors")
expected = {p.stem for p in source.glob("*.py") if not p.name.startswith("_")}
assert expected, f"No processor modules in {source}"
loaded = set(geo_procs())
assert expected == loaded, f"Missing: {expected - loaded}, unexpected: {loaded - expected}"

mask = files("cumulus_geoproc.geoprocess.snodas").joinpath(
    "data/no_data_areas_swe_20140201.tif"
)
assert mask.is_file(), f"Missing SNODAS mask: {mask}"
print(f"Imported {worker.__name__}, loaded {len(loaded)} processors and found {mask}")
