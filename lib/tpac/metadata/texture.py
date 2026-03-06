from dataclasses import dataclass
from uuid import UUID
from lib.tpac.entities.asset import Asset
from lib.tpac.enums.texture_format import TextureFormat
from lib.tpac.metadata.asset import AssetMetadata
from utils.binary_reader import BinaryReader

@dataclass
class TextureMetadata(AssetMetadata):
    version: int
    billboard_material_guid: UUID
    source_file: str
    flags: list[str]
    width: int
    height: int
    mipmap_count: int
    array_count: int
    format: TextureFormat
    system_flags: list[str]
    generated_assets: list[tuple[UUID, UUID]]

    @classmethod
    def read(cls, stream: BinaryReader, asset: Asset):
        start_pos = stream.position
        version: int = stream.read_int32()
        billboard_material_uuid: UUID = stream.read_guid()
        stream.read(4) # Unknown
        source_file: str = stream.read_sized_string()
        stream.read(8) # Unknown
        stream.read(1) # Unknown
        stream.read(4) # Unknown
        flags: list[str] = stream.read_sized_string_list()
        unknown: int = stream.read_uint32() # Unknown
        stream.read(1) # Unknown
        width: int = stream.read_uint32()
        height: int = stream.read_uint32()
        stream.read(4) # Unknown
        mipmap_count: int = stream.read_byte()
        array_count: int = stream.read_uint16()
        raw_format: str = stream.read_sized_string()

        format: TextureFormat | None = TextureFormat(raw_format)
        if (format is None):
            format = TextureFormat.UNKNOWN

        stream.read(4) # Unknown
        system_flags: list[str] = stream.read_sized_string_list()

        if (unknown > 0):
            stream.read(4) # Unknown
            stream.read(4) # Unknown

        # 1.3.5?
        if (unknown > 1):
            stream.read(1) # Unknown
        
        # TW didn't bump their texture's metadata version when they introduced this field in 1.5.0
        if ((version >= 1) or (asset.metadata_size - (stream.position - start_pos) == 4)):
            generated_assets: list[tuple[UUID, UUID]] = list()
            num_pairs: int = stream.read_uint32()
            for x in range(num_pairs):
                guid_one: UUID = stream.read_guid()
                guid_two: UUID = stream.read_guid()
                generated_assets.append(tuple(guid_one, guid_two))

        if version >= 2:
            stream.read(8) # Unknown

        # 1.3.0
        if version >= 3:
            stream.read(32) # Unknown

        return cls(version, billboard_material_uuid, source_file, flags, width, 
                   height, mipmap_count, array_count, format, system_flags, generated_assets)
