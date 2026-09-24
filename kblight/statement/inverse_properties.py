from pathlib import Path
from kblight import utilities, entity
import dpath


### STILL IN DEVELOPMENT ###
def populate_inverse_properties(
    yaml_dir: str | Path,
    inverse_properties_mapping_path: str | Path,
    mapping_index: dict,
):
    # if mapping_index is empty, load it using the generate_uuid_mapping
    if mapping_index is None:
        mapping_index = import_md.generate_label_uuid_mapping(yaml_dir=yaml_dir)

    # Import inverse_properties mapping
    inverse_properties_mapping = utilites.csv2dict(inverse_properties_mapping_path)

    # Import yaml metadata, assuming it is run before the organize_statements() function!
    yaml_dir = Path(yaml_dir)
    for f in yaml_dir.iterdir():
        subject_entity = utilities.yaml2dict(f)

        for property_path in inverse_properties_mapping:
            # 1. verify if the property_path exists using extract_property_path_values_iterative()
            # 2. get the target entity via mapping index, connecting wikilink [[base_name]] with URI entity short UUID value. For example [[Giordano Bruno]] will be connected with URI https://example.org/UUID pointing to YAML file
            # 3. check if the inverse statement is already present in object_entity
            # 4. If no duplicates, fill the information in object_entity according to the mapping using append_statement_to_entity()
            # 5. Make sure to change the value of the inverse property if opposite_of is True by getting the opposite_of value of the entity used in the statement
            # For example: related_to/relationship has opposite_of = True.  So we have to look at the entity corresponded to the relationship, such as "parent" and get the opposite_of statement (in this case "child")
            # and place it in the inverse property.
            # 6. update the YAML file by using utilities.dict2yaml(object_entity,object_entity_path=yaml_dir/id.yaml) custom function

            pass

        break
