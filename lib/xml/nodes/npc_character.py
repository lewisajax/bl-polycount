import re
import copy
from dataclasses import dataclass
from xml.etree.ElementTree import Element
from lib.tpac.enums.asset_type import AssetType
from lib.tpac.package import Package
from lib.xml.nodes.crafting_piece import CraftingPiece
from lib.xml.nodes.equipment_roster import EquipmentRoster, EquipmentSet
from lib.xml.nodes.item import Item

@dataclass
class NPCCharacter(object):
    id: str
    name: str
    occupation: str
    default_group: str
    culture: str
    is_hero: bool
    is_template: bool
    is_basic_troop: bool
    is_mercenary: bool
    equipment_rosters: EquipmentRoster
    equipment_sets: list[str]
    equipment_overrides: list[tuple[str, str]]

    @classmethod
    def parse(cls, xmlNode: Element):
        id = xmlNode.attrib.get('id')
        name = xmlNode.attrib.get('name')
        if name != None:
            name = re.sub("{=.*}", '', name)

        occupation = xmlNode.attrib.get('occupation')
        default_group = xmlNode.attrib.get('default_group')
        culture = xmlNode.attrib.get('culture')
        if culture != None:
            culture = re.sub("Culture\.", '', culture)
        is_hero = xmlNode.attrib.get('is_hero')
        is_template = xmlNode.attrib.get('is_template') # Optional
        is_basic_troop = xmlNode.attrib.get('is_basic_troop') # Optional
        is_mercenary = xmlNode.attrib.get('is_mercenary') # Optional

        equipments = xmlNode.find("Equipments")
        equipment_rosters = None
        equipment_sets = []
        equipment_overrides = []
        if equipments != None:
            rosters: list[list[tuple[str, str]]] = []
            for rosterNode in equipments.iterfind("EquipmentRoster"):
                items = []
                for equipmentNode in rosterNode.iterfind("equipment"):
                    item_id = equipmentNode.attrib.get('id')
                    if item_id != None:
                        item_id = re.sub("Item\.", '', item_id)
                    item_slot = equipmentNode.attrib.get('slot')
                    items.append(tuple([item_id, item_slot]))
                rosters.append(items)

            equipment_rosters = EquipmentRoster(None, rosters)

            for setNode in equipments.iterfind("EquipmentSet"):
                set_id = setNode.get('id')
                if set_id != None:
                    equipment_sets.append(set_id)

            for overrideNode in equipments.iterfind("equipment"):
                override_id = overrideNode.get('id')
                if override_id != None:
                    override_id = re.sub("Item\.", '', override_id)
                override_slot = overrideNode.get('slot')
                if override_id != None:
                    equipment_overrides.append(tuple([override_id, override_slot]))

        equipments = None
        return cls(id, name, occupation, default_group, culture,
                   is_hero == "true", is_template == "true",
                   is_basic_troop == "true", is_mercenary == "true",
                   equipment_rosters, equipment_sets, equipment_overrides)
    
    # No type because of circular dependency
    def update(self, module_name: str, packages: dict[str, list[Package]], cache: dict[str, tuple[int, int]], modules: dict[str, object]):
        if self.equipment_rosters != None:
            self.equipment_rosters.update(None, None, None, modules)

        self.calc_vertices(modules)

    
    def calc_vertices(self, modules: dict[str, object]):
        high_verts = 0
        low_verts = 0
        high_set: EquipmentSet = None
        low_set: EquipmentSet = None

        # Sets will be EquipmentRosters for the equipment_sets
        # These will already have their verts summed up
        sets: list[EquipmentRoster] = None
        if self.equipment_sets != None:
            sets = []
            for set_id in self.equipment_sets:
                hasFound = False
                for _, mod in modules.items():
                    if hasFound:
                        break
                    
                    if hasattr(mod, 'equipment_rosters') == False:
                        continue

                    mod_rosters: dict[str, list[EquipmentRoster]] = mod.equipment_rosters
                    for (_, rosters) in mod_rosters.items():
                        if hasFound:
                            break

                        for roster in rosters:
                            if roster.id == set_id:
                                sets.append(roster)
                                hasFound = True
                                break

            for e_set in sets:
                if high_set == None and low_set == None:
                    high_set = e_set.max_set
                    low_set = e_set.min_set
                    continue
                if e_set.max_set.is_bigger_than(high_set):
                    high_set = e_set.max_set
                if e_set.min_set.is_smaller_than(low_set):
                    low_set = e_set.min_set

        if self.equipment_rosters != None:
            if high_set == None and low_set == None:
                high_set = self.equipment_rosters.max_set
                low_set = self.equipment_rosters.min_set
            
            if self.equipment_rosters.max_set != None:
                if self.equipment_rosters.max_set.is_bigger_than(high_set):
                    high_set = self.equipment_rosters.max_set
            
            if self.equipment_rosters.min_set != None:
                if self.equipment_rosters.min_set.is_smaller_than(low_set):
                    low_set = self.equipment_rosters.min_set
  
        # The equipment overrides always take the place of whichever slot they're assigned to 
        # overrides: list[tuple[str, Item]] = None
        override_slots: list[str] = []
        overrides: EquipmentSet = None
        if self.equipment_overrides != None:
            overrides = EquipmentSet.create_empty()
            for i in reversed(list(range(len(self.equipment_overrides)))):
                item_id, item_slot = self.equipment_overrides[i]

                hasFound = False
                for _, mod in modules.items():
                    if hasFound:
                        break
                    
                    if hasattr(mod, 'items') == False:
                        continue

                    mod_items: dict[str, list[Item]] = mod.items
                    for (_, items) in mod_items.items():
                        if hasFound:
                            break

                        for item in items:
                            if item.id == item_id:
                                if hasattr(overrides, item_slot) == True:
                                    slot_val: tuple[int, int] | None = getattr(overrides, item_slot)
                                    if slot_val != None:
                                        slot_high, slot_low = slot_val
                                        if item.max_verts > slot_high:
                                            slot_high = item.max_verts
                                        if item.min_verts < slot_low:
                                            slot_low = item.min_verts
                                        setattr(overrides, item_slot, tuple([slot_high, slot_low]))
                                else:
                                    setattr(overrides, item_slot, tuple([item.max_verts, item.min_verts]))
                                override_slots.append(item_slot)
                                hasFound = True
                                self.equipment_overrides.pop(i)
                                break
            
            if len(self.equipment_overrides) > 0:
                print(f"Couldn't find some equipment overrides for {self.id}")

        if overrides != None:
            if high_set != None and low_set != None:
                # Don't want to mutate the references as they will be used again
                high_set = copy.deepcopy(high_set)
                low_set = copy.deepcopy(low_set)
                for slot in override_slots:
                    slot_verts: tuple[int, int] = getattr(overrides, slot)
                    setattr(high_set, slot, slot_verts)
                    setattr(low_set, slot, slot_verts)
            else:
                high_set = overrides
                low_set = overrides

        if high_set != None and low_set != None:
            for prop, val in vars(high_set).items():
                if type(val) is tuple:
                    high_slot_verts = getattr(high_set, prop)
                    if high_slot_verts != None:
                        high_slot_high, _ = high_slot_verts
                        high_verts += high_slot_high
                    
                    low_slot_verts = getattr(low_set, prop)
                    if low_slot_verts != None:
                        _, low_slot_low = low_slot_verts
                        low_verts += low_slot_low
    
        self.max_verts = high_verts
        self.min_verts = low_verts
    
    def write_npc_character(self, xml_name: str):
        return tuple([self.id, self.name, xml_name, self.max_verts, self.min_verts,
                      self.occupation, self.default_group, self.culture, 
                      'Yes' if self.is_hero else '', 
                      'Yes' if self.is_template else '', 
                      'Yes' if self.is_basic_troop else '', 
                      'Yes' if self.is_mercenary else ''])


    
