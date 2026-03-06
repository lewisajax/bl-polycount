from dataclasses import dataclass

# Should put this in utils to not have references to lib

@dataclass
class Vec2i():
    x: int; y: int

    @classmethod
    def zero(cls):
        return cls(0, 0)
    
    def __iter__(self):
        return iter((self.x, self.y))

@dataclass
class Vec2f():
    x: float; y: float

    @classmethod
    def zero(cls):
        return cls(0.0, 0.0)
    
    def __iter__(self):
        return iter((self.x, self.y))

@dataclass
class Vec3f():
    x: float; y: float; z: float

    @classmethod
    def zero(cls):
        return cls(0.0, 0.0, 0.0)
    
    def __iter__(self):
        return iter((self.x, self.y, self.z))

@dataclass
class Vec4f():
    x: float; y: float; z: float; w: float

    @classmethod
    def zero(cls):
        return cls(0.0, 0.0, 0.0, 0.0)
    
    def __iter__(self):
        return iter((self.x, self.y, self.z, self.w))

@dataclass
class Quaternion():
    w: float; x: float; y: float; z: float

    @classmethod
    def zero(cls):
        return cls(0.0, 0.0, 0.0, 0.0)
    
    def __iter__(self):
        return iter((self.w, self.x, self.y, self.z))

@dataclass
class Mat4f():
    matrix: tuple[float, float, float, float, float, float, float, float, float, float, float, float, float, float, float, float]

    def __getitem__(self, ind):
        return self.matrix[ind]
    
    def __setitem__(self, ind, val):
        self.matrix[ind] = val

    @classmethod
    def zero(cls):
        return cls(tuple(0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0))

@dataclass
class Colour():
    r: int; g: int; b: int; a: int

    @classmethod
    def zero(cls):
        return cls(0, 0, 0, 0)
    
    def __iter__(self):
        return iter((self.r, self.g, self.b, self.a))

@dataclass
class Vertex():
    pos_index: int
    normal: Vec4f
    tangent: Vec4f
    binormal: Vec4f
    uv: Vec2f
    uv_two: Vec2f
    colour: Colour
    colour_two: Colour

@dataclass
class Face():
    vind_one: int
    vind_two: int
    vind_three: int

    def __iter__(self):
        return iter((self.vind_one, self.vind_two, self.vind_three))

@dataclass
class BoneIndex():
    bZero: float 
    bOne: float
    bTwo: float
    bThree: float

@dataclass
class BoneWeight():
    wZero: float 
    wOne: float
    wTwo: float
    wThree: float

@dataclass
class Bone():
    index: BoneIndex
    weight: BoneWeight
