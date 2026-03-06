from uuid import UUID
from lib.tpac.metadata.asset import AssetMetadata
from utils.binary_reader import BinaryReader
from dataclasses import dataclass
from lib.tpac.enums.storage_format import StorageFormat

# Python's import system is horrible. The fact that importing modules can cause a circular dependency is ridiculous
# This won't work for when we create subclasses of Segment as we'll be referencing the subclass type here but the subclass module will reference Segment
def get_segment_type(type_uuid, stream):
    match type_uuid:
        case _: return None

class Segment(object):
    def read_metadata(self, stream: BinaryReader):
        stream = stream
        self.offset = stream.read_uint64()
        self.actual_size = stream.read_uint64()
        self.storage_size = stream.read_uint64()
        self.seg_uuid = stream.read_guid()
        self.type_uuid = stream.read_guid()
        self.seg_type = get_segment_type(self.type_uuid, stream)
        stream.read(8) # Unknown
        stream.read(4) # Unknown
        self.format = stream.read_byte()
        self.storage_format = StorageFormat(self.format)
        return self

    def read_data(self):
        pass