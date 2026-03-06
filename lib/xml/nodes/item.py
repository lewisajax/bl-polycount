import re
from dataclasses import dataclass
from xml.etree.ElementTree import Element

from lib.tpac.enums.asset_type import AssetType
from lib.tpac.package import Package

@dataclass
class Item(object):
    # Required
    id: str
    type: str
    name: str
    mesh: str

    # Optional
    holster_mesh: str
    holster_mesh_with_weapon: str
    flying_mesh: str
    body_name: str
    holster_body_name: str
    shield_body_name: str
    # prefab: str

    # The horse item component has additional meshes for the mane and some other things
    # Not gonna look at them yet though
    armour_component_meshes: list[str]
    horse_component_meshes: list[str]


    @classmethod
    def parse(cls, xmlNode: Element):
        id = xmlNode.attrib.get('id')
        type = xmlNode.attrib.get('Type')
        name = xmlNode.attrib.get('name')
        if name != None:
            name = re.sub('{=.*}', '', name)
        mesh = xmlNode.attrib.get('mesh')
        holster_mesh = xmlNode.attrib.get('holster_mesh')
        holster_mesh_with_weapon = xmlNode.attrib.get('holster_mesh_with_weapon')
        flying_mesh = xmlNode.attrib.get('flying_mesh')
        body_name = xmlNode.attrib.get('body_name')
        holster_body_name = xmlNode.attrib.get('holster_body_name')
        shield_body_name = xmlNode.attrib.get('shield_body_name')

        item_components = xmlNode.find("ItemComponent")
        armour_component_meshes = []
        horse_component_meshes = []
        if item_components != None:
            for armour_component_node in item_components.iterfind("Armor"):
                reins_mesh = armour_component_node.get("reins_mesh")
                if reins_mesh != None:
                    armour_component_meshes.append(reins_mesh)
            
            for horse_component_node in item_components.iterfind("Horse"):
                mane_mesh = horse_component_node.get("mane_mesh")
                if mane_mesh != None:
                    horse_component_meshes.append(mane_mesh)

                additional_mesh_node = horse_component_node.find("AdditionalMeshes")
                if additional_mesh_node != None:
                    for addy_mesh_node in additional_mesh_node.iterfind("Mesh"):
                        addy_mesh_name = addy_mesh_node.get("name")
                        if addy_mesh_name != None:
                            horse_component_meshes.append(addy_mesh_name)

        return cls(id, type, name, mesh, holster_mesh, holster_mesh_with_weapon,
                   flying_mesh, body_name, holster_body_name, shield_body_name,
                   armour_component_meshes, horse_component_meshes)
    
    def update(self, module_name: str, packages: dict[str, list[Package]], cache: dict[str, tuple[int, int]]):
        self.calc_vertices(module_name, packages, cache)
    
    # The func is repeating
    def calc_vertices(self, module_name: str, packages: dict[str, list[Package]], cache: dict[str, tuple[int, int]]):
        meshes = [self.mesh, self.holster_mesh, self.holster_mesh_with_weapon, self.flying_mesh, 
                  self.body_name, self.holster_body_name, self.shield_body_name]
        for m in self.armour_component_meshes:
            meshes.append(m)
        for m in self.horse_component_meshes:
            meshes.append(m)
        meshes = [mesh for mesh in meshes if mesh is not None] # Remove None values
        
        high_verts = 0
        low_verts = 0
        
        module_packages = packages.get(module_name)
        if module_packages != None:
            for i in reversed(list(range(len(meshes)))):
                mesh_name = meshes[i]
                if (mesh_name in cache):
                    (high, low) = cache[mesh_name]
                    high_verts += high
                    low_verts += low
                    meshes.pop(i)
                    continue

                isFound = False
                for package in module_packages:
                    if isFound: 
                        break

                    for asset in package.assets:
                        if asset.name != mesh_name:
                            continue

                        if asset.asset_type == AssetType.Metamesh:
                            cache[mesh_name] = tuple([asset.high_verts, asset.low_verts])
                            high_verts += asset.high_verts
                            low_verts += asset.low_verts
                            isFound = True
                            meshes.pop(i)
                            break
    
        # We didn't find all the meshes in the same module as the prefabs, so now we look at the assetpackages for the other modules
        if len(meshes) > 0:
            for (asset_module, other_module_packages) in packages.items():
                # We've already gone through the related module for these prefabs
                if asset_module == module_name:
                    continue

                for i in reversed(list(range(len(meshes)))):
                    mesh_name = meshes[i]
                    if (mesh_name in cache):
                        (high, low) = cache[mesh_name]
                        high_verts += high
                        low_verts += low
                        meshes.pop(i)
                        continue

                    isFound = False
                    for package in other_module_packages:
                        if isFound: 
                            break

                        for asset in package.assets:
                            if asset.name != mesh_name:
                                continue

                            if asset.asset_type == AssetType.Metamesh:
                                cache[mesh_name] = tuple([asset.high_verts, asset.low_verts])
                                high_verts += asset.high_verts
                                low_verts += asset.low_verts
                                isFound = True
                                meshes.pop(i)
                                break
        
        self.max_verts = high_verts
        self.min_verts = low_verts
        meshes.clear()
        meshes = None
    
    def write_item(self, xml_name: str):
        return tuple([self.id, self.name, xml_name, self.type, self.max_verts, self.min_verts, '', '', '', ''])


    
