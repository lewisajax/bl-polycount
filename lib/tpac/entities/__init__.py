# from .geometry import *
# from .material import *
# from .texture import *
# from .metamesh import *

# __all__ = (geometry.__all__ +
#            material.__all__ + 
#            texture.__all__ +
#            metamesh.__all__)

from lib.tpac.entities.asset import Asset
from lib.tpac.entities.geometry import Geometry
from lib.tpac.entities.material import Material
from lib.tpac.entities.texture import Texture
from lib.tpac.entities.metamesh import MetaMesh

def get_asset_type(type_uuid, stream):
    match type_uuid:
        # case Geometry.type_uuid: return Geometry(stream)
        # case Material.type_uuid: return Material(stream)
        # case Texture.type_uuid: return Texture(stream)
        case MetaMesh.type_uuid: return MetaMesh(stream)
        case _: return Asset(stream)