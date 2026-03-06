from dataclasses import dataclass
from uuid import UUID
from lib.tpac.entities.asset import Asset
from lib.tpac.enums.asset_type import AssetType
from lib.tpac.metadata.material import MaterialMetadata

@dataclass
class Material(Asset):
    type_uuid: UUID = UUID("1DB01393-6902-4F19-83BA-B37A39830717")
    asset_type: AssetType = AssetType.Material

    def read_metadata(self):
        super().read_metadata()
        self.metadata = MaterialMetadata.read(self.stream, self)

    def read_segments(self, data):
        pass