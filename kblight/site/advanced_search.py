from kblight import utilities

from pathlib import Path
import dpath
import json
import math
import pandas as pd
from json import JSONEncoder
import datetime
from typing import Any, List, Dict


def clean_nan(obj):
    """
    Recursively replaces NaN values with None in dictionaries and lists.
    """
    if isinstance(obj, dict):
        return {k: clean_nan(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_nan(v) for v in obj]
    elif isinstance(obj, float) and math.isnan(obj):
        return None  # Converts to 'null' in the resulting JSON
    return obj


# Made with Copilot
def extract_property_path_values_iterative(
    entity: Any, property_path: str, separator: str = "/"
) -> List[Any]:
    """
    Iterative version of extract_property_path_values:
    - Traverses keys from left to right.
    - If a dict yields a list for a key, its items are expanded and processing continues on each item.
    - If a list is encountered at the current level, each element is tried for the same key.
    - When keys are exhausted, if a final value is a list its elements are returned individually.
    - Missing keys are ignored (no exception).
    """
    if not property_path:
        raise ValueError("property_path must be a non-empty string")

    keys = property_path.split(separator)
    # start with the initial node as the only "current" candidate
    current_nodes: List[Any] = [entity]

    for key in keys:
        next_nodes: List[Any] = []
        for node in current_nodes:
            if isinstance(node, dict):
                if key in node:
                    val = node[key]
                    # If the value is a list, expand it so subsequent keys apply to each element
                    if isinstance(val, list):
                        next_nodes.extend(val)
                    else:
                        next_nodes.append(val)
            elif isinstance(node, list):
                # If current node itself is a list, try the key on each item
                for item in node:
                    if isinstance(item, dict) and key in item:
                        val = item[key]
                        if isinstance(val, list):
                            next_nodes.extend(val)
                        else:
                            next_nodes.append(val)
                    # if item is not a dict or key missing, skip it
            # primitives / other types: cannot follow a key, skip
        # move to next level
        current_nodes = next_nodes
        if not current_nodes:
            # nothing found for this key path -> return empty list early
            return []

    # After processing all keys, collect final values: if some final nodes are lists,
    # flatten them (user expects individual elements when final target is a list).
    results: List[Any] = []
    for v in current_nodes:
        if isinstance(v, list):
            results.extend(v)
        else:
            results.append(v)
    return results


def generate_advanced_search_index(
    yaml_dir: str | Path = "./yaml",
    advanced_search_index_mapping_filepath: str
    | Path = "./mappings/advanced_search_index_mapping.json",
    advanced_search_index_output_path: str | Path = "./advanced_search_index.json",
):
    """
    Generate a search index for the Explore advanced search, filtering and flattening statements
    """

    # importing mapping
    advanced_search_mapping = utilities.json2dict(
        advanced_search_index_mapping_filepath
    )

    advanced_search_index = []

    yaml_dir = Path(yaml_dir)
    for file in yaml_dir.glob("*.y*ml"):
        entity = utilities.yaml2dict(file)
        entity_index = {"location": f"/entity/{file.stem}", "properties": {}}
        # search for each property in the mapping
        for filter_term in advanced_search_mapping.keys():
            for prop_path in advanced_search_mapping[filter_term]:
                # version using custom function
                results = extract_property_path_values_iterative(
                    entity=entity, property_path=prop_path
                )
                if len(results) > 0:
                    if filter_term in entity_index["properties"].keys():
                        # append results
                        entity_index["properties"][filter_term].extend(results)

                    else:  # create a new list
                        entity_index["properties"][filter_term] = results

            # avoid duplicates and null values
            if filter_term in entity_index["properties"].keys():
                try:
                    entity_index["properties"][filter_term] = list(
                        set(entity_index["properties"][filter_term])
                    )
                except TypeError:
                    print(entity_index["properties"])
                    # input()
                try:
                    entity_index["properties"][filter_term].remove(None)
                except ValueError:
                    pass

        # append to search index
        advanced_search_index.append(entity_index)

    # save indices to JSON converting datatime into strings
    # subclass JSONEncoder
    class DateTimeEncoder(JSONEncoder):
        # Override the default method
        def default(self, obj):
            if isinstance(obj, (datetime.date, datetime.datetime)):
                return obj.isoformat()

    with open(advanced_search_index_output_path, "w") as f:
        json.dump(
            clean_nan(advanced_search_index),
            f,
            indent=4,
            ensure_ascii=False,
            cls=DateTimeEncoder,
        )
