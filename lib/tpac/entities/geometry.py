from dataclasses import dataclass
from uuid import UUID
from lib.tpac.entities.asset import Asset
from lib.tpac.enums.asset_type import AssetType
from lib.tpac.metadata.geometry import GeometryMetadata

@dataclass
class Geometry(Asset):
    type_uuid: UUID = UUID("3EBA3679-DEBD-4C7A-8634-F121F6325E33")
    asset_type: AssetType = AssetType.Geometry

    def read_metadata(self):
        super().read_metadata()
        self.metadata = GeometryMetadata.read(self.stream, self)

    def read_segments(self, data):
        pass