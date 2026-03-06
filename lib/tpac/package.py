import os
from uuid import UUID
from logging import warning
from lib.tpac.enums.asset_type import AssetType
from utils.binary_reader import BinaryReader
from lib.tpac.entities import get_asset_type
from lib.tpac.entities.asset import Asset

# The .tpac's header data will go in here
# We will also keep a reference to all the metadata objects in here as well
class Package():
    magic_num = 0x43415054

    def __init__(self, stream: BinaryReader, src: str):
        if not stream.can_seek:
            # BinaryReader gets fed a BytesIO obj so this shouldn't hit. 
            # However, I don't know how python handles a different stream being used instead
            raise IOError("The file does not support seek")
        
        self.src = src
        self.assets: list[Asset] = []
        self.stream = stream
        self.read_header()
        self.read_assets()
        self.stream.dispose()
        self.stream = None

    @classmethod
    def from_file(cls, dir_path, file_name):
        data: bytes = None
        file_path = os.path.join(dir_path, file_name)
        with open(file_path, mode='rb') as file:
            data = file.read()

        return cls(BinaryReader(data), file_name)
    
    def read_header(self):
        magic_num = self.stream.read_uint32()
        if (magic_num != self.magic_num):
            raise IOError(f"The magic number doesn't match: {magic_num}")
        
        self.version: int = self.stream.read_int32() # Only version 1 and 2 so far. Version 2 since 1.4.3
        self.guid: UUID = self.stream.read_guid()
        self.num_resources: int = self.stream.read_uint32()
        self.data_offset: int = self.stream.read_uint32()
        self.stream.read(4) # Reserve

        match self.version:
            case 1 | 2: 
                pass
            case _: 
                warning("The package version is not supported")

    def read_assets(self):
        for i in range(self.num_resources):
            type_guid: UUID = self.stream.read_guid()
            asset: Asset = get_asset_type(type_guid, self.stream)
            asset.read()
            self.assets.append(asset)

    def update(self):
        for asset in self.assets:
            asset.update()

    def write_package(self):
        return self.write_metameshes()

    def write_metameshes(self):
        rows: list[tuple] = []
        for asset in self.assets:
            if asset.asset_type == AssetType.Metamesh:
                rows.append(asset.write_asset(self.src))
        return rows