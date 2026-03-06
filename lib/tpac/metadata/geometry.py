import uuid
from dataclasses import dataclass
from lib.tpac.entities.asset import Asset
from lib.tpac.metadata.asset import AssetMetadata
from utils.binary_reader import BinaryReader

@dataclass
class GeometryMetadata(AssetMetadata):
    version: int
    resource_file: str
    checksum: int
    asset_dependencies: list[tuple[uuid.UUID, uuid.UUID]]
    referenced_textures: list[str]

    @classmethod
    def read(cls, stream: BinaryReader, asset: Asset):
        start_pos = stream.position
        version: int = stream.read_int32()
        resource_file: str = stream.read_sized_string()
        checksum: int = stream.read_uint64()

        dependencies = list()
        num_dependencies: int = stream.read_int32()
        for x in range(num_dependencies):
            type_uuid: uuid.UUID = stream.read_guid()
            resource_uuid: uuid.UUID = stream.read_guid()
            dependencies.append(tuple(type_uuid, resource_uuid))

        textures = list()
        num_referenced_textures: int = stream.read_int32()
        for x in range(num_referenced_textures):
            texture_resource = stream.read_sized_string()
            textures.append(texture_resource)

        # Skip unknown geometry metadata
        stream.read(asset.metadata_size - (stream.position - start_pos))
        return cls(version, resource_file, checksum, dependencies, textures)
