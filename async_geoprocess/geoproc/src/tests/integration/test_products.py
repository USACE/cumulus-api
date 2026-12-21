"""
Methods testing many aspects of a gridded product
"""

import hashlib
from datetime import datetime
from pathlib import Path

import pytest
from osgeo import gdal

from cumulus_geoproc.processors import geo_proc
from cumulus_geoproc.utils import cgdal

from ..conftest import REPO_ROOT

gdal.UseExceptions()


def test_file_exists(products):
    """Test file exists"""
    for prod in products:
        _path = REPO_ROOT.joinpath(prod["local_source"])
        assert _path.exists(), f"File does not exist: {_path}"


# def test_find_band_dataset(products):
#     "Test the correct band"
#     for prod in products:
#         _path = REPO_ROOT.joinpath(prod["local_source"]).as_posix()
#         if "attr" in prod:
#             dset = gdal.Open(_path)
#             band_attrs = prod["attr"]
#             for band_num, band_attr in band_attrs.items():
#                 if (band_found := cgdal.find_band(dset, band_attr, True)) is None:
#                     band_found = 0
#                 assert band_found == int(
#                     band_num
#                 ), f"Band number {band_found} != {band_num} for {_path}"
#             dset = None


def test_find_band_gdalinfo(products):
    "Test the correct band using cgdal.band_from_json"
    for prod in products:
        _path = REPO_ROOT.joinpath(prod["local_source"]).as_posix()
        if "attr" in prod:
            dset = gdal.Open(_path)
            gdal_info = gdal.Info(dset, format="json")
            dset = None
            band_attrs = prod["attr"]
            for band_num, band_attr in band_attrs.items():
                if (
                    band_found := cgdal.band_from_json(gdal_info, band_attr, False)
                ) is None:
                    band_found = 0
                assert band_found == int(
                    band_num
                ), f"Band number {band_found} != {band_num} for {_path}"


@pytest.fixture(scope="module")
def product_outputs(products, tiff_files):
    """Convert each reference input once, even when running a single check."""
    results = []
    for prod in products:
        source = REPO_ROOT / prod["local_source"]
        outputs = geo_proc(plugin=prod["plugin"], src=str(source), dst=str(tiff_files))
        results.append((prod, outputs))
    return results


def test_product_count(product_outputs):
    for source, outputs in product_outputs:
        if "products" in source:
            assert len(outputs) == source["products"], source["local_source"]
        else:
            assert outputs, source["local_source"]


def test_product_exists(product_outputs):
    for _, outputs in product_outputs:
        for prod in outputs:
            assert Path(prod["file"]).is_file(), f"Product missing: {prod}"


def test_product_version(product_outputs):
    for source, outputs in product_outputs:
        for prod in outputs:
            assert (prod["version"] is not None) == source["versioned"], prod


def test_product_datetime(product_outputs):
    """Test the output products have correct datetime format"""
    for _, prods in product_outputs:
        for prod in prods:
            dtstr = prod["datetime"]
            if dtstr:
                dtime = datetime.fromisoformat(dtstr)
                assert dtime.isoformat() == dtstr, f"Datetime is not ISO format: {prod}"


def test_product_version_datetime(product_outputs):
    """Test the output products have correct version datetime format"""
    for _, prods in product_outputs:
        for prod in prods:
            dtstr = prod["version"]
            if dtstr is not None:
                dtime = datetime.fromisoformat(dtstr)
                assert dtime.isoformat() == dtstr, f"Datetime is not ISO format: {prod}"


def test_product_unique_output(product_outputs):
    """Test the product output does not have duplicate names"""
    for _, prods in product_outputs:
        number_outputs = len(prods)
        number_files = len(set(prod["file"] for prod in prods))
        assert (
            number_outputs == number_files
        ), f"More outputs than number of files: {prods}"


def test_cog_valid(product_outputs):
    """Test the resulting product is a valid COG"""
    for _, prods in product_outputs:
        for prod in prods:
            cog = prod["file"]
            assert cgdal.validate_cog("-q", cog) == 0, f"Product not a COG: {cog}"


def test_cog_unique(product_outputs):
    """Test the outputs are unique"""
    for _, prods in product_outputs:
        digests = set()
        for prod in prods:
            with Path(prod["file"]).open("rb") as fptr:
                digest = hashlib.file_digest(fptr, "sha256").digest()
            assert digest not in digests, f"Duplicate raster: {prod['file']}"
            digests.add(digest)
