"""Data test."""

import os
import glob
import pytest
from pathlib import Path

import maoorf.datamodel.maoorf
from linkml_runtime.loaders import json_loader, yaml_loader

from maoorf.dataflow import check_references, load_instance, to_mermaid

DATA_DIR_VALID = Path(__file__).parent / "data" / "valid"
DATA_DIR_INVALID = Path(__file__).parent / "data" / "invalid"

VALID_EXAMPLE_FILES = sorted(
    glob.glob(os.path.join(DATA_DIR_VALID, "*.yaml"))
    + glob.glob(os.path.join(DATA_DIR_VALID, "*.json"))
)
INVALID_EXAMPLE_FILES = glob.glob(os.path.join(DATA_DIR_INVALID, "*.yaml"))


@pytest.mark.parametrize("filepath", VALID_EXAMPLE_FILES)
def test_valid_data_files(filepath):
    """Test loading of all valid data files."""
    target_class_name = Path(filepath).stem.split("-")[0]
    tgt_class = getattr(
        maoorf.datamodel.maoorf,
        target_class_name,
    )
    loader = json_loader if str(filepath).endswith(".json") else yaml_loader
    obj = loader.load(filepath, target_class=tgt_class)
    assert obj


@pytest.mark.parametrize("filepath", VALID_EXAMPLE_FILES)
def test_file_references_resolve(filepath):
    """Every data object usage must refer to a File Manifest entry (not checked by JSON Schema or linkml-validate)."""
    assert check_references(load_instance(Path(filepath))) == []


def test_dangling_file_reference_is_reported():
    """A file that is not in the File Manifest is reported."""
    instance = load_instance(DATA_DIR_VALID / "OORF-RH010.json")
    instance["darm"][0]["outputs"]["output_and_supporting_files"][0]["file"] = "missing.txt"
    assert check_references(instance) == ["DAMDARM #1 output: 'missing.txt' is not in the File Manifest"]


def test_rh010_dataflow_connects_modules():
    """The RH010 flow goes from the RNA-Seq DAPRM via the raw counts into the DAM."""
    mermaid = to_mermaid(load_instance(DATA_DIR_VALID / "OORF-RH010.json"))
    assert '-->|"output: Raw counts per gene per sample"|' in mermaid
    assert '-->|"data: Raw counts"|' in mermaid
