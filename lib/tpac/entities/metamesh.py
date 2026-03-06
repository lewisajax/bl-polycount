import re
from dataclasses import dataclass
from uuid import UUID
from lib.tpac.entities.asset import Asset
from lib.tpac.enums.asset_type import AssetType
from lib.tpac.metadata.metamesh import MeshMetadata, MetaMeshMetadata

@dataclass
class MetaMesh(Asset):
    type_uuid: UUID = UUID("A08F8B97-197C-4BEA-B95B-53846CAE834E")
    asset_type: AssetType = AssetType.Metamesh
    high_verts = 0
    low_verts = 0

    def read_metadata(self):
        super().read_metadata()
        self.metadata = MetaMeshMetadata.read(self.stream, self)

    def read_segments(self, data):
        pass

    def update(self):
        super().update()
        self.calc_vertices()

    # Does the first mesh's vertex count include all the mesh section's vertex count?
    # We could very well be going about this wrong.
    # Another reason is that a mesh can have a high lod for a piece of the full mesh without that piece needing to be there for lod.0
    # So that makes me think the main mesh includes the verts for all the mesh sections as well.
    def calc_vertices(self):
        metamesh_name = self.name
        high_mesh_sections: list[MeshMetadata] = []
        low_mesh_sections: dict[str, tuple[int, MeshMetadata]] = dict()
        meshes: list[MeshMetadata] = self.metadata.meshes

        # I'm going into this with the assumption that we can only have 2 periods in the mesh name
        # - 1 for lod#
        # - 1 for any additional mesh sections that are assigned other materials
        # hallway_a, hallway.lod4, 
        # hallway.2, hallway.lod4.2

        for mesh in meshes:
            if mesh.lod == 0:
                _, lod_sep, _ = mesh.mesh_name.partition(".lod")
                mesh_name = re.sub("(\.lod\d*)", '', mesh.mesh_name)
                section = re.search("(\.\d*)", mesh_name)
                section_name = None
                if section != None:
                    section_name = section.group(1)
                    mesh_name = re.sub("(\.\d.*$)", '', mesh_name)
                    mesh_name += section_name

                # If we've added hallway.0 but we come across hallway.lod0.0
                # The lod0 takes precedence
                if lod_sep != '' and mesh_name in low_mesh_sections:
                    for x in range(len(high_mesh_sections)):
                        if high_mesh_sections[x].mesh_name == mesh_name:
                            high_mesh_sections[x] = mesh
                            low_mesh_sections[mesh_name] = tuple([0, mesh])
                    continue

                high_mesh_sections.append(mesh)
                low_mesh_sections[mesh_name] = tuple([0, mesh]) # Some meshes have their lod 0 mesh end with .lod0

        for mesh in meshes:
            if mesh.lod != 0:
                _, lod_sep, _ = mesh.mesh_name.partition(".lod")
                mesh_name = re.sub("\.lod\d*", '', mesh.mesh_name)
                section = re.search("(\.\d*)", mesh_name)
                section_name = None
                if section != None:
                    section_name = section.group(1)
                    mesh_name = re.sub("\.\d.*$", '', mesh_name)
                    mesh_name += section_name

                if mesh_name in low_mesh_sections:
                    # We replace the lowest lod for each mesh/mesh section
                    (lod_index, _) = low_mesh_sections.get(mesh_name)
                    if (mesh.lod > lod_index):
                        low_mesh_sections[mesh_name] = tuple([mesh.lod, mesh])
                else:
                    low_mesh_sections[mesh_name] = tuple([mesh.lod, mesh])

        for mesh in high_mesh_sections:
            self.high_verts += mesh.vertex_count
        
        # We can have lods without needing the base .0 mesh
        for (_, low_mesh) in low_mesh_sections.values():
            self.low_verts += low_mesh.vertex_count

    def write_asset(self, src_file: str):
        super().write_asset(src_file)
        return tuple([self.name, src_file, self.high_verts, self.low_verts])

    