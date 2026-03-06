import uuid
from dataclasses import dataclass, field
from lib.tpac.entities.asset import Asset
from lib.tpac.metadata.asset import AssetMetadata
from lib.tpac.types import Vec4f
from utils.binary_reader import BinaryReader

@dataclass
class MaterialMetadata(AssetMetadata):
    version: int
    billboard_uuid: uuid.UUID
    sub_version: int
    flags: list[str]
    vertex_layout_flags: list[str]
    blend_mode: str
    shader_guid: uuid.UUID
    texture_dependencies: list[tuple[int, uuid.UUID]]
    alpha_test: float
    shader_material_flags: list[str]
    area_map_scale: float = 1.0
    area_map_amount: float = .65
    detail_normal_scale: float = 1.0
    normal_map_power: float = 1.0
    mesh_vector_arg_one: Vec4f = field(default_factory=lambda: Vec4f.zero())
    mesh_vector_arg_two: Vec4f = field(default_factory=lambda: Vec4f.zero())
    mesh_factor_one_colour_multiplier: Vec4f = field(default_factory=lambda: Vec4f.zero())
    mesh_factor_two_colour_multiplier: Vec4f = field(default_factory=lambda: Vec4f.zero())
    render_order: int = 0
    mipmap_bias: float = 0.0
    parallax_amount: float = 0.0
    parallax_offset: float = 0.5
    ambient_occlusion_coef: float = 1.0
    specular_coef: float = 1.0
    gloss_coef: float = 1.0
    exposure_compensation: float = 1.0

    @classmethod
    def read(cls, stream: BinaryReader, asset: Asset):
        version: int = stream.read_uint32()
        billboard_guid: uuid.UUID = stream.read_guid()
        sub_version: int = stream.read_uint32()
        stream.read(4) # Unknown
        flags: list[str] = stream.read_sized_string_list()
        stream.read(4) # Unknown
        vertex_flags: list[str] = stream.read_sized_string_list()
        blend_mode: str = stream.read_sized_string()
        shader_guid: uuid.UUID = stream.read_guid()

        textures = list()
        num_textures: int = stream.read_int32()
        for x in range(num_textures):
            texture_index: int = stream.read_int32()
            texture_guid: uuid.UUID = stream.read_guid()
            textures.append(tuple(texture_index, texture_guid))

        alpha_test: float = stream.read_float()
        shader_materials_flags = stream.read_sized_string_list()
        instance: MaterialMetadata = cls(version, billboard_guid, sub_version, flags, vertex_flags, 
                                         blend_mode, shader_guid, textures, alpha_test, shader_materials_flags)
        
        instance.area_map_scale = stream.read_float()
        instance.area_map_amount = stream.read_float()
        instance.detail_normal_scale = stream.read_float()
        instance.normal_map_power = stream.read_float()
        instance.mesh_vector_arg_one = stream.read_vec4()
        instance.mesh_vector_arg_two = stream.read_vec4()
        instance.mesh_factor_one_colour_multiplier = stream.read_vec4()
        instance.mesh_factor_two_colour_multiplier = stream.read_vec4()
        instance.render_order = stream.read_int32()
        instance.mipmap_bias = stream.read_float()
        instance.specular_coef = stream.read_float()
        instance.gloss_coef = stream.read_float()

        instance.parallax_amount = stream.read_float()
        if (sub_version >= 1):
            instance.parallax_offset = stream.read_float()

        instance.ambient_occlusion_coef = stream.read_float()
        if (sub_version >= 2):
            instance.exposure_compensation = stream.read_float() # 1.8.0
        
        return instance
