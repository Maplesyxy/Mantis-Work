# 0. Simple logger
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
'''
A script to scrap the gap-map.org API and save data locally.
'''
import requests
import os
import json

# 1. Define the base URL for the gap-map.org API
BASE_URL = "https://gap-map.org/data"

# Available endpoints
ENDPOINTS = {
    "gaps": f"{BASE_URL}/gaps.json",
    "capabilities": f"{BASE_URL}/capabilities.json",
    "fields": f"{BASE_URL}/fields.json",
    "resources": f"{BASE_URL}/resources.json",
    "complete": f"{BASE_URL}/gapmap-data.json",
    "schema": f"{BASE_URL}/schema.json"
}

# 2. We first ge the schema to understand the data structure
def fetch_data(endpoint: str) -> dict:
    """Fetch data from the specified endpoint"""
    url = ENDPOINTS.get(endpoint)
    if not url:
        raise ValueError(f"Unknown endpoint '{endpoint}'")
    
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return response.json()

schema = fetch_data("schema")
logger.info("Schema data fetched successfully.")
# store as a json file
with open("gap_map_schema.json", "w", encoding="utf-8") as f:
    json.dump(schema, f, indent=2, ensure_ascii=False)
logger.info("Schema data saved to gap_map_schema.json.")

# 3. Let's fetch sample from the endpoints
for endpoint in ["gaps", "capabilities", "fields", "resources"]:
    data = fetch_data(endpoint)
    logger.info(f"Data from endpoint '{endpoint}' fetched successfully.")
    # store as a json file
    filename = f"gap_map_{endpoint}.json"
    if os.path.exists(filename):
        continue# skip existing files
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    logger.info(f"Data from endpoint '{endpoint}' saved to {filename}.")
logger.info("Data sample fetching and saving completed.")

# 4. We start with the fields endpoint to understand the data fields available
# 4.1 get the sample data
if not os.path.exists("gap_map_fields.json"):
    fields_data = fetch_data("fields")
    with open("gap_map_fields.json", "w", encoding="utf-8") as f:
        json.dump(fields_data, f, indent=2, ensure_ascii=False)
    logger.info("Fields data saved to gap_map_fields.json.")

# 4.2 Edit and examine the fields data
with open("gap_map_fields.json", "r", encoding="utf-8") as f:
    fields_data = json.load(f)
logger.info("Available Fields in Gap Map:")
import pydantic
import pandas as pd

class Field(pydantic.BaseModel):
    id: str
    name: str
    description: str
    slug: str

    def to_pandas(self) -> pd.Series:
        return pd.Series({
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "slug": self.slug,
        })

import tqdm
if not os.path.exists("gap_map_fields.csv"):
    field_array = pd.DataFrame(columns=["id", "name", "description", "slug"])
    for field_info in tqdm.tqdm(fields_data):
        field = Field(**field_info)
        field_array = pd.concat([field_array, field.to_pandas().to_frame().T], ignore_index=True)
    logger.info(field_array)
    # store the field array as csv
    field_array.to_csv("gap_map_fields.csv", index=False)

# load the files array for examination
fields_df = pd.read_csv("gap_map_fields.csv")
logger.info("Fields data loaded from gap_map_fields.csv.")
##############################################################
# NOT INFORMATIVE BY ITSELF, NEED TO EXPLORE OTHER ENDPOINTS #
##############################################################

# 5. Next, we explore the resources endpoint to see what resources are available
if not os.path.exists("gap_map_resources.json"):
    resources_data = fetch_data("resources")
    with open("gap_map_resources.json", "w", encoding="utf-8") as f:
        json.dump(resources_data, f, indent=2, ensure_ascii=False)
    logger.info("Resources data saved to gap_map_resources.json.")

# 5.1 Load and examine the resources data
with open("gap_map_resources.json", "r", encoding="utf-8") as f:
    resources_data = json.load(f)
logger.info(f"Number of resources available: {len(resources_data)}")
logger.info(f"Sample resource data: {resources_data[0]}")
class Resource(pydantic.BaseModel):
    id : str
    title : str
    url : str
    summary : str
    types : list[str]

    def to_pandas(self) -> pd.Series:
        return pd.Series({
            "id": self.id,
            "title": self.title,
            "url": self.url,
            "summary": self.summary,
            "types": ", ".join(self.types),
        })

if not os.path.exists("gap_map_resources.csv"):
    resource_array = pd.DataFrame(columns=["id", "title", "url", "summary", "types"])
    for resource_info in tqdm.tqdm(resources_data):
        # turn the types into a proper list if it's not
        logger.info(f"Processing resource: {resource_info.get('types')}")
        if not isinstance(resource_info.get("types"), list):
            resource_info["types"] = [resource_info["types"]]
        resource = Resource(**resource_info)
        resource_array = pd.concat([resource_array, resource.to_pandas().to_frame().T], ignore_index=True)
    logger.info(resource_array.head(10))
    # store the resource array as csv
    resource_array.to_csv("gap_map_resources.csv", index=False)

resources = pd.read_csv("gap_map_resources.csv")
logger.info("Resources data loaded from gap_map_resources.csv.")
#################################################################
# STILL NOT VERY INFORMATIVE, NEED TO EXPLORE THE GAPS ENDPOINT #
#################################################################

# 6. We now explore the gaps endpoint to see the actual gap data
if not os.path.exists("gap_map_gaps.json"):
    gaps_data = fetch_data("gaps")
    with open("gap_map_gaps.json", "w", encoding="utf-8") as f:
        json.dump(gaps_data, f, indent=2, ensure_ascii=False)
    logger.info("Gaps data saved to gap_map_gaps.json.")
# 6.1 Load and examine the gaps data
with open("gap_map_gaps.json", "r", encoding="utf-8") as f:
    gaps_data = json.load(f)
logger.info(f"Number of gaps available: {len(gaps_data)}")
# there are collisions with field 
class Gap(pydantic.BaseModel):
    id: str
    name: str
    slug: str
    description: str
    field: Field
    foundationalCapabilities: list[str]
    tags: list[str]

    def to_pandas(self) -> pd.Series:
        return pd.Series({
            "id": self.id,
            "name": self.name,
            "description": self.description,
            # unapck the field correctly
            "field_id": self.field.id,
            "field_name": self.field.name,
            "field_description": self.field.description,
            "field_slug": self.field.slug,
            "foundationalCapabilities": ", ".join(self.foundationalCapabilities),
            "tags": ", ".join(self.tags),
        })

if not os.path.exists("gap_map_gaps.csv"):
    gap_array = pd.DataFrame(columns=[
        "id", "name", "description", 
        "field_id", "field_name", "field_description", "field_slug",
        "foundationalCapabilities", "tags"
    ])
    for gap_info in tqdm.tqdm(gaps_data):
        # replace with proper Field object
        # a. match the field id
        field_row = fields_df[fields_df["id"] == gap_info["field"].get("id", '')]
        if field_row.empty:
            logger.warning(f"Field id {gap_info['field']} not found in fields data.")
            continue
        gap_info["field"] = Field(**field_row.iloc[0].to_dict())
        gap = Gap(**gap_info)
        gap_array = pd.concat([gap_array, gap.to_pandas().to_frame().T], ignore_index=True)
    # store the gap array as csv
    gap_array.to_csv("gap_map_gaps.csv", index=False)

gaps = pd.read_csv("gap_map_gaps.csv")
logger.info("Gaps data loaded from gap_map_gaps.csv.")
################################################################################################
# NOW WE HAVE SOME INFORMATIVE DATA TO EXPLORE AND ANALYZE , WE STILL MISSING THE CAPABILITIES #
################################################################################################

# 7. Now , we explore the capabilities endpoint to see the capabilities data
if not os.path.exists("gap_map_capabilities.json"):
    capabilities_data = fetch_data("capabilities")
    with open("gap_map_capabilities.json", "w", encoding="utf-8") as f:
        json.dump(capabilities_data, f, indent=2, ensure_ascii=False)
    logger.info("Capabilities data saved to gap_map_capabilities.json.")
# 7.1 Load and examine the capabilities data
with open("gap_map_capabilities.json", "r", encoding="utf-8") as f:
    capabilities_data = json.load(f)
logger.info(f"Number of capabilities available: {len(capabilities_data)}")
logger.info(f"Sample capability data: {capabilities_data[20]}")
'''
{'id': '1f0cb37e-2a00-80cb-a436-c2dfcbfbf3a6',
  'name': 'Atomically Thin 2D Semiconductors for Integrated Circuits', 
  'slug': 'atomically-thin-2d-semiconductors-for-integrated-circuits', 
  'description': 'Two-dimensional (2D) semiconductors, especially transition metal dichalcogenides (TMDs), have potential to shrink transistors beyond the scaling limits of silicon. Unlike silicon, which suffers from degraded performance at channel thickness < 12 nm, 2D materials are "dangle-bond-free," meaning their surfaces are naturally stable and less prone to defects. This allows them to maintain high carrier mobility and low leakage currents even at atomically thin channel thickness.\r\n\r\nWafer-scale growth of monolayer TMD material has been demonstrated and prototype transistors have shown feasibility of outperforming conventional transistors. However, their industrial adoption requires optimization for industrial manufacturing, integration with semiconductor foundry processes, and standardized methods for characterizing material properties and device performance.',
  'gaps': [], 
  'resources': ['1ffcb37e-2a00-80e5-9d4a-c60e36b1367f', '1ffcb37e-2a00-80f0-9b4a-efc65ba49771', '1ffcb37e-2a00-80a4-9dd3-c752e599052c', '1ffcb37e-2a00-8024-afc4-dd105ee56e03', '1ffcb37e-2a00-8099-ab61-e552d7134260'], 
  'tags': []}
'''
class Capability(pydantic.BaseModel):
    id: str
    name: str
    slug: str
    description: str
    gaps: list[Gap]
    resources: list[Resource]
    tags: list[str]

    def to_pandas(self) -> pd.Series:
        return pd.Series({
            "id": self.id,
            "name": self.name,
            "slug": self.slug,
            "description": self.description,
            "gaps": ", ".join([gap.id for gap in self.gaps]),
            "resources": ", ".join([res.id for res in self.resources]),
            "tags": ", ".join(self.tags),
        })
    
if not os.path.exists("gap_map_capabilities.csv"):
    capability_array = pd.DataFrame(columns=[
        "id", "name", "slug", "description", "gaps", "resources", "tags"
    ])
    for capability_info in tqdm.tqdm(capabilities_data):
        # replace gaps and resources with proper objects
        gap_objs = []
        for gap_id in capability_info.get("gaps", []):
            gap_row = gaps[gaps["id"] == gap_id]
            if not gap_row.empty:
                gap_data = gap_row.iloc[0].to_dict()
                field_row = fields_df[fields_df["id"] == gap_data["field_id"]]
                if not field_row.empty:
                    gap_data["field"] = Field(**field_row.iloc[0].to_dict())
                    gap_objs.append(Gap(**gap_data))
        capability_info["gaps"] = gap_objs

        resource_objs = []
        for res_id in capability_info.get("resources", []):
            res_row = resources[resources["id"] == res_id]
            if not res_row.empty:
                res_data = res_row.iloc[0].to_dict()
                resource_objs.append(Resource(**res_data))
        capability_info["resources"] = resource_objs

        capability = Capability(**capability_info)
        capability_array = pd.concat([capability_array, capability.to_pandas().to_frame().T], ignore_index=True)
    # store the capability array as csv
    capability_array.to_csv("gap_map_capabilities.csv", index=False)