from uuid import UUID
from lib.tpac.enums.asset_type import AssetType
from lib.tpac.metadata.asset import AssetMetadata
from utils.binary_reader import BinaryReader
from dataclasses import dataclass
from lib.tpac.segments.segment import Segment

@dataclass
class Asset(object):
    stream: BinaryReader
    version: int = 0
    metadata_size: int = 0
    metadata: AssetMetadata = None
    asset_type: AssetType = AssetType.Invalid

    def read(self):
        self.read_metadata()
        if self.metadata == None:
            self.stream.read(self.metadata_size)

        self.stream.read(8) # Unknown checksum

        self.segments: list[Segment] = []
        num_segments = self.stream.read_int32()
        for i in range(num_segments):
            self.segments.append(Segment().read_metadata(self.stream))

        self.dependencies: list[tuple] = []
        num_dependencies = self.stream.read_int32()
        for j in range(num_dependencies):
            self.dependencies.append(tuple[
                self.stream.read_guid(),
                self.stream.read_guid(),
                self.stream.read_guid()
            ])
        
    def read_metadata(self):
        self.uuid = self.stream.read_guid()
        self.version = self.stream.read_uint32()
        self.name = self.stream.read_sized_string()
        self.metadata_size = self.stream.read_uint64()

    def read_segments(self):
        pass

    def update(self):
        pass

    def update_dependencies(self):
        pass

    def write_asset(self, src_file: str):
        pass

