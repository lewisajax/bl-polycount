import os
import csv
from typing import Self
from xml.etree import ElementTree
from lib.tpac.package import Package
from lib.xml.nodes.crafting_piece import CraftingPiece
from lib.xml.nodes.crafted_item import CraftedItem
from lib.xml.nodes.equipment_roster import EquipmentRoster
from lib.xml.nodes.item import Item
from lib.xml.nodes.npc_character import NPCCharacter
from lib.xml.nodes.prefab import Prefab

class SubModule():
    def __init__(self, file_path):
        self.dir_path = file_path
        new_path = os.path.join(file_path, "SubModule.xml")
        with open(new_path, 'rb') as xml_file:
            tree = ElementTree.parse(xml_file)
            if (tree == None):
                raise IOError("The xml file was not parsed!")
        
            self.read_submodule(tree.getroot())
    
    def read_submodule(self, root):
        self.id = root.find("Id").get("value")
        self.name = root.find("Name").get("value")

        self.xmlPaths: dict[str, list[str]] = dict()
        xmlsNode = root.find("Xmls")
        for xmlNode in xmlsNode.iter():
            if (xmlNode.tag == "XmlNode"):
                xmlName = xmlNode.find("XmlName")
                if xmlName == None:
                    continue

                name: str = xmlName.get("id")
                path: str = xmlName.get("path")

                if (name not in self.xmlPaths):
                    self.xmlPaths[name] = []

                self.xmlPaths[name].append(path.removesuffix(".xml"))

    def read_crafting_pieces(self, packages: dict[str, list[Package]], cache: dict[str, tuple[int, int]]):
        self.crafting_pieces: dict[str, list[CraftingPiece]] = dict() # { xml_file: [...] }
        md_path = os.path.join(self.dir_path, "ModuleData")
        if os.path.isdir(md_path) == False:
            return
        
        paths = self.xmlPaths.get("CraftingPieces")
        if paths != None:
            for x in reversed(range(len(paths[:]))):
                path = paths[x]
                file_path = os.path.join(md_path, path)
                if (os.path.isdir(file_path)):
                    paths.pop(x)
                    subpaths = os.listdir(file_path)
                    for spath in subpaths:
                        paths.append(path + '/' + spath)

            for path in paths:
                self.crafting_pieces[path] = []
                file_path = os.path.join(md_path, path.removesuffix(".xml"))
                if os.path.isdir(file_path):
                    continue
                with open(file_path + '.xml', 'rb') as xml_file:
                    tree = ElementTree.parse(xml_file)
                    if (tree == None):
                        raise IOError("The xml file was not parsed!")
                    
                    root = tree.getroot()
                    for itemNode in root.iterfind("CraftingPiece"):
                        if (itemNode.tag != "CraftingPiece"):
                            continue

                        self.crafting_pieces[path].append(CraftingPiece.parse(itemNode))
                    
                    xml_file.close()

        self.update_crafting_pieces(packages, cache)
    
    def read_items(self, packages: dict[str, list[Package]], cache: dict[str, tuple[int, int]]):
        if hasattr(self,'items') == False:
            self.items: dict[str, list[Item | CraftedItem]] = dict()
        md_path = os.path.join(self.dir_path, "ModuleData")
        if os.path.isdir(md_path) == False:
            return
        
        paths = self.xmlPaths.get("Items")
        if paths != None:
            for x in reversed(range(len(paths[:]))):
                path = paths[x]
                # This should work for 3+ deep folders as the full path gets put in the submodule.xml
                file_path = os.path.join(md_path, path)
                if (os.path.isdir(file_path)):
                    paths.pop(x)
                    subpaths = os.listdir(file_path)
                    for spath in subpaths:
                        paths.append(path + '/' + spath)

            for path in paths:
                if path not in self.items:
                    self.items[path] = []
                file_path = os.path.join(md_path, path.removesuffix(".xml"))
                if os.path.isdir(file_path):
                    continue
                with open(file_path + '.xml', 'rb') as xml_file:
                    tree = ElementTree.parse(xml_file)
                    if (tree == None):
                        raise IOError("The xml file was not parsed!")
                    
                    root = tree.getroot()
                    for itemNode in root.iterfind("Item"):
                        if (itemNode.tag != "Item"):
                            continue

                        self.items[path].append(Item.parse(itemNode))
                    
                    xml_file.close()

        self.update_items(packages, cache)

    def read_crafted_items(self, packages: dict[str, list[Package]], cache: dict[str, tuple[int, int]], modules: dict[str, Self] ):
        if hasattr(self,'items') == False:
            self.items: dict[str, list[Item | CraftedItem]] = dict()
        md_path = os.path.join(self.dir_path, "ModuleData")
        if os.path.isdir(md_path) == False:
            return
        
        paths = self.xmlPaths.get("Items")
        if paths != None:
            for x in reversed(range(len(paths[:]))):
                path = paths[x]
                file_path = os.path.join(md_path, path)
                if (os.path.isdir(file_path)):
                    paths.pop(x)
                    subpaths = os.listdir(file_path)
                    for spath in subpaths:
                        paths.append(path + '/' + spath)

            for path in paths:
                if path not in self.items:
                    self.items[path] = []
                file_path = os.path.join(md_path, path.removesuffix(".xml"))
                if os.path.isdir(file_path):
                    continue
                with open(file_path + '.xml', 'rb') as xml_file:
                    tree = ElementTree.parse(xml_file)
                    if (tree == None):
                        raise IOError("The xml file was not parsed!")
                    
                    root = tree.getroot()
                    for itemNode in root.iterfind("CraftedItem"):
                        if (itemNode.tag != "CraftedItem"):
                            continue

                        self.items[path].append(CraftedItem.parse(itemNode))
                    
                    xml_file.close()

        self.update_crafted_items(modules)

    def read_equipment_rosters(self, packages: dict[str, list[Package]], cache: dict[str, tuple[int, int]], modules: dict[str, Self]):
        if hasattr(self,'equipment_rosters') == False:
            self.equipment_rosters: dict[str, list[Item | CraftedItem]] = dict()
        md_path = os.path.join(self.dir_path, "ModuleData")
        if os.path.isdir(md_path) == False:
            return
        
        paths = self.xmlPaths.get("EquipmentRosters")
        if paths != None:
            for x in reversed(range(len(paths[:]))):
                path = paths[x]
                file_path = os.path.join(md_path, path)
                if (os.path.isdir(file_path)):
                    paths.pop(x)
                    subpaths = os.listdir(file_path)
                    for spath in subpaths:
                        paths.append(path + '/' + spath)

            for path in paths:
                if path not in self.equipment_rosters:
                    self.equipment_rosters[path] = []
                file_path = os.path.join(md_path, path.removesuffix(".xml"))
                if os.path.isdir(file_path):
                    continue
                with open(file_path + '.xml', 'rb') as xml_file:
                    tree = ElementTree.parse(xml_file)
                    if (tree == None):
                        raise IOError("The xml file was not parsed!")
                    
                    root = tree.getroot()
                    for itemNode in root.iterfind("EquipmentRoster"):
                        if (itemNode.tag != "EquipmentRoster"):
                            continue

                        self.equipment_rosters[path].append(EquipmentRoster.parse(itemNode))
                    
                    xml_file.close()

        self.update_equipment_rosters(packages, cache, modules)

    def read_prefabs(self, packages: dict[str, list[Package]], cache: dict[str, tuple[int, int]]):
        self.prefabs: list[Prefab] = []
        prefabs_path = os.path.join(self.dir_path, "Prefabs")
        if os.path.isdir(prefabs_path) == False:
            return
        
        paths = os.listdir(prefabs_path)
        for path in paths:
            file_path = os.path.join(prefabs_path, path)
            if os.path.isdir(file_path):
                continue
            with open(file_path, 'rb') as xml_file:
                tree = ElementTree.parse(xml_file)
                if (tree == None):
                    raise IOError("The xml file was not parsed!")
                
                root = tree.getroot()
                for prefabNode in root.iterfind("game_entity"):
                    if (prefabNode.tag == "game_entity"):
                        prefab = Prefab.parse(prefabNode)
                        self.prefabs.append(prefab)
                
                xml_file.close()
        
        self.update_prefabs(packages, cache)

    def read_npc_characters(self, packages: dict[str, list[Package]], cache: dict[str, tuple[int, int]], modules: dict[str, Self]):
        if hasattr(self,'npc_characters') == False:
            self.npc_characters: dict[str, list[NPCCharacter]] = dict()
        md_path = os.path.join(self.dir_path, "ModuleData")
        if os.path.isdir(md_path) == False:
            return
        
        paths = self.xmlPaths.get("NPCCharacters")
        if paths == None:
            paths = []
        
        # Native uses MPCharacters for the container even though all the nodes are NPCCharacter
        if self.xmlPaths.get("MPCharacters") != None:
            paths = paths + self.xmlPaths.get("MPCharacters")

        if paths != None:
            for x in reversed(range(len(paths[:]))):
                path = paths[x]
                file_path = os.path.join(md_path, path)
                if (os.path.isdir(file_path)):
                    paths.pop(x)
                    subpaths = os.listdir(file_path)
                    for spath in subpaths:
                        paths.append(path + '/' + spath)

            for path in paths:
                if path not in self.npc_characters:
                    self.npc_characters[path] = []
                file_path = os.path.join(md_path, path.removesuffix(".xml"))
                if os.path.isdir(file_path):
                    continue
                with open(file_path + '.xml', 'rb') as xml_file:
                    tree = ElementTree.parse(xml_file)
                    if (tree == None):
                        raise IOError("The xml file was not parsed!")
                    
                    root = tree.getroot()
                    for itemNode in root.iterfind("NPCCharacter"):
                        if (itemNode.tag != "NPCCharacter"):
                            continue

                        self.npc_characters[path].append(NPCCharacter.parse(itemNode))
                    
                    xml_file.close()

        self.update_npc_characters(packages, cache, modules)

    def update():
        pass

    def update_crafting_pieces(self, packages: dict[str, list[Package]], cache: dict[str, tuple[int, int]]):
        if self.crafting_pieces != None:
            for (_, pieces) in self.crafting_pieces.items():
                for piece in pieces:
                    piece.update(self.name, packages, cache)

    def update_items(self, packages: dict[str, list[Package]], cache: dict[str, tuple[int, int]]):
        if self.items != None:
            for (_, items) in self.items.items():
                for item in items:
                    if type(item) is Item: 
                        item.update(self.name, packages, cache)
    
    def update_crafted_items(self, modules: dict[str, Self]):
        if self.items != None:
            for (_, items) in self.items.items():
                for item in items:
                    if type(item) is CraftedItem: 
                        item.update(modules)
    
    def update_equipment_rosters(self, packages: dict[str, list[Package]], cache: dict[str, tuple[int, int]], modules: dict[str, Self]):
        if self.items != None:
            for (_, sets) in self.equipment_rosters.items():
                for equipment in sets:
                    equipment.update(self.name, packages, cache, modules)
    
    def update_npc_characters(self, packages: dict[str, list[Package]], cache: dict[str, tuple[int, int]], modules: dict[str, Self]):
        if self.npc_characters != None:
            for (_, characters) in self.npc_characters.items():
                for character in characters:
                    character.update(self.name, packages, cache, modules)

    def update_prefabs(self, packages: dict[str, list[Package]], cache: dict[str, tuple[int, int]]):
        if self.prefabs != None:
            for prefab in self.prefabs:
                prefab.update(self.name, packages, cache)

    def write_packages(self, module_name: str, packages: list[Package], out_dir: str):
        data: list[tuple] = []
        for package in packages:
            rows = package.write_package()
            if rows != None:
                for row in rows:
                    data.append(row)
        
        if len(data) <= 0:
            return
        
        with open(os.path.join(out_dir, f"{module_name}.Meshes.csv"), "w", encoding="utf-8", newline='') as file:
            writer = csv.writer(file, delimiter=",", quotechar='"')
            writer.writerow(["Name", "Source", "Max Verts", "Min Verts"])
            writer.writerows(data)
            file.close()

        data.clear()
        data = None

    def write_crafting_pieces(self, module_name: str, out_dir: str):
        data: list[tuple] = []
        for (xml_name, pieces) in self.crafting_pieces.items():
            for piece in pieces:
                row = piece.write_crafing_piece(xml_name)
                if row != None:
                    data.append(row)

        if len(data) <= 0:
            return
        
        with open(os.path.join(out_dir, f"{module_name}.CraftingPieces.csv"), "w", encoding="utf-8", newline='') as file:
            writer = csv.writer(file, delimiter=",", quotechar='"')
            writer.writerow(["Id", "Name", "Source", "Type", "Max Verts", "Min Verts"])
            writer.writerows(data)
            file.close()

        data.clear()
        data = None

    def write_items(self, module_name: str, out_dir: str):
        data: list[tuple] = []
        for (xml_name, items) in self.items.items():
            for item in items:
                row = item.write_item(xml_name)
                if row != None:
                    data.append(row)

        if len(data) <= 0:
            return
        
        with open(os.path.join(out_dir, f"{module_name}.Items.csv"), "w", encoding="utf-8", newline='') as file:
            writer = csv.writer(file, delimiter=",", quotechar='"')
            writer.writerow(["Id", "Name", "Source", "Type", "Max Verts", "Min Verts", "Has Blade", "Has Guard", "Has Handle", "Has Pommel"])
            writer.writerows(data)
            file.close()

        data.clear()
        data = None
    
    def write_npc_characters(self, module_name: str, out_dir: str):
        data: list[tuple] = []
        for (xml_name, characters) in self.npc_characters.items():
            for character in characters:
                row = character.write_npc_character(xml_name)
                if row != None:
                    data.append(row)

        if len(data) <= 0:
            return
        
        with open(os.path.join(out_dir, f"{module_name}.NPCCharacters.csv"), "w", encoding="utf-8", newline='') as file:
            writer = csv.writer(file, delimiter=",", quotechar='"')
            writer.writerow(["Id", "Name", "Source", "Max Verts", "Min Verts", "Occupation", "Default Group", "Culture", 
                             "Is Hero", "Is Template", "Is Basic Troop", "Is Mercenary"])
            writer.writerows(data)
            file.close()

        data.clear()
        data = None
    
    def write_prefabs(self, module_name: str, out_dir: str):
        data: list[tuple] = []
        for prefab in self.prefabs:
            rows = prefab.write_prefab()
            if rows != None:
                for row in rows:
                    data.append(row)

        if len(data) <= 0:
            return
        
        with open(os.path.join(out_dir, f"{module_name}.Prefabs.csv"), "w", encoding="utf-8", newline='') as file:
            writer = csv.writer(file, delimiter=",", quotechar='"')
            writer.writerow(["Name", "Level", "Max Verts", "Min Verts"])
            writer.writerows(data)
            file.close()

        data.clear()
        data = None
