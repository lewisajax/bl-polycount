import re
from dataclasses import dataclass
from typing import Self
from xml.etree.ElementTree import Element

from lib.tpac.enums.asset_type import AssetType
from lib.tpac.package import Package
from lib.xml.nodes.crafted_item import CraftedItem
from lib.xml.nodes.item import Item

# Go through all the equipment sets and create a min/max verts for each
# At the end, keep the highest and lowest verts and also keep a ref to the 2 equipment set objects

@dataclass
class EquipmentSet(object):
    Item0: tuple[int, int]
    Item1: tuple[int, int]
    Item2: tuple[int, int]
    Item3: tuple[int, int]
    Item4: tuple[int, int]
    Head: tuple[int, int]
    Body: tuple[int, int]
    Leg: tuple[int, int]
    Gloves: tuple[int, int]
    Cape: tuple[int, int]
    Horse: tuple[int, int]
    HorseHarness: tuple[int, int]

    @classmethod
    def create_empty(cls):
        return cls(None, None, None, None, None, None, None, None, None, None, None, None)
    
    def is_bigger_than(self, equip_set: Self):
        this_verts = 0
        test_verts = 0

        # If the sets have non-vanilla item slots that have been added
        # Won't be the case 99% of the time 
        props = set()
        for prop, val in vars(equip_set).items():
            props.add(prop)
        for prop, val in vars(self).items():
            props.add(prop)

        for prop in props:
            if type(val) is tuple:
                test_slot_verts = getattr(equip_set, prop)
                if test_slot_verts != None:
                    high, _ = test_slot_verts
                    test_verts += high
                this_slot_verts = getattr(self, prop)
                if this_slot_verts != None:
                    high, _ = this_slot_verts
                    this_verts += high

        return this_verts > test_verts
    
    def is_smaller_than(self, equip_set: Self):
        this_verts = 0
        test_verts = 0

        props = set()
        for prop, val in vars(equip_set).items():
            props.add(prop)
        for prop, val in vars(self).items():
            props.add(prop)

        for prop in props:
            if type(val) is tuple:
                test_slot_verts = getattr(equip_set, prop)
                if test_slot_verts != None:
                    _, low = test_slot_verts
                    test_verts += low
                this_slot_verts = getattr(self, prop)
                if this_slot_verts != None:
                    _, low = this_slot_verts
                    this_verts += low

        return this_verts < test_verts




@dataclass
class EquipmentRoster(object):
    id: str
    sets: list[list[tuple[str, str]]]
    
    @classmethod
    def parse(cls, xmlNode: Element):
        id = xmlNode.attrib.get('id')
        sets: list[list[tuple[str, str]]] = []
        for setNode in xmlNode.iterfind("EquipmentSet"):
            items = []
            for equipmentNode in setNode.iterfind("Equipment"):
                item_id = equipmentNode.attrib.get('id')
                if item_id != None:
                    item_id = re.sub("Item\.", '', item_id)
                item_slot = equipmentNode.attrib.get('slot')
                items.append(tuple([item_id, item_slot]))
            sets.append(items)

        return cls(id, sets)
    
    # Can't type the modules param as I'll get a circular dependency. It contains the SubModules
    # Somethings gone wrong with the way I've structured the app but fuck it, full steam ahead
    def update(self, module_name: str, packages: dict[str, list[Package]], cache: dict[str, tuple[int, int]], modules: dict[str, object]):
        self.calc_vertices(module_name, packages, cache, modules)
    
    # The func is repeating
    def calc_vertices(self, module_name: str, packages: dict[str, list[Package]], cache: dict[str, tuple[int, int]], modules: dict[str, object]):
        curr_high_verts = None
        curr_low_verts = None
        high_set = None
        low_set = None
        item_cache: dict[str, tuple[int, int]] = dict()
        for set_items in self.sets:
            equipment_set = EquipmentSet.create_empty()
            new_high_verts = 0
            new_low_verts = 0
            for item in set_items:
                item_id, item_slot = item

                item_verts: tuple[int, int] = None
                if item_id in item_cache:
                    item_verts = item_cache[item_id]
                else:
                    for _, mod in modules.items():
                        if hasattr(mod, 'items') == False:
                            continue

                        item_files: dict[str, list[Item | CraftedItem]] = mod.items
                        hasFound = False
                        for (_, items) in item_files.items():
                            if hasFound:
                                break

                            for i in items:
                                if i.id == item_id:
                                    item_verts = tuple([i.max_verts, i.min_verts])
                                    item_cache[item_id] = item_verts
                                    hasFound = True
                                    break
                                
                if item_verts == None:
                    print(f"Couldn't find item {item_id}!")
                    continue
                            
                (high, low) = item_verts

                if hasattr(equipment_set, item_slot) == False:
                    setattr(equipment_set, item_slot, None)
                    print(f"Item {item_id} has an unrecognised item slot: {item_slot}!")

                slot_attr = getattr(equipment_set, item_slot)
                if slot_attr == None:
                    setattr(equipment_set, item_slot, item_verts)
                    new_high_verts += high
                    new_low_verts += low
                    continue

                # We shouldn't normally reach this point
                # This is just for equipment rosters/sets that have 2+ of the same item slot
                slot_high, slot_low = slot_attr
                if high > slot_high:
                    slot_high = high
                    new_high_verts += high
                
                if low < slot_low:
                    slot_low = low
                    new_low_verts += low    

                setattr(equipment_set, item_slot, tuple([slot_high, slot_low]))
                continue

            if curr_high_verts != None:
                if new_high_verts > curr_high_verts:
                    curr_high_verts = new_high_verts
                    high_set = equipment_set
            else:
                curr_high_verts = new_high_verts
                high_set = equipment_set
            
            if curr_low_verts != None:
                if new_low_verts < curr_low_verts:
                    curr_low_verts = new_low_verts
                    low_set = equipment_set
            else: 
                curr_low_verts = new_low_verts
                low_set = equipment_set
    
        self.max_verts = curr_high_verts
        self.min_verts = curr_low_verts
        self.max_set = high_set
        self.min_set = low_set



    
