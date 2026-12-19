# Standard Library Imports
import json
from pathlib import Path
from typing import Any, Dict
# Third Party Imports
import basyx.aas.adapter.json as aas_json_adapter
from basyx.aas import model
# Local Imports

def extract_and_instantiate_from_aas_json(json_path: Path, submodel_id: str) -> model.Submodel:
    object_store = aas_json_adapter.read_aas_json_file(json_path, failsafe=False)

    submodel = object_store.get(model.Identifier(submodel_id))
    if not submodel:
        raise ValueError(f"Submodel {submodel_id} not found in {json_path}")

    submodel.kind = model.ModellingKind.INSTANCE
    return submodel

def serialize(aas_object: model.Identifiable) -> Dict[str, Any]:
    return json.loads(json.dumps(aas_object, cls=aas_json_adapter.AASToJsonEncoder))

def create_base_aas(aas_id: str, id_short: str, asset_type: str) -> model.AssetAdministrationShell:
    asset_info = model.AssetInformation(
        asset_kind=model.AssetKind.INSTANCE,
        global_asset_id=f"{aas_id}_Asset",
        asset_type=asset_type
    )
    aas_object = model.AssetAdministrationShell(
        id_=aas_id,
        id_short=id_short,
        asset_information=asset_info
    )
    return aas_object

def add_submodel_reference(aas_obj: model.AssetAdministrationShell, submodel_obj: model.Submodel) -> None:
    reference = model.ModelReference.from_referable(submodel_obj)
    aas_obj.submodel.add(reference)