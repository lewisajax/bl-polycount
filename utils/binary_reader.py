import io
import struct
import uuid
from lib.tpac.types import Mat4f, Quaternion, Vec2f, Vec3f, Vec4f

# https://docs.python.org/3/library/struct.html#format-characters
# Using 'chunk' as 'bytes' is a builtin type

class BinaryReader:
    def __init__(self, binData: bytes):
        self.stream = io.BytesIO(binData)

    @property
    def can_seek(self):
        return self.stream.seekable()
    
    @property
    def position(self):
        return self.stream.tell()
    
    def seek(self, offset: int, origin):
        return self.stream.seek(offset, origin)

    def read(self, numBytes) -> bytes:
        return self.stream.read(numBytes)
    
    def read_byte(self) -> int:
        byte: bytes = self.stream.read(1)
        return int.from_bytes(byte)

    def read_bool(self) -> bool:
        chunk = self.stream.read(1)
        num, = struct.unpack("<?", chunk)
        return num

    def read_float(self) -> float:
        chunk = self.stream.read(4)
        num, = struct.unpack("<f", chunk)
        return num
    
    def read_double(self) -> float:
        chunk = self.stream.read(8)
        num, = struct.unpack("<d", chunk)
        return num
    
    def read_uint16(self) -> int:
        chunk = self.stream.read(2)
        num, = struct.unpack("<H", chunk)
        return num

    def read_uint24(self) -> int:
        return (self.stream.read(1) | (self.stream.read(1) << 8) | (self.stream.read(1) << 16) & 0xFFFFFF)

    def read_int32(self) -> int:
        chunk = self.stream.read(4)
        num, = struct.unpack("<i", chunk)
        return num

    def read_uint32(self) -> int:
        chunk = self.stream.read(4)
        num, = struct.unpack("<I", chunk)
        return num
    
    def read_int64(self) -> int:
        chunk = self.stream.read(8)
        return int.from_bytes(chunk)

    def read_uint64(self) -> int:
        chunk = self.stream.read(8)
        num, = struct.unpack("<Q", chunk)
        return num
    
    def read_vec2(self) -> Vec2f:
        chunk = self.stream.read(8)
        x, y = struct.unpack("<ff", chunk)
        return Vec2f(x, y)
    
    def read_vec3(self) -> Vec3f:
        chunk = self.stream.read(12)
        x, y, z = struct.unpack("<fff", chunk)
        return Vec3f(x, y, z)
    
    def read_vec4(self) -> Vec4f:
        chunk = self.stream.read(16)
        x, y, z, w = struct.unpack("<ffff", chunk)
        return Vec4f(x, y, z, w)
    
    def read_vec4_as_vec3(self) -> Vec3f:
        x, y, z, _ = self.read_vec4()
        return Vec3f(x, y, z)
    
    def read_quaternion(self) -> Quaternion:
        w = self.read_float()
        x, y, z = self.read_vec3()
        return Quaternion(w, x, y, z)
    
    def read_matrix4(self) -> Mat4f:
        chunk = self.stream.read(4*16)
        return Mat4f(struct.unpack("<16f", chunk))

    def read_sized_string(self) -> str:
        length = self.read_int32()
        if (length == 0): 
            return ""
        
        chunk = self.stream.read(length)
        return chunk.decode("utf-8")
    
    def read_sized_string_list(self) -> list[str]:
        listLength = self.read_int32()
        
        strings = []
        for x in range(listLength):
            strings.append(self.read_sized_string())

        return tuple(strings)
    
    def read_guid(self) -> uuid.UUID:
        chunk = self.stream.read(16)
        return uuid.UUID(bytes_le=chunk)
    
    def dispose(self):
        self.stream.close()
        self.stream = None