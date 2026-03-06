import re
from dataclasses import dataclass
from xml.etree.ElementTree import Element
from lib.tpac.enums.asset_type import AssetType
from lib.tpac.package import Package

# Blade
# Guard
# Handle
# Pommel

@dataclass
class CraftingPiece(object):
    id: str
    name: str
    type: str
    mesh: str
    blade_body: str
    holster_mesh: str
    holster_body: str

    @classmethod
    def parse(cls, xmlNode: Element):
        id = xmlNode.attrib.get('id')
        type = xmlNode.attrib.get('piece_type')
        name = xmlNode.attrib.get('name')
        if name != None:
            name = re.sub('{=.*}', '', name)
        mesh = xmlNode.attrib.get('mesh')

        blade_body = None
        holster_mesh = None
        holster_body = None
        if type == "Blade":
            blade_data = xmlNode.find("BladeData")
            if blade_data != None:
                blade_body = xmlNode.attrib.get('body_name')
                holster_mesh = xmlNode.attrib.get('holster_mesh')
                holster_body = xmlNode.attrib.get('holster_body_name')

        return cls(id, name, type, mesh, blade_body, holster_mesh, holster_body)
    
    def update(self, module_name: str, packages: dict[str, list[Package]], cache: dict[str, tuple[int, int]]):
        self.calc_vertices(module_name, packages, cache)
    
    # The func is repeating
    def calc_vertices(self, module_name: str, packages: dict[str, list[Package]], cache: dict[str, tuple[int, int]]):
        meshes = [self.mesh, self.blade_body, self.holster_mesh, self.holster_body]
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
    
    def write_crafing_piece(self, xml_name: str):
        return tuple([self.id, self.name, xml_name, self.type, self.max_verts, self.min_verts])


    
