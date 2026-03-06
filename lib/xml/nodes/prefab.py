from dataclasses import dataclass
from xml.etree.ElementTree import Element
from typing import Self

from lib.tpac.entities.metamesh import MetaMesh
from lib.tpac.entities.asset import Asset
from lib.tpac.enums.asset_type import AssetType
from lib.tpac.metadata.metamesh import MeshMetadata
from lib.tpac.package import Package

# Sums all the sub game entity vertices for each top-level game entity
# Atm, if a game_entity has the 'base' level flag enabled, I'm assuming that it's used for all levels
# This might not be the case though, since a prefab can show for level_3 etc but not for base

@dataclass
class Prefab(object):
    # Required
    name: str
    phys_shape: str
    metameshes: list[str]
    sub_meshes: list[str]
    levels: dict[str, list[str]]
    children: list[Self]
    
    # Still need to parse the body meshes and add them to the vertex sum
    @classmethod
    def parse(cls, xmlNode: Element, sub_meshes: list[str] = None, levels: dict[str, list[str]] = None):
        name = xmlNode.attrib.get('name')

        phys_shape: str = None
        physicsNode = xmlNode.find("physics")
        if (physicsNode != None):
            phys_shape = physicsNode.attrib.get("shape")

        temp_meshes: list[str] = [] # Need to keep a small local copy for the levels
        # All the child prefabs will be cut off at the end so it doesn't matter if they share the same metamesh arr
        metameshes: list[str] = sub_meshes if sub_meshes != None else []
        componentsNode = xmlNode.find("components")
        if (componentsNode != None):
            for node in componentsNode.iterfind("meta_mesh_component"):
                if (node.tag == "meta_mesh_component"):
                    metamesh_name = node.attrib.get("name")
                    metameshes.append(metamesh_name) 
                    temp_meshes.append(metamesh_name)

        if levels == None:
            levels: dict[str, list[str]] = dict()

        levelsNode = xmlNode.find("levels")
        level_names: set[str] = set()
        if (levelsNode != None):
            for node in levelsNode.iterfind("level"):
                if (node.tag == "level"):
                    level_name = node.attrib.get("name")
                    level_names.add(level_name)
        else:
            level_names.add("base") # If there's no levels xml node then I believe the prefab is loaded on all levels
        
        # We build out the mesh lists for each level of the prefab
        # siege, level_1, level_2 etc
        for level_name in level_names:
            if level_name not in levels:
                levels[level_name] = []

            for mesh_name in temp_meshes: # It's usually just the 1 metamesh for a game_entity
                # If a prefab has the base level applied as well as other levels, then we only add the mesh to the base list
                if level_name != 'base' and 'base' in level_names:
                    break
                levels[level_name].append(mesh_name)

        sub_meshes = sub_meshes if sub_meshes != None else [] # We make 1 big list of all the meshes that are used to make the top-level prefab
        children: list[Prefab] = []
        childrenNodes = xmlNode.find("children")
        if (childrenNodes != None):
            for node in childrenNodes.iterfind("game_entity"):
                if (node.tag == "game_entity"):
                    children.append(Prefab.parse(node, sub_meshes, levels))

        return cls(name, phys_shape, metameshes, sub_meshes, levels, children)
    
    def update(self, module_name: str, packages: dict[str, list[Package]], cache: dict[str, tuple[int, int]]):
        self.num_entities = 1
        self.num_entities += self.calc_num_entities()
        self.children.clear()
        self.children = None

        self.calc_vertices(module_name, packages, cache)

    # Need to sort out the different level's mesh lists. What we're doing now is not correct but it gets us close to the actual vert count so I'm happy with that for now.
    def calc_vertices(self, module_name: str, packages: dict[str, list[Package]], cache: dict[str, tuple[int, int]]):
        # Easier to mix the main metameshes with the sub meshes
        for mesh in self.metameshes:
            self.sub_meshes.append(mesh)

        # There's a high chance that the prefab's metameshes will be in the same module
        module_packages = packages.get(module_name)
        if module_packages != None:
            for i in reversed(list(range(len(self.sub_meshes)))):
                mesh_name = self.sub_meshes[i]
                if (mesh_name in cache):
                    self.sub_meshes.pop(i)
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
                            isFound = True
                            self.sub_meshes.pop(i)
                            break
        
        # We didn't find all the meshes in the same module as the prefabs, so now we look at the assetpackages for the other modules
        if len(self.sub_meshes) > 0:
            for (asset_module, other_module_packages) in packages.items():
                # We've already gone through the related module for these prefabs
                if asset_module == module_name:
                    continue

                for i in reversed(list(range(len(self.sub_meshes)))):
                    mesh_name = self.sub_meshes[i]
                    if (mesh_name in cache):
                        self.sub_meshes.pop(i)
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
                                isFound = True
                                self.sub_meshes.pop(i)
                                break

        base_high = 0
        base_low = 0
        level_verts: list[tuple[str, int, int]] = []
        if ('base' in self.levels):
            for mesh_name in self.levels['base']:
                (high, low) = cache[mesh_name]
                base_high += high
                base_low += low
            level_verts.append(tuple(['base', base_high, base_low]))

        for (level_name, level_meshes) in self.levels.items():
            if (level_name == "base"):
                continue
            high_verts = 0
            low_verts = 0
            for mesh_name in level_meshes:
                (high, low) = cache[mesh_name]
                high_verts += high
                low_verts += low
            level_verts.append(tuple([level_name, high_verts + base_high, low_verts + base_low]))

        self.level_verts = level_verts
        self.levels.clear()
        self.levels = None
    
    # We'd need to do num_entities for each level
    def calc_num_entities(self):
        tally = 0
        for child in self.children:
            tally += child.calc_num_entities()

        return tally

    def write_prefab(self):
        rows: list[tuple] = []

        for (level_name, high_verts, low_verts) in self.level_verts:
            if high_verts <= 0 and low_verts <= 0:
                continue

            rows.append(tuple([self.name, level_name if level_name != 'base' else "", high_verts, low_verts ]))
        return rows


    
