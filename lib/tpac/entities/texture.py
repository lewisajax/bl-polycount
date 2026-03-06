from dataclasses import dataclass
from uuid import UUID
from lib.tpac.entities.asset import Asset
from lib.tpac.enums.asset_type import AssetType
from lib.tpac.metadata.texture import TextureMetadata

@dataclass
class Texture(Asset):
    type_uuid: UUID = UUID("C974CBCB-5F1C-49F6-9A32-2B5B6C92C2E8")
    asset_type: AssetType = AssetType.Texture

    def read_metadata(self):
        super().read_metadata()
        self.metadata = TextureMetadata.read(self.stream, self)

    def read_segments(self, data):
        pass