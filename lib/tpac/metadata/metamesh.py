from logging import warning
from uuid import UUID
from dataclasses import dataclass
from lib.tpac.entities.asset import Asset
from lib.tpac.metadata.asset import AssetMetadata
from lib.tpac.types import Vec3f, Vec4f
from utils.binary_reader import BinaryReader

@dataclass
class BoundingBox():
    min: Vec3f
    max: Vec3f
    centre: Vec3f
    bounding_sphere_radius: float

    @classmethod
    def read(cls, stream: BinaryReader):
        min: Vec3f = stream.read_vec4_as_vec3()
        max: Vec3f = stream.read_vec4_as_vec3()
        centre: Vec3f = stream.read_vec4_as_vec3()
        bounding_sphere_radius: float = stream.read_float()
        return cls(min, max, centre, bounding_sphere_radius)
    
@dataclass
class ClothingMaterial():
    name: str
    bending_stiffness: float
    shearing_stiffness: float
    stretching_stiffness: float
    anchor_stiffness: float
    damping: float
    gravity: float
    linear_inertia: float
    air_drag_multiplier: float
    wind: float
    max_linear_velocity: float = -1.0
    linear_velocity_multiplier: float = 1.0

    @classmethod
    def read(cls, stream: BinaryReader):
        name: str = stream.read_sized_string()
        bending_stiffness: float = stream.read_float()
        shearing_stiffness: float = stream.read_float()
        stretching_stiffness: float = stream.read_float()
        anchor_stiffness: float = stream.read_float()
        damping: float = stream.read_float()
        gravity: float = stream.read_float()
        linear_inertia: float = stream.read_float()
        air_drag_multiplier: float = stream.read_float()
        wind: float = stream.read_float()
        return cls(name, bending_stiffness, shearing_stiffness, 
                   stretching_stiffness, anchor_stiffness, damping, 
                   gravity, linear_inertia, air_drag_multiplier, wind)

@dataclass
class MeshMetadata():
    is_complete_mesh: bool
    lod: int
    second_material: UUID
    sub_version: int
    mesh_guid: UUID
    mesh_name: str
    flags: list[str]
    material_guid: UUID
    factor_one_colour: Vec4f
    factor_two_colour: Vec4f
    vector_arg_one: Vec4f
    vector_arg_two: Vec4f
    vertex_key_count: int
    position_count: int
    face_count: int
    vertex_count: int
    skin_data_size: int
    bounding_box: BoundingBox
    material_flags: list[str]
    clothing_material: ClothingMaterial

    @classmethod
    def read(cls, stream: BinaryReader):
        is_complete_mesh: bool = stream.read_bool()
        lod: int = stream.read_int32()
        stream.read(4) # Unknown
        second_material: UUID = stream.read_guid()
        sub_version: int = stream.read_uint32()
        mesh_guid: UUID = stream.read_guid()
        mesh_name: str = stream.read_sized_string()
        stream.read(4) # Unknown
        flags: list[str] = stream.read_sized_string_list()
        material_guid: UUID = stream.read_guid()
        factor_one_colour: Vec4f = stream.read_vec4()
        factor_two_colour: Vec4f = stream.read_vec4()
        vector_arg_one: Vec4f = stream.read_vec4()
        vector_arg_two: Vec4f = stream.read_vec4()
        vertex_key_count: int = stream.read_int32()
        position_count: int = stream.read_int32()
        face_count: int = stream.read_int32()
        vertex_count: int = stream.read_int32()
        skin_data_size: int = stream.read_int32()
        bounding_box_type: int = stream.read_int32()
        if (bounding_box_type != 0):
            warning(f"Invalid bounding box type: {bounding_box_type}")
        bounding_box: BoundingBox = BoundingBox.read(stream)
        stream.read(4) # Unknown
        material_flags: list[str] = stream.read_sized_string_list()
        stream.read(4) # Unknown
        clothing_material: ClothingMaterial = ClothingMaterial.read(stream)
        stream.read(4) # Unknown
        stream.read(1) # Unknown bool
        stream.read(1) # Unknown bool

        if (sub_version >= 1):
            clothing_material.max_linear_velocity = stream.read_float()
            clothing_material.linear_velocity_multiplier = stream.read_float()
            stream.read(1) # Unknown bool

        return cls(is_complete_mesh, lod, second_material, sub_version, mesh_guid, 
                   mesh_name, flags, material_guid, factor_one_colour, 
                   factor_two_colour, vector_arg_one, vector_arg_two, 
                   vertex_key_count, position_count, face_count, vertex_count, 
                   skin_data_size, bounding_box, material_flags, clothing_material)

@dataclass
class MetaMeshMetadata(AssetMetadata):
    version: int
    material_guid: UUID
    cloth_metamesh_guid: UUID
    cloth_string: str | None
    meshes: list[MeshMetadata]
    original_metamesh_guid: UUID
    variations: list[UUID]

    @classmethod
    def read(cls, stream: BinaryReader, asset: Asset):
        version: int = stream.read_uint32()
        material_guid: UUID = stream.read_guid()
        stream.read(4) # Unknown
        stream.read_sized_string() # Unknown
        cloth_metamesh_guid: UUID = stream.read_guid()

        cloth_string: str | None = None
        if (version >= 1):
            stream.read(4) # Unknown
            cloth_uint: int = stream.read_uint32() # Unknown
            if (cloth_uint > 0):
                cloth_string = stream.read_sized_string()
        
        num_meshes: int = stream.read_uint32()
        meshes: list[MeshMetadata] = list()
        for x in range(num_meshes):
            meshes.append(MeshMetadata.read(stream))
        
        original_metamesh_guid: UUID = stream.read_guid()
        num_variations: int = stream.read_uint32()
        variations: list[UUID] = list() # _slim, _converted
        for x in range(num_variations):
            variations.append(stream.read_guid())
        
        stream.read(1) # Unknown bool
        stream.read(1) # Unknown bool

        return cls(version, material_guid, cloth_metamesh_guid, 
                   cloth_string, meshes, original_metamesh_guid, variations)
