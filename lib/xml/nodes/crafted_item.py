import re
from dataclasses import dataclass
from xml.etree.ElementTree import Element
from lib.tpac.enums.asset_type import AssetType
from lib.tpac.package import Package
from lib.xml.nodes.crafting_piece import CraftingPiece

@dataclass
class CraftedItem(object):
    id: str
    name: str
    type: str
    pieces: list[str]
    has_blade: bool
    has_guard: bool
    has_handle: bool
    has_pommel: bool

    @classmethod
    def parse(cls, xmlNode: Element):
        id = xmlNode.attrib.get('id')
        type = xmlNode.attrib.get('crafting_template')
        name = xmlNode.attrib.get('name')
        if name != None:
            name = re.sub('{=.*}', '', name)

        pieces = None
        has_blade = False
        has_guard = False
        has_handle = False
        has_pommel = False
        pieces_node = xmlNode.find("Pieces")
        if pieces_node != None:
            pieces = []
            for piece_node in pieces_node:
                piece_id = piece_node.attrib.get('id')
                piece_type = piece_node.attrib.get('Type')

                pieces.append(piece_id)

                if piece_type == None:
                    continue
                
                match(piece_type):
                    case "Blade": has_blade = True
                    case "Guard": has_guard = True
                    case "Handle": has_handle = True
                    case "Pommel": has_pommel = True

        return cls(id, name, type, pieces, has_blade, has_guard, has_handle, has_pommel)
    
    # No type because of circular dependency
    def update(self, modules: dict[str, object]):
        self.calc_vertices(modules)
    
    # The func is repeating
    def calc_vertices(self, modules: dict[str, object]):
        high_verts = 0
        low_verts = 0

        if self.pieces != None:
            for i in reversed(list(range(len(self.pieces)))):
                piece_id = self.pieces[i]

                hasFound = False
                for _, mod in modules.items():
                    if hasFound:
                        break
                    
                    if hasattr(mod, 'crafting_pieces') == False:
                        continue

                    crafting_pieces: dict[str, list[CraftingPiece]] = mod.crafting_pieces
                    for (_, pieces) in crafting_pieces.items():
                        if hasFound:
                            break

                        for piece in pieces:
                            if piece.id == piece_id:
                                high_verts += piece.max_verts
                                low_verts += piece.min_verts
                                hasFound = True
                                self.pieces.pop(i)
                                break
            
            if len(self.pieces) > 0:
                print(f"Couldn't find some crafting pieces for {self.id}")
            
            self.pieces.clear()
            self.pieces = None
    
        self.max_verts = high_verts
        self.min_verts = low_verts
    
    def write_item(self, xml_name: str):
        return tuple([self.id, self.name, xml_name, self.type, self.max_verts, self.min_verts, 
                      'Yes' if self.has_blade else '', 
                      'Yes' if self.has_guard else '', 
                      'Yes' if self.has_handle else '', 
                      'Yes' if self.has_pommel else ''])


    
