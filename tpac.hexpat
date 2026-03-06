// This script works for imhex.1.37.4

// On first importing the script, press the stop button on the bottom left.
// Then go into Pattern Editor -> Settings and tick what asset types you want and also set the asset limit.
// Keep asset_limit to 0 for it to parse all assets
// All decompressed data segments get added to the Pattern Editor -> Sections tab.

// Translated most of the tpac tool into imhex.

// Pattern Data Filter
// assetName == "someString"
// Get sub values with a .

#pragma description Mount & Blade II: Bannerlord's Asset Package File (TPAC)
#pragma magic [54 50 41 43] @ 0x00
#pragma MIME application/tpac
#pragma endian little

// You can increase these but it'll take up a lot of memory
#pragma loop_limit 10000
#pragma pattern_limit 2000000

import std.string;
import std.io;
import std.array;
import std.math;
import std.core;
import std.mem;
import type.guid;
import hex.dec;

using SizedString = std::string::SizedString<u32>;

// Pattern Editor -> Settings
bool INCLUDE_GEOMETRY in;
bool INCLUDE_TEXTURE in;
bool INCLUDE_MATERIAL in;
bool INCLUDE_METAMESH in;
bool INCLUDE_MORPH_ANIMATION in;
bool INCLUDE_PARTICLE in;
bool INCLUDE_PHYSICS_SHAPE in;
bool INCLUDE_PROCEDURAL_VECTOR_FIELD in;
bool INCLUDE_ANIMATION_CLIP in;
bool INCLUDE_SKELETAL_ANIMATION in;
bool INCLUDE_SKELETON in;
bool INCLUDE_SHADER in;

// Even with an increased pattern limit, imhex shits itself when running a script for longer than 5-10 min
// So we cut the script short if we reach a certain number of assets. There doesn't look to be a way to set default values for inputs 
u32 ASSET_LIMIT in; // Leave as 0, to parse all assets
u32 ASSET_COUNT = 0;

struct HeaderChunk {
    u32 magicNum;
    s32 packageVersion; // Only version 1 and 2 so far. Version 2 since 1.4.3
    u128 packageGuid;
    u32 numResources;
    u32 dataOffset;
    padding[4];
};

enum TextureFormat : u16 {
        UNKNOWN, B8G8R8A8_UNORM, B8G8R8X8_UNORM, R16G16_UNORM, R16G16F, R32_UINT, A8_UNORM, 
        R8G8B8A8_UNORM, R8G8B8A8_UINT, R16G16B16A16_UNORM, L8_UNORM, R8_UNORM, R16_UNORM, 
        R16F, DXT1, DXT2, DXT3, DXT4, DXT5, BC4, BC5, BC6H_UF16, BC7, D24_UNORM_S8_UINT, 
        D24_UNORM_X8_UINT, D16_UNORM, D32F, L16_UNORM, INDEX16, INDEX32, R16G16B16A16F, 
        R32F, R32G32B32F, R32G32B32A32F, DF24, ATOC, A2M0, A2M1, R11G11B10F, R16G16B16, 
        R8G8B8, B8G8R8, R32G32B32A32_UINT, R8_UINT, R16_UINT, R24G8_TYPELESS, R32G32B32_UINT, 
        D32_S8X24_UINT, R16G16_UINT, R8G8_UNORM, R32G32F, R32G32_UINT, R16G16B16A16_UINT
};

// I don't see a way to access string enums from the value.
fn get_texture_format(str rawFormat) {
    match(rawFormat) {
        ("B8G8R8A8_UNORM"): return TextureFormat::B8G8R8A8_UNORM;
        ("B8G8R8X8_UNORM"): return TextureFormat::B8G8R8X8_UNORM;
        ("R16G16_UNORM"): return TextureFormat::R16G16_UNORM;
        ("R16G16F"): return TextureFormat::R16G16F;
        ("R32_UINT"): return TextureFormat::R32_UINT;
        ("A8_UNORM"): return TextureFormat::A8_UNORM;
        ("R8G8B8A8_UNORM"): return TextureFormat::R8G8B8A8_UNORM;
        ("R8G8B8A8_UINT"): return TextureFormat::R8G8B8A8_UINT;
        ("R16G16B16A16_UNORM"): return TextureFormat::R16G16B16A16_UNORM;
        ("L8_UNORM"): return TextureFormat::L8_UNORM;
        ("R8_UNORM"): return TextureFormat::R8_UNORM;
        ("R16_UNORM"): return TextureFormat::R16_UNORM;
        ("R16F"): return TextureFormat::R16F;
        ("DXT1"): return TextureFormat::DXT1;
        ("DXT2"): return TextureFormat::DXT2;
        ("DXT3"): return TextureFormat::DXT3;
        ("DXT4"): return TextureFormat::DXT4;
        ("DXT5"): return TextureFormat::DXT5;
        ("BC4"): return TextureFormat::BC4;
        ("BC5"): return TextureFormat::BC5;
        ("BC6H_UF16"): return TextureFormat::BC6H_UF16;
        ("BC7"): return TextureFormat::BC7;
        ("D24_UNORM_S8_UINT"): return TextureFormat::D24_UNORM_S8_UINT;
        ("D24_UNORM_X8_UINT"): return TextureFormat::D24_UNORM_X8_UINT;
        ("D16_UNORM"): return TextureFormat::D16_UNORM;
        ("D32F"): return TextureFormat::D32F;
        ("L16_UNORM"): return TextureFormat::L16_UNORM;
        ("INDEX16"): return TextureFormat::INDEX16;
        ("INDEX32"): return TextureFormat::INDEX32;
        ("R16G16B16A16F"): return TextureFormat::R16G16B16A16F;
        ("R32F"): return TextureFormat::R32F;
        ("R32G32B32F"): return TextureFormat::R32G32B32F;
        ("R32G32B32A32F"): return TextureFormat::R32G32B32A32F;
        ("DF24"): return TextureFormat::DF24;
        ("ATOC"): return TextureFormat::ATOC;
        ("A2M0"): return TextureFormat::A2M0;
        ("A2M1"): return TextureFormat::A2M1;
        ("R11G11B10F"): return TextureFormat::R11G11B10F;
        ("R16G16B16"): return TextureFormat::R16G16B16;
        ("R8G8B8"): return TextureFormat::R8G8B8;
        ("B8G8R8"): return TextureFormat::B8G8R8;
        ("R32G32B32A32_UINT"): return TextureFormat::R32G32B32A32_UINT;
        ("R8_UINT"): return TextureFormat::R8_UINT;
        ("R16_UINT"): return TextureFormat::R16_UINT;
        ("R24G8_TYPELESS"): return TextureFormat::R24G8_TYPELESS;
        ("R32G32B32_UINT"): return TextureFormat::R32G32B32_UINT;
        ("D32_S8X24_UINT"): return TextureFormat::D32_S8X24_UINT;
        ("R16G16_UINT"): return TextureFormat::R16G16_UINT;
        ("R8G8_UNORM"): return TextureFormat::R8G8_UNORM;
        ("R32G32F"): return TextureFormat::R32G32F;
        ("R32G32_UINT"): return TextureFormat::R32G32_UINT;
        ("R16G16B16A16_UINT"): return TextureFormat::R16G16B16A16_UINT;
        (_): return TextureFormat::UNKNOWN;
    }
};

// It might be a bug with imhex:1.37 but using an enum as a param type doesn't work when there are global variables.
// Changing it to ref or auto fixes it.
fn get_texture_align_size(ref TextureFormat format) {
    match(format) {
        (TextureFormat::DXT1 ... TextureFormat::BC7): return 4;
        (_): return 1;
    }
};

fn get_texture_bits_per_pixel(ref TextureFormat format) {
    match (format) {
        (TextureFormat::R32G32B32A32F | 
            TextureFormat::R32G32B32A32_UINT): return 128;
        (TextureFormat::R32G32B32F | 
            TextureFormat::R32G32B32_UINT): return 96;
        (TextureFormat::R16G16B16A16_UNORM | 
            TextureFormat::R16G16B16A16F | 
            TextureFormat::D32_S8X24_UINT |
            TextureFormat::R32G32F | 
            TextureFormat::R32G32_UINT | 
            TextureFormat::R16G16B16A16_UINT): return 64;
        (TextureFormat::R16G16B16): return 48;
        (TextureFormat::B8G8R8A8_UNORM | 
            TextureFormat::B8G8R8X8_UNORM | 
            TextureFormat::R16G16_UNORM | 
            TextureFormat::R16G16F | 
            TextureFormat::R32_UINT | 
            TextureFormat::R8G8B8A8_UNORM | 
            TextureFormat::R8G8B8A8_UINT | 
            TextureFormat::D24_UNORM_S8_UINT | 
            TextureFormat::D24_UNORM_X8_UINT | 
            TextureFormat::D32F | 
            TextureFormat::R32F | 
            TextureFormat::R11G11B10F | 
            TextureFormat::R24G8_TYPELESS | 
            TextureFormat::R16G16_UINT): return 32;
        (TextureFormat::R8G8B8 | 
            TextureFormat::B8G8R8): return 24;
        (TextureFormat::R16_UNORM | 
            TextureFormat::R16F | 
            TextureFormat::D16_UNORM |
            TextureFormat::L16_UNORM | 
            TextureFormat::R16_UINT | 
            TextureFormat::R8G8_UNORM): return 16;
        (TextureFormat::A8_UNORM | 
            TextureFormat::L8_UNORM | 
            TextureFormat::R8_UNORM | 
            TextureFormat::DXT2 | 
            TextureFormat::DXT3 | 
            TextureFormat::DXT4 | 
            TextureFormat::DXT5 | 
            TextureFormat::BC5 | 
            TextureFormat::BC6H_UF16 | 
            TextureFormat::BC7 | 
            TextureFormat::R8_UINT): return 8;
        (TextureFormat::BC4 | 
            TextureFormat::DXT1):
                        return 4;
        (_): return 0;
    }
};

enum AssetType : u16 {
    UNKNOWN,
    GEOMETRY,
    TEXTURE,
    MATERIAL,
    METAMESH,
    MORPH_ANIMATION,
    PARTICLE,
    PHYSICS_SHAPE,
    PROCEDURAL_VECTOR_FIELD,
    ANIMATION_CLIP,
    SKELETAL_ANIMATION,
    SKELETON,
    SHADER,
};

// When we want to include/exclude an asset chunk and it's segments
fn include_asset_type(ref AssetType assetType) {
    match(assetType) {
        (AssetType::GEOMETRY): return INCLUDE_GEOMETRY;
        (AssetType::TEXTURE): return INCLUDE_TEXTURE;
        (AssetType::MATERIAL): return INCLUDE_MATERIAL;
        (AssetType::METAMESH): return INCLUDE_METAMESH;
        (AssetType::SKELETON): return INCLUDE_SKELETON;
        (AssetType::SKELETAL_ANIMATION): return INCLUDE_SKELETAL_ANIMATION;
        (AssetType::ANIMATION_CLIP): return INCLUDE_ANIMATION_CLIP;
        (AssetType::MORPH_ANIMATION): return INCLUDE_MORPH_ANIMATION;
        (AssetType::PHYSICS_SHAPE): return INCLUDE_PHYSICS_SHAPE;
        (AssetType::SHADER): return INCLUDE_SHADER;
        (AssetType::PARTICLE): return INCLUDE_PARTICLE;
        (AssetType::PROCEDURAL_VECTOR_FIELD): return INCLUDE_PROCEDURAL_VECTOR_FIELD;
    }
};

fn get_asset_type(type::GUID typeGuid) {
    match(typeGuid) {
        ("{3EBA3679-DEBD-4C7A-8634-F121F6325E33}"): return AssetType::GEOMETRY;
        ("{C974CBCB-5F1C-49F6-9A32-2B5B6C92C2E8}"): return AssetType::TEXTURE;
        ("{1DB01393-6902-4F19-83BA-B37A39830717}"): return AssetType::MATERIAL;
        ("{A08F8B97-197C-4BEA-B95B-53846CAE834E}"): return AssetType::METAMESH;
        ("{C635A3D5-EABB-45DD-883E-AA57E4196113}"): return AssetType::SKELETON;
        ("{BAFAB007-7E3F-453F-BAC6-E7640043112B}"): return AssetType::SKELETAL_ANIMATION;
        ("{506509C8-E563-4CA4-B166-A53B92E913A7}"): return AssetType::ANIMATION_CLIP;
        ("{CAB5BA7B-818E-4432-8E37-03E291D9B8C0}"): return AssetType::MORPH_ANIMATION;
        ("{E8528E0E-64B6-4E61-BAE0-7569C0452AEA}"): return AssetType::PHYSICS_SHAPE;
        ("{B46528DF-0344-4FF9-80F2-E30CD6C4FCC3}"): return AssetType::SHADER;
        ("{6DE14D67-DD9A-45BE-9463-0281C3D8DD51}"): return AssetType::PARTICLE;
        ("{CC373411-785F-4EF0-95A2-D5CF54B24536}"): return AssetType::PROCEDURAL_VECTOR_FIELD;
        (_): { 
            std::warning(std::format("Unknown asset type guid at 0x{:X} - {}", $, typeGuid));
            return AssetType::UNKNOWN;
        }
        // 0x4ef0785fcc373411 0x3645b254cfd5a295 - Maybe something to do with PVF
        // 0x49f65f1cc974cbcb -0x173d6d93a4d4cd66 - Maybe something to do with textures
    }
};

enum SegmentType : u16 {
    UNKNOWN,
    TEXTURE_IMPORT_SETTINGS,
    TEXTURE_SOURCE_INFO,
    TEXTURE_PIXEL_DATA,
    SKELETON_USER_DATA,
    SKELETON_DEFINITION,
    ANIMATION_DEFINITION,
    PHYSICS_DESCRIPTION,
    PARTICLE_EFFECT_DATA,
    MORPH_DEFINITION,
    VERTEX_STREAM_DATA,
    MESH_EDIT_DATA,
    EDIT_MODE_MISC_DATA,
    CLOTH_MAPPING_DATA,
    GEOMETRY_SETTINGS,
    FBX_SETTINGS,
    SHORTENED_OPTIMIZED_ANIMATION,
    OPTIMIZED_ANIMATION,
    LOWRES_MIPCHAIN,
    PROCEDURAL_SOURCE_INFO,
    PROCEDURAL_PIXEL_DATA,
    PHYSICS_SPHERE_DYNAMIC_COOK,
    PHYSICS_SPHERE_STATIC_COOK,
    CLOTH_COOK,
    THUMBNAIL_2D,
    VECTOR_FIELD_VECTOR_DATA
};

fn get_segment_type(type::GUID typeGuid) {
    match(typeGuid) {
        ("{8AB981A7-6BA0-4908-9606-91AD341D19A9}"): return SegmentType::TEXTURE_SOURCE_INFO;
        ("{7C475BE2-7C8D-431D-B0E1-53218D047FB9}"): return SegmentType::TEXTURE_IMPORT_SETTINGS;
        ("{70EE4E2C-79E4-4B2D-8D54-D53ECD2A559C}"): return SegmentType::TEXTURE_PIXEL_DATA;
        ("{9B6AC06D-A546-40AF-A555-40D301AB4B2F}"): return SegmentType::SKELETON_USER_DATA;
        ("{11D07D37-E720-406B-AB67-C846F96A8771}"): return SegmentType::SKELETON_DEFINITION;
        ("{D07D816D-3CED-421C-A6AF-B793E75DC2BE}"): return SegmentType::ANIMATION_DEFINITION;
        ("{86A5D575-5DC1-4542-A52F-3865AA8FB4FA}"): return SegmentType::PHYSICS_DESCRIPTION;
        ("{326587CE-BB0C-4C22-8782-97E20CF03C5E}"): return SegmentType::PARTICLE_EFFECT_DATA;
        ("{B77DDD3C-AFE9-449B-9FE5-99DE8B4060C1}"): return SegmentType::MORPH_DEFINITION;
        ("{BB1DF897-584F-4770-ABF2-663FE449F247}"): return SegmentType::VERTEX_STREAM_DATA;
        ("{3D41985F-24D2-4FC1-82E4-6A6E0DA3F4E2}"): return SegmentType::MESH_EDIT_DATA;
        ("{644030F6-8A42-4C86-B935-9B9DAA9391C2}"): return SegmentType::EDIT_MODE_MISC_DATA;
        ("{AF41613E-BD4D-46EC-8284-DEBB56C042DC}"): return SegmentType::CLOTH_MAPPING_DATA;
        ("{3E67A08F-C480-4E33-99E3-4C849AA20307}"): return SegmentType::GEOMETRY_SETTINGS;
        ("{E97D3DF8-4257-40DB-9F42-1436E339D581}"): return SegmentType::FBX_SETTINGS;
        ("{8FC3FC2A-4BC9-46C5-8525-F33A6E257B72}"): return SegmentType::SHORTENED_OPTIMIZED_ANIMATION;
        ("{6C1E136F-D0B7-41FF-BB7A-275F3630DB25}"): return SegmentType::OPTIMIZED_ANIMATION; 
        ("{54D56503-9944-4140-AD17-55BBD9CE9E39}"): return SegmentType::LOWRES_MIPCHAIN; 
        ("{B6D3F417-DCC4-4384-BD79-26FE525DA192}"): return SegmentType::PROCEDURAL_SOURCE_INFO; 
        ("{4481676E-EFFE-402F-A093-DE091115C2D4}"): return SegmentType::PROCEDURAL_PIXEL_DATA; 
        ("{B97E0F10-DF49-4666-8F1D-ADA6630D4B4E}"): return SegmentType::CLOTH_COOK; 
        ("{DF27D12F-D074-45B8-A4ED-8068C0F4988D}"): return SegmentType::PHYSICS_SPHERE_DYNAMIC_COOK; 
        ("{8283CBBB-3A79-40EA-AEAD-7F5A2CEB747F}"): return SegmentType::PHYSICS_SPHERE_STATIC_COOK; 
        ("{4C8CF3E5-9358-42D2-8A66-9ED2B2FE5F35}"): return SegmentType::THUMBNAIL_2D; 
        ("{11D9C4BF-A5B9-42BE-B6C1-0D02C03FA81A}"): return SegmentType::VECTOR_FIELD_VECTOR_DATA; 
        (_): { 
            std::warning(std::format("Unknown segment type guid at 0x{:X} - {}", $, typeGuid));
            return SegmentType::UNKNOWN;
        }
        
        // "{54D56503-9944-4140-AD17-55BBD9CE9E39}": to do with .tiff
        
        // These 2 guids are for sdf textures
        // "{4481676E-EFFE-402F-A093-DE091115C2D4}":
        // "{B6D3F417-DCC4-4384-BD79-26FE525DA192}":
        
        // "{B97E0F10-DF49-4666-8F1D-ADA6630D4B4E}": Was under banner_replacement_mesh in khuzait_weapon.tpac
        
        // "{DF27D12F-D074-45B8-A4ED-8068C0F4988D}": under bo_torch_outdoors_a in lighting.tpac
        // "{8283CBBB-3A79-40EA-AEAD-7F5A2CEB747F}": also in lighting.tpac
        
        // Lowres Mipchain
        // Procedural Source Info
        // Procedural Pixel Data
        
        // 54 d5 65 03 - 99 44 - 41 40 - ad 17 - 55 bb d9 ce 9e 39 - Might be lowres mipchain
        // b6 d3 f4 17 - dc c4 - 43 84 - bd 79 - 26 fe 52 5d a1 92 - Procedural source info
        // 44 81 67 6e - ef fe - 40 2f - a0 93 - de 09 11 15 c2 d4 - Procedural pixel data
        // b9 7e 0f 10 - df 49 - 46 66 - 8f 1d - ad a6 63 0d 4b 43 - Cloth cook
        // 4c 8c f3 e5 - 93 58 - 42 d2 - 8a 66 - 9e d2 b2 fe 5f 35 - Thumbnail 2d
        // df 27 d1 2f - d0 74 - 45 b8 - a4 ed - 80 68 c0 f4 98 8d - Physics sphere dynamic cook
        // 82 83 cb bb - 3a 79 - 40 ea - ae ad - 7f 5a 2c eb 74 7f - Physics sphere static cook
        
        /* {11D9C4BF-A5B9-42BE-B6C1-0D02C03FA81A} - Vector Field Vector Data
            - to do with particles. psys_naval_ship_emit_on_move_mid_backup
            - gpu_splatter - Source Particle System
        */
    } 
};

struct Vec2f {
    float x, y;
} [[static]];

struct Vec3f {
    float x, y, z;
} [[static]];

struct Vec4f {
    float x, y, z, w;
} [[static]];

struct Vec4fAsVec3 {
    float x, y, z;
    float;
} [[static]];

struct Quaternion {
    float w, x, y, z;
} [[static]];

struct Mat4f {
    float one, two, three, four, 
        five, six, seven, eight, 
        nine, ten, eleven, twelve, 
        thirteen, fourteen, fifteen, sixteen;
} [[static]];

struct Colour {
    u8 r, g, b, a;
} [[static]];

struct StringList {
    u32 length;
    SizedString strings[length];
};

struct Vertex {
    u32 posIndex;
    Vec4f normal;
    Vec4f tangent;
    Vec4f binormal;
    Vec4f unused; // Same as normal
    Vec2f uv;
    Vec2f uvTwo;
    Colour colour;
    Colour colourTwo;
} [[static]];

struct Face {
    s32 vOne;
    s32 vTwo;
    s32 vThree;
} [[static]];

struct BoneIndex {
    float bZero, bOne, bTwo, bThree;
} [[static]];

struct BoneWeight {
    float wZero, wOne, wTwo, wThree;
} [[static]];

struct Bone {
    BoneIndex index;
    BoneWeight weight;
} [[static]];

struct MaterialTextureDependency {
    s32 index;
    u128 textureGuid;
} [[static]];

struct AssetDependency {
    type::GUID typeGuid;
    type::GUID resourceGuid;
} [[static]];

struct UnknownAssetDependency {
    type::GUID guidOne; // Unknown
    type::GUID guidTwo; // Unknown
    type::GUID guidThree; // Unknown
} [[static]];

struct DisplacementClipUsage {
    padding[4]; // Unknown
    Vec4fAsVec3 displacementVector;
    float displacementEndProgress;
} [[static]];

struct QuadMovementClipUsage {
    padding[4]; // Unknown
    float loopDisplacement;
    float paceSwitchLimitMin;
    float paceSwitchLimitMax;
} [[static]];

struct BipMovIKClipUsage {
    std::print("BipMovIKClipUsage");
    padding[4]; // Unknown
    float loopDisplacement;
    float adjustingStartZero;
    float adjustingStartOne;
    float snappingDurationZero;
    float snappingDurationOne;
    float snappingStartZero;
    float snappingStartOne;
} [[static]];

struct BlendClipUsage {
    padding[4]; // Unknown
    float blendStartProgress;
    float blendEndProgress;
} [[static]];

struct MountChangeClipUsage {
    padding[4]; // Unknown
    float scaleBlendStartProgress;
    float scaleBlendEndProgress;
} [[static]];

struct AssetItem {
    u64 metaDataSize;
};

struct AnimationClipUsage {
    SizedString clipType;
    
    match (clipType) {
        ("displacement"): DisplacementClipUsage;
        ("quad_movement"): QuadMovementClipUsage;
        ("bip_mov_ik"): BipMovIKClipUsage;
        ("blend"): BlendClipUsage;
        ("mount_change"): MountChangeClipUsage;
    }
};

struct GuidPair {
    type::GUID guidOne;
    type::GUID guidTwo;
} [[static]];

struct StringPair {
    SizedString strOne;
    SizedString strTwo;
};

struct StringBoolPair {
    SizedString strOne;
    bool boolOne;
};

struct Vec4fPair {
    Vec4f vecOne;
    Vec4f vecTwo;
} [[static]];

struct Int32Pair {
    s32 intOne;
    s32 intTwo;
} [[static]];

struct AnimationClipAssetItem : AssetItem {
    s32 version;
    float duration;
    float sourceOne;
    float sourceTwo;
    float paramOne;
    float paramTwo;
    float paramThree;
    s32 priority;
    u128 animationGuid;
    Vec4f stepPoints;
    SizedString soundCode;
    SizedString voiceCode;
    SizedString facialAnimationId;
    SizedString blendsWithAction;
    SizedString continueWithAction;
    s32 leftHandPose;
    s32 rightHandPose;
    SizedString combatParameterId;
    float blendInPeriod;
    float blendOutPeriod;
    bool doNotInterpolate;
    u32 unk_1; // Unknown
    
    if (version >= 4) {
        SizedString unknownClipName;
        SizedString clipSourceOneName;
        SizedString clipSourceTwoName;
        
        if (version >= 5) {
            s8 generatedIndex;
        }
        
        // Unknown
        u32 unk_2;
        u16 unk_3;
    } else {
        // Unknown
        u32 unk_2;
    }
    
    StringList flags;
    
    s32 numClipUsages;
    AnimationClipUsage clipUsages[numClipUsages];
};

struct GeometryAssetItem : AssetItem {
    u64 pos = $;
    s32 version; // 1 for 1.6.0
    SizedString resourceFile;
    u64 checkSum;
    s32 numDependencies;
    AssetDependency dependencies[numDependencies];
    s32 numReferencedTextures;
    SizedString textures[numReferencedTextures];
    padding[metaDataSize - ($ - pos)];
};

struct MaterialAssetItem : AssetItem {
    s32 version;
    type::GUID billboardGuid;
    s32 subVersion;
    padding[4]; // Unknown
    StringList flags;
    padding[4]; // Unknown
    StringList vertexLayoutFlags;
    SizedString blendMode;
    type::GUID shaderGuid;
    s32 numTextures;
    MaterialTextureDependency textures[numTextures];
    float alphaTest;
    StringList shaderMaterialFlags;
    
    // Extra material settings
    float areaMapScale;
    float areaMapAmount;
    float detailNormalScale;
    float normalMapPower;
    Vec4f meshVectorArgOne;
    Vec4f meshVectorArgTwo;
    Vec4f meshFactorOneColorMultiplier;
    Vec4f meshFactorTwoColorMultiplier;
    s32 renderOrder;
    float mipMapBias;
    float specularCoef;
    float glossCoef;
    float parallaxAmount; 
    
    if (subVersion >= 1) {
        float parallaxOffset;
    }
    
    float ambientOcclusionCoef;
    
    if (subVersion >= 2) {
        float exposureCompensation; // 1.8.0
    }
};

// is_bumpmap
// is_specularmap
// is_envmap
// dont_resize_in_atlas
// dont_delay_loading
// dont_degrade
// for_terrain
// for_colorgrade
// for_skybox_background
// for_skybox_cloud
// for_skybox_sun
// has_alpha
// ignore_alpha
// is_cubemap
// albedo_hq

// blend weights
// array
// depth
// height
// width
// normalize luminanceavg
// generate sdf alpha
// use mip blending
// resize
// max mip count
// mip blend color
// ignore alpha
// dont compress
// dont generate mipmap
// compile preset
// import settings
// resolution
// procedural
// indirect file

struct TextureAssetItem : AssetItem {
    u64 pos = $;
    s32 version;
    type::GUID billboardMaterialGuid;
    padding[4]; // Unknown
    SizedString source;
    padding[8]; // Unknown
    padding[1]; // Unknown
    padding[4]; // Unknown
    StringList flags;
    u32 unknown; // Unknown
    padding[1]; // Unknown
    u32 width;
    u32 height;
    padding[4]; // Unknown
    u8 mipMapCount;
    u16 arrayCount;
    SizedString rawFormat;
    TextureFormat format = get_texture_format(rawFormat);
    padding[4]; // Unknown
    StringList systemFlags;
    
    if (unknown > 0) {
        padding[4]; // Unknown
        padding[4]; // Unknown
    }
    
    // 1.3.5?
    if (unknown > 1) {
        padding[1]; // Unknown
    }
    
    // TW didn't bump their texture's metadata version when they introduced this field in 1.5.0
    if ((version >= 1) || (metaDataSize - ($ - pos) == 4)) {
        u32 numPairs;
        GuidPair generatedAssets[numPairs];
    }
    
    if (version >= 2) {
        padding[8]; // Unknown
    }
    
    // 1.3.1
    if (version >= 3) {
        padding[32];
    }
};

struct SkeletonAssetItem : AssetItem {
    u32 version;
    padding[1]; // Unknown bool
    type::GUID geometryGuid;
};

struct SkeletalAnimationAssetItem : AssetItem {
    u32 version;
    type::GUID geometryGuid;
    padding[1]; // Unknown bool
    type::GUID skeletonGuid;
    s32 numBones;
    s32 duration;
    padding[4]; // Unknown
};

struct ProceduralVectorFieldAssetItem : AssetItem {
    u32 version;
    SizedString method;
    padding[4]; // Unknown
    padding[4]; // Unknown
    padding[4]; // Unknown
    
    if (std::string::length(method) > 0) {
        padding[4]; // Unknown float
        padding[4]; // Unknown
        padding[4]; // Unknown
        padding[4]; // Unknown
        padding[4]; // Unknown
        padding[4]; // Unknown
    }
};

struct BoundingBox {
    Vec4fAsVec3 min;
    Vec4fAsVec3 max;
    Vec4fAsVec3 center;
    float boundingSphereRadius; 
} [[static]];

struct ClothingMaterial {
    SizedString name;
    float bendingStiffness;
    float shearingStiffness;
    float stretchingStiffness;
    float anchorStiffness;
    float damping;
    float gravity;
    float linearInertia;
    float airDragMultiplier;
    float wind;
};

struct Mesh {
    bool isCompleteMesh;
    s32 lod;
    padding[4]; // Unknown
    type::GUID secondMaterialGuid;
    u32 subVersion;
    type::GUID meshGuid;
    SizedString meshName;
    padding[4]; // Unknown
    StringList flags;
    type::GUID materialGuid;
    Vec4f factorOneColor;
    Vec4f factorTwoColor;
    Vec4f vectorArgumentOne;
    Vec4f vectorArgumentTwo;
    s32 vertexKeyCount;
    s32 positionCount;
    s32 faceCount;
    s32 vertexCount;
    s32 skinDataSize;
    s32 boundingBoxType;
    if (boundingBoxType != 0) {
        std::warning(std::format("Invalid bounding box type at 0x{:X}", $));
    }
    BoundingBox boundingBox;
    padding[4]; // Unknown
    StringList materialFlags;
    padding[4]; // Unknown float
    ClothingMaterial clothingMaterial;
    padding[4]; // Unknown
    padding[1]; // Unknown bool
    padding[1]; // Unknown bool
    
    if (subVersion >= 1) {
        float clothingMaxLinearVelocity;
        float clothingLinearVelocityMultiplier;
        padding[1]; // Unknown bool
    }  
};

struct MetaMeshAssetItem : AssetItem {
    u32 version;
    type::GUID materialGuid;
    padding[4]; // Unknown float
    SizedString; // Unknown sized string
    type::GUID clothMetaMeshGuid;
    
    if (version >= 1) {
        padding[4]; // Unknown
        u32 clothUInt; // Unknown
        if (clothUInt > 0) {
            SizedString clothString;
        }
    }
    
    s32 numMeshes;
    Mesh meshes[numMeshes];
    
    // _converted, _slim and maybe more??
    type::GUID originalMetaMeshGuid;
    s32 numVariations;
    type::GUID variations[numVariations];
    
    padding[1]; // Unknown bool
    padding[1]; // Unknown bool
};

// keyframe_count

struct MorphAnimationAssetItem : AssetItem {
    // padding[metaDataSize];
    bool unk_1;
    u32 unk_2;
    type::GUID unk_3;
    std::print("{}, {}, {}, {}", unk_1, unk_2, unk_3, parent.assetName);
};

// p1
// p2
// ignore_sound_occlusion
// capsules
// override_material
// bf_filter
// bf_has_material
// bf_after_add_flags
// bo_filter
// bo_flora
// bo_terrain
// bo_entity
// bf_dropped_item
// bf_desctructible_door
// bf_ragdoll_limiter
// bf_ragdoll
// bf_water_body
// bf_exclude_path_snap
// bf_dont_collide_with_camera
// bf_dont_transfer_to_physics_engine
// bf_only_collide_with_raycast
// bf_ladder
// bf_dynamic_convex_hull
// bf_moveable
// bf_has_steps
// bf_barrier3d
// bf_barrier
// bf_ai_limiter
// bf_dynamic
// bf_two_sided
// bf_not_destructible
// bf_disabled


struct PhysicsShapeAssetItem : AssetItem {
    // padding[metaDataSize];
    bool unk_1;
    u32 unk_2;
    u32 unk_3;
    type::GUID unk_4;
    u32 unk_5;
    u32 unk_6;
    u32 unk_7;
    u32 unk_8;
    /*
        adobe
        stone
        wood
        fabric
        Can find more in the Physics Material editor
    */
    StringList physMaterialNames;
    u32 unk_9;
    u32 numFaces;
    u32 numVertices;
    u32 unk_10;
    
    // The value 1 as a float is used, so it's probably 15 vecs
    // Might be the offsets to get the centre mass
    padding[52];
};

struct ShaderMaterialFlag {
    SizedString name;
    u32 unk_1; // "Don't contrib to combinations" changes the value to 4. It might be bit flags
    u32 unk_2;
};

struct ShaderUnknownPair {
    u32 index;
    SizedString unk;
};

struct VertexShaderFunctions {
    SizedString inputModifier;
    SizedString objectSpaceValues;
    SizedString worldSpaceValues;
    SizedString renderRelatedValues;
    SizedString outputModifier;
};

struct PixelShaderFunctions {
    SizedString textureSample;
    SizedString earlyAlphaValue;
    SizedString worldSpaceNormal;
    SizedString albedoColour;
    SizedString specularity;
    SizedString aoFactorsDeferred;
    SizedString aoFactorsForward;
    SizedString finalColour;
    SizedString lightContribution;
};

struct ShaderTessellation {
    SizedString constantHSOutputType;
    SizedString constantHSFunc;
    SizedString hsOutputType;
    SizedString hsFunc;
    SizedString dsOutputType;
    SizedString dsFunc;
};

// Shaders don't have any segments, its just the metadata as they use the .rs(h) files under the Shaders dir
struct ShaderAssetItem : AssetItem {
    // std::print("Shader Asset: {}", parent.assetName);
    u32 unk_2;
    u32 unk_3;
    
    if (unk_3 == 1) {
        u32 unk_3_1;
    }
    
    StringList flags;
    SizedString shaderName;
    // std::print("{}", shaderName);
    // If there's no custom definitions for these shaders, then it's shaderName + '_gbuffer' etc
    SizedString gBufferShader;
    SizedString shadowMapShader;
    SizedString pointLightShader;
    SizedString constantOutputShader;
    u32 unk_4; // Most likely diffuseShader SizedString
    u32 unk_5; // And this is probably normalBakeShader
    SizedString overdrawShader;
    
    SizedString materialFlagTemplate; // Most materials use 'pbr_shading' now
    u32 numMaterialFlags;
    ShaderMaterialFlag materialFlags[numMaterialFlags];
    
    // Vector Arg Names
    SizedString vecArgX;
    SizedString vecArgY;
    SizedString vecArgZ;
    SizedString vecArgW;
    SizedString vecArgXTwo;
    SizedString vecArgYTwo;
    SizedString vecArgZTwo;
    SizedString vecArgWTwo;
    
    SizedString textureNames[16];
    u32 unk_6;
    StringList systemFlags;
    bool isGenerated; // The shader generation tab doesn't show up if it's false.
    
    if (isGenerated) {
        u32 unk_7;
        StringList includedFiles;
        
        SizedString vertexShaderOutputStruct;
        bool unk_9; // Might be for vertex buffer
        u32 renderingType;
        /*
            default - 0
            standard - 1
            metallic - 2
            terrain - 3
            deferred - 4
            face - 5
            flora - 6
            flora_billboard - 7
            grass - 8
            flora_billboard_shadowed - 9
            skybox - 10
            translucent_face - 11
            none - 12 (Maybe, might just be an editor thing)
        */
        SizedString templateShader; // pbr_shading most of the time
        
        StringList customDefines;
        VertexShaderFunctions vertexShaderFuncs;
        StringList vertexShaderInputModifiers;
        PixelShaderFunctions pixelShaderFuncs;
        
        // std::print("{}, {}, {}, {}", std::string::to_string(unk_6), std::string::to_string(unk_7), std::string::to_string(unk_9), std::string::to_string(unk_11));
        SizedString pixelShadingStruct;
        SizedString pixelAuxStruct;
        StringList pixelShaderOutputModifiers;
        SizedString pixelAlphaTestFunc;
        
        bool use_tessellation; // Might be for tessellation
        
        if (use_tessellation) {
            ShaderTessellation tessellation;
        }
        
        u32 numPairs;
        ShaderUnknownPair unkPairs[numPairs];
    }
};

struct ParticleAssetItem : AssetItem {
    padding[metaDataSize];
};

enum StorageFormat: u8 {
    Uncompressed,
    LZ4HC
};

struct AssetData {};

struct AnimationFrame<TValue> {
    float time;
    TValue value;
} [[static]]; // If we pass a type that reads in a count e.g. SizedString. It will break

// I don't think imhex supports generics for functions. They're only for struct templates.
fn zip_frames_rotations(s32 size, ref auto first, ref auto second) {
    std::Array<AnimationFrame<Quaternion>, size> frames;
    
    for (u16 i = 0, i < size, i += 1) {
        frames.data[i].time = first[i];
        frames.data[i].value = second[i];
    }
    
    return frames;
};

fn zip_frames_positions(s32 size, ref auto first, ref auto second) {
    std::Array<AnimationFrame<Vec4f>, size> frames;
    
    for (u16 i = 0, i < size, i += 1) {
        frames.data[i].time = first[i];
        frames.data[i].value = second[i];
    }
    
    return frames;
};

fn zip_frames_scales(s32 size, ref auto first, ref auto second) {
    std::Array<AnimationFrame<Vec3f>, size> frames;
    
    for (u16 i = 0, i < size, i += 1) {
        frames.data[i].time = first[i];
        frames.data[i].value = second[i];
    }
    
    return frames;
};

struct OptimizedBoneAnimation {
    padding[4]; // Unknown
    if (parent.subVersion >= 2) {
        u16 numBoneKeyframes;
    } else {
        u32 numBoneKeyframes;
    }
    float boneTimes[numBoneKeyframes];
    Quaternion rotations[numBoneKeyframes];
    std::Array<AnimationFrame<Quaternion>, numBoneKeyframes> animFrames = zip_frames_rotations(numBoneKeyframes, boneTimes, rotations);
    padding[4]; // Unknown
    padding[4]; // Unknown
};

struct BoneActivites {
    u8 numBones;
    s32 numActivityFrames;
    padding[4]; // Unknown
    padding[numBones]; // Need to do stuff with the bytes
};

struct OptimizedAnimationAssetData<auto Metadata> : AssetData {
    continue; // The structure is different, need to figure it out.
    u64 pos = $;
    // It MIGHT be the version. Since tpac tool has it as always being 1 but then animation_clips ended up breaking at some point and here we have it as being 2.
    u32 subVersion; // Unknown.
    padding[4]; // Unknown
    s32 frameCount;
    if (subVersion == 1) {
        SizedString skeleton;
    }
    s32 numFrames;
    if (numFrames != frameCount) {
        std::warning(std::format("Number of frames don't match at 0x{:X}", $));
    }
    s32 numBones;
    OptimizedBoneAnimation bonesAnims[numBones];
    s32 numRootKeyframes;
    float rootTimes[numRootKeyframes];
    Vec4f positions[numRootKeyframes];
    AnimationFrame<Vec4f> rootPositionFrames = zip_frames_positions(numRootKeyframes, rootTimes, positions);
    BoneActivites boneActivites;
    s32 unknownOffset;
    s32 delta = (pos - $) - unknownOffset;
};

struct ShortenedOptimizedAnimationAssetData<auto Metadata> : AssetData { };

// I don't think we can assign values to a parent's local variable, so I'm having to take the long way around
fn get_mipmap_sizes(s16 arraySize, s32 width, s32 height, s32 alignSize, s32 pixelSize) { 
    s32 imageWidth = width;
    s32 imageHeight = height;
    std::Array<s32, arraySize> readSizes;
    
    for (u16 i = 0, i < arraySize, i += 1) { 
        s32 alignedWidth = imageWidth;
        s32 alignedHeight = imageHeight;
        
        if (alignedWidth % alignSize != 0) {
            alignedWidth += alignSize - (alignedWidth % alignSize);
        }
     
        if (alignedHeight % alignSize != 0) {
            alignedHeight += alignSize - (alignedHeight % alignSize);
        }
        
        // Prevent overflow for mega textures or underflow for very small mipmaps
        s32 readSize = alignedWidth * alignedHeight;
        if (readSize >= 8 && (readSize & 7) == 0) {
            readSize = readSize / 8 * pixelSize;
        } else {
            readSize = readSize * pixelSize / 8;
        }
        
        // Kind of unintuitive, having to go through .data
        readSizes.data[i] = readSize; 
        imageWidth = std::math::max(imageWidth >> 1, 1);
        imageHeight = std::math::max(imageHeight >> 1, 1);  
    }
    
    return readSizes;
};

struct TextureRawMipmap {
    s32 readSize = parent.readSizes.data[std::core::array_index()];
    padding[readSize]; // We're not gonna be doing anything with the pixel data here.
};

struct TextureRawImage {
    std::Array<s32, parent.arraySize> readSizes = get_mipmap_sizes(parent.arraySize, parent.width, parent.height, parent.alignSize, parent.pixelSize);
    TextureRawMipmap mipmaps[parent.arraySize];
};

struct TexturePixelAssetData<auto Metadata> : AssetData {
    s16 arraySize = 1 [[export]];
    s8 numMipmaps = 1 [[export]];
    if (Metadata.arrayCount > 0) {
        arraySize = Metadata.arrayCount;
    }
    if (Metadata.mipMapCount > 0) {
        numMipmaps = Metadata.mipMapCount;
    }
    if (!Metadata.width || !Metadata.height || Metadata.format == TextureFormat::UNKNOWN) {
        std::warning(std::format("Invalid texture metadata at 0x{:X}", $));
    }
    s32 width = Metadata.width                          [[export]];
    s32 height = Metadata.height                        [[export]];
    
    TextureFormat format = Metadata.format              [[export]];
    s32 alignSize = get_texture_align_size(format);
    s32 pixelSize = get_texture_bits_per_pixel(format); 
    
    TextureRawImage rawImage;
};

struct TextureImportSettingsAssetData<auto Metadata> : AssetData {
    SizedString unknownString; // Unknown
    padding[parent.actualSize - 4]; // Unknown
};

struct TextureSourceInfoAssetData<auto Metadata> : AssetData {
    s32 width;
    s32 height;
    s32 depth;
    s32 array;
    s32 mipmap;
    SizedString format;
    u64 sourceSize;
};

enum BoneConstraintType : u8 {
    HINGE_JOINT,
    D6_JOINT,
    IK
};

fn get_bone_constraint_type(str type) {
    match(type) {
        ("hinge"): return BoneConstraintType::HINGE_JOINT;
        ("d6"): return BoneConstraintType::D6_JOINT;
        ("ik"): return BoneConstraintType::IK;
        (_): std::warning(std::format("Unknown bone constraint type at 0x{:X}", $));
    }
};

struct BoneBody {
    SizedString boneName;
    bool enableBlend;
    SizedString type;
    SizedString bodyType;
    float mass;
    Vec4fAsVec3 ragdollPosOne;
    Vec4fAsVec3 ragdollPosTwo;
    float ragdollRadius;
    Vec4fAsVec3 collisionPosOne;
    Vec4fAsVec3 collisionPosTwo;
    float collisionRadius;
    float collisionMaxRadius;
};

struct HingeJointConstraint {
    float unknownFloatOne; // Unknown
    float unknownFloatTwo; // Unknown
} [[static]];

struct D6JointConstraint {
    SizedString axisLockX;
    SizedString axisLockY;
    SizedString axisLockZ;
    SizedString twistLock;
    SizedString swingOneLock;
    SizedString swingTwoLock;
    float axisLimit;
    float twistLowerLimit;
    float twistUpperLimit;
    float swingOneLimit;
    float swingTwoLimit;
};

struct IKConstraint {
    std::print("IKConstraint");
    u32 unknownOne; // Unknown
    float swingOneLimit;
    float swingTwoLimit;
    float twistLowerLimit;
    float twistUpperLimit;
} [[static]];

struct BoneConstraint {
    u32 version;
    SizedString type;
    SizedString constraintName;
    SizedString constraintBoneOne;
    SizedString constraintBoneTwo;
    Quaternion rotation;
    Vec4fAsVec3 position;
    
    match(get_bone_constraint_type(type)) {
        (BoneConstraintType::HINGE_JOINT): HingeJointConstraint constraint;
        (BoneConstraintType::D6_JOINT): D6JointConstraint constraint;
        (BoneConstraintType::IK): IKConstraint constraint;
    }
};

struct SkeletonAssetUserData<auto Metadata> : AssetData { 
    float boundingBoxPadding;
    Vec4fAsVec3 boundingBoxMin;
    Vec4fAsVec3 boundingBoxMax;
    SizedString usage;
    SizedString unknownString; // Unknown
    type::GUID unknownGuid; // Unknown
    s32 numBodies;
    BoneBody bodies[numBodies];
    s32 unknownOne; // Unknown
    s32 numConstraints;
    BoneConstraint constraints[numConstraints];
};

struct SkeletonBoneNode {
    SizedString boneName;
    s32 boneParent;
    Mat4f restFrame;
};

struct SkeletonDefinitionAssetData<auto Metadata> : AssetData { 
    SizedString name;
    s32 numBones;
    SkeletonBoneNode bones[numBones];
};

// There can be loads of these and we can't make this static.
// So if you want to read them all in, you'll most likely need to increase the pattern limit
struct BoneAnimation {
    u32 unknownRotationOne; // Unknown
    u32 unknownRotationTwo; // Unknown
    // How we use the timings here is not right, but it works when reading them in
    u32 numTimesOne;
    float timesOne[numTimesOne];
    Quaternion quats[numTimesOne];
    std::Array<AnimationFrame<Quaternion>, numTimesOne> rotationFrames = zip_frames_rotations(numTimesOne, timesOne, quats);
    u32 unknownRotationThree; // Unknown
    u32 unknownRotationFour; // Unknown
    u32 numTimesTwo;
    float timesTwo[numTimesTwo];
    Vec4f positions[numTimesTwo];
    std::Array<AnimationFrame<Vec4f>, numTimesTwo> positionFrames = zip_frames_positions(numTimesTwo, timesTwo, positions);
};

struct AnimationDefinitionAssetData<auto Metadata> : AssetData { 
    SizedString name;
    u32 numBoneAnims;
    // std::print("animation - {} - {} bones anims", name, numBoneAnims);
    BoneAnimation boneAnims[numBoneAnims];
    u32 unknownRootPositionOne; // Unknown
    u32 unknownRootPositionTwo; // Unknown
    s32 numTimesOne;
    float timesOne[numTimesOne];
    Vec4f positions[numTimesOne];
    std::Array<AnimationFrame<Vec4f>, numTimesOne> rootPositionFrames = zip_frames_positions(numTimesOne, timesOne, positions);
    u32 unknownRootPositionThree; // Unknown
    u32 unknownRootPositionFour; // Unknown
    s32 numTimesTwo;
    float timesTwo[numTimesTwo];
    Vec3f scales[numTimesTwo];
    std::Array<AnimationFrame<Vec3f>, numTimesTwo> rootScaleFrames = zip_frames_scales(numTimesTwo, timesTwo, scales);
};

// Testing out ways to reduce patterns
struct PhysicsShapeCapsule_1 { 
    u32 unknownOne; // Unknown
    float radius;
    Vec4fAsVec3 center;
    Vec4fAsVec3 axis;
    u32 unknownTwo; // Unknown
} [[static]];

struct PhysicsShapeCapsule { 
    PhysicsShapeCapsule_1 [[inline]];
    StringList flags;
    SizedString physicsMaterialName;
};

struct PhysicsShapeSphere_1 {
    u32 unknownOne; // Unknown
    float radius;
    Vec4fAsVec3 center;
    Vec4fAsVec3 axis;
    u32 unknownTwo; // Unknown
} [[static]];

struct PhysicsShapeSphere { 
    PhysicsShapeSphere_1 [[inline]];
    StringList flags;
    SizedString physicsMaterialName;
};

struct PhysicsManifoldFace {
    s32 physicsMaterialIndex;
    StringList flags;
    s32 indOne;
    s32 indTwo;
    s32 indThree;
    s32 indFour;
};

struct PhysicsShapeManifold { 
    u32 unknownOne; // Unknown
    s32 numVertices;
    Vec4fAsVec3 vertices[numVertices];
    StringList unknownPhysicsMaterials; // Unknown
    s32 numFaces;
    PhysicsManifoldFace faces[numFaces];
};

struct PhysicsDescriptionAssetData<auto Metadata> : AssetData { 
    SizedString name;
    s32 numCapsules;
    PhysicsShapeCapsule capsules[numCapsules];
    s32 numSpheres;
    PhysicsShapeSphere spheres[numSpheres];
    s32 numManifolds;
    PhysicsShapeManifold manifolds[numManifolds];
    // std::print("physicsshape - {} - {} capsules, {} spheres and {} manifolds", name, numCapsules, numSpheres, numManifolds);
};

struct Vec3fWithKey {
    float key;
    Vec4fAsVec3 value;
} [[static]];

struct FloatWithKey {
    float key;
    float value;
} [[static]];

struct ParticleColorParameter {
    padding[4]; // Unknown
    s32 numColours;
    Vec3fWithKey colours[numColours]; // These would go into a dictionary but I'm not using the values anyway
    s32 numAlphas;
    FloatWithKey alphas[numAlphas];
};

struct ParticleCurve {
    u32 version;
    float default;
    float curveMultiplier;
    s32 numKeys;
    Vec4fPair keys[numKeys];
};

struct ParticleEmitterParameter {
    padding[4]; // Unknown
    padding[4]; // Unknown
    padding[4]; // Unknown float
    padding[4]; // Unknown float
    ParticleCurve curve;
};

// parameter
// parameters
// fadeout_distance
// fadeout_coef
// camera_fadeout_coef
// camera_fadeout_far_coef
// normal_vector_as_alpha_coef
// fixed_particle_initial_speed
// sample_mesh
// decal_material
// emission_speed_limit
// local_force
// emit_disc_radius
// emit_disc_radius_inner
// emit_sphere_radius
// emit_sphere_radius_inner
// emit_box_size
// emit_volume_type
// max_alive_particle_count
// emit_volume
// inherit_emitter_velocity
// scale_with_emitter_velocity_coef
// skew_with_partcile_velocity_coef
// skew_with_particle_velocity_limit
// emitter_life
// emission_velocity_model
// user_color_from_terrain
// enable_collision
// select_random_sample_mesh
// radial_rotation_speed
// normal_vector_z_as_alpha
// comp_element
// collide_with_objects
// blend_sprites
// local_simulation
// create_decal_on_each_collision
// order_by_distance
// emit_while_moving
// dont_emit_while_moving
// emit_on_terrain
// spherical_normals
// permanent_collision_decals
// ranomize_collision_decal_rotation
// create_decal_on_collision
// select_random_sprite
// local_emit_dir
// emit_at_once
// initial_color
// skew_with_respect_to_particle_velocity
// skew_with_respect_to_emitter_velocity
// uses_sprite_animation
// loop_sprite
// stick
// turn_to_velocity_forward
// turn_to_velocity_side
// color_over_time
// particle_collision
// particle_death
// particle_spawn
// mutliply
// random_velocity_components
// random_in_cone
// cone_emit_angle
// initial_rotation
// collision_angular_damping
// collision_damping
// radial_velocity
// activation_delay
// particle_life
// decal_materials
// sample_mesh_guid
// emit_velocity_x
// emit_velocity_y
// emit_velocity_z
// emit_rotation_speed
// wind_effect
// turbulence_strength
// emission_rate
// cone_emit_velocity
// particle_size
// particle_color
// create_decal_only_once
// collide_with_environment

// --- These might not be a part of the emitter chunk but the strings are lumped together ---
// enable_gi
// soften_alpha_with_water
// use_sky_visibility
// enable_point_light_shading

// Many of these ParticleEmitter will have us reaching the pattern limit. We can't make it static either.
// I think the only option if we do hit the limit, is to just increase it.
struct ParticleEmitter {
    u32 subVersion;
    type::GUID guidOne; // Unknown
    type::GUID guidTwo; // Unknown
    type::GUID guidThree; // Unknown
    type::GUID guidFour; // Unknown
    SizedString name;
    u32 uTwo; // No idea about uOne
    StringList flags;
    SizedString particleSizeCurveOperation;
    SizedString sFour; // Unknown
    float fOne; // Unknown. f for float
    u32 uThree; // Unknown. u for uint
    float fTwo; // Unknown
    float fThree; // Unknown
    s32 iOne; // Unknown
    s32 iTwo; // Unknown
    s32 iThree; // Unknown
    s32 iFour; // Unknown
    s32 iFive; // Unknown
    float fFour; // Unknown
    float fFive; // Unknown
    float fSix; // Unknown
    float fSeven; // Unknown
    float fEight; // Unknown
    float fNine; // Unknown
    float fTen; // Unknown
    float fEleven; // Unknown
    float backlightMultiplier;
    float diffuseMultiplier;
    float emissiveMultiplier;
    float heatmapMultiplier;
    float fSixteen; // Unknown
    float fSeventeen; // Unknown
    float coneEmitAngle;
    float fNineteen; // Unknown
    float fTwenty; // Unknown
    float fTwentyOne; // I'm committed to this bloody naming scheme.
    Vec4fAsVec3 vOne; // Unknown
    Vec4fAsVec3 vTwo; // Unknown
    ParticleEmitterParameter curveOne;
    type::GUID guidFive; // Unknown
    SizedString collisionBehaviour;
    SizedString emissionVelocityModel;
    if (subVersion >= 2) {
        SizedString sThree; // Unknown
    }
    ParticleEmitterParameter curveTwo; // Unknown
    ParticleEmitterParameter curveThree; // Unknown
    ParticleEmitterParameter curveFour; // Unknown
    ParticleEmitterParameter curveFive; // Unknown
    ParticleEmitterParameter curveSix; // Unknown
    u32 uFour; // Unknown
    u32 uFive; // Unknown
    float particleSizeBase;
    float particleSizeBias;
    ParticleCurve curveSeven; // Unknown
    ParticleCurve curveEight; // Unknown
    ParticleEmitterParameter curveNine; // Unknown
    ParticleEmitterParameter curveTen; // Unknown
    ParticleEmitterParameter curveEleven; // Unknown
    ParticleEmitterParameter curveTwelve; // Unknown
    ParticleEmitterParameter curveThirteen; // Unknown
    ParticleEmitterParameter curveFourteen; // Unknown
    if (subVersion >= 1) {
        ParticleEmitterParameter curveFifteen; // Unknown
    }
    u32 uSix; // Unknown
    float fTwentyTwo; // Unknown
    float fTwentyThree; // Unknown
    u32 uSeven; // Unknown
    float fTwentyFour; // Unknown
    float fTwentyFive; // Unknown
    u32 uEight; // Unknown
    float fTwentySix; // Unknown
    float fTwentySeven; // Unknown
    SizedString billboardType;
    SizedString emitVolumeType;
    ParticleColorParameter colour;
    Vec4fAsVec3 vThree; // Unknown
    float fTwentyEight; // Unknown
    float fTwentyNine; // Unknown
    float fThirty; // Unknown
    float fThirtyOne; // Unknown
    Vec4fAsVec3 vFour; // Unknown
    Vec4fAsVec3 vFive; // Unknown
    Vec4fAsVec3 gravity;
    Vec4fAsVec3 vSeven; // Unknown
    Vec4fAsVec3 fixedBillboardDirection;
    float fThirtyTwo; // Unknown
    Int32Pair textureSpriteCount;
    u32 textureSpriteFrameCount;
    float textureSpriteFrameRate;
    s32 numGuids;
    type::GUID guids[numGuids];
    Vec2f decalMinScale;
    Vec2f decalMaxScale;
    Vec2f quadScale;
    Vec2f quadBias;
    s32 skinnedDecalStartIndex;
    s32 skinnedDecalEndIndex;
    u32 maxAliveParticleCount;
    SizedString emitterSoundCode;
    SizedString sEleven; // Unknown. Always empty
    float fThirtyFour; // Unknown. Always 1f
};

struct ParticleEffectAssetData<auto Metadata> : AssetData { 
    SizedString soundCode;
    s32 numFloats; 
    float unknownFloats[numFloats]; // Unknown
    
    s32 emitterNum;
    ParticleEmitter emitters[emitterNum];
    
    // NOT WORKING - It seems that it's trying to create an extra ParticleEmitter even though I'm assigning to a local variable
    // if (std::core::member_count(emitters) >= 1) {
    //     ParticleEmitter emitter = emitters[emitterNum - 1] [[export]];
    // }
    
    std::print("particle - {} emitter(s)", emitterNum);
};

struct MorphStatus {
    s32 target;
    float progress;
} [[static]];

struct MorphFrame {
    s32 frame;
    s32 numVerts;
    MorphStatus morphs[numVerts];
};

struct MorphDefinitionAssetData<auto Metadata> : AssetData { 
    SizedString name;
    s32 numMorphFrames;
    // std::print("morphanim - {} - {} morph frames", name, numMorphFrames);
    MorphFrame morphFrames[numMorphFrames];
};

fn vertex_stream_has_q_tangent(auto Metadata, type::GUID ownerGuid) {
    if (std::core::member_count(Metadata.meshes) <= 0) {
        return false;
    }
    for (u16 i = 0, i < std::core::member_count(Metadata.meshes), i += 1) {
        if (Metadata.meshes[i].meshGuid != ownerGuid) {
            continue;
        }
        
        if (Metadata.meshes[i].vertexCount >= std::limits::u16_max()) {
            return true;
        }
    }
    
    return false;
};

// It could be added in the above function but I just don't want long names. Aesthetic over performance
fn vertex_stream_is_32_bit_index(auto Metadata, type::GUID ownerGuid) {
    if (std::core::member_count(Metadata.meshes) <= 0) {
        return false;
    }
    for (u16 i = 0, i < std::core::member_count(Metadata.meshes), i += 1) {
        if (Metadata.meshes[i].meshGuid != ownerGuid) {
            continue;
        }
        
        if (Metadata.meshes[i].vertexCount >= std::limits::u16_max()) {
            return true;
        }
    }
    
    return false;
};

struct VertexStreamAssetData<auto Metadata> : AssetData { 
    // Texture -> VertexStream has a different structure
    if (!std::core::has_member(Metadata, "meshes")) {
        return false;
    }
    bool use32Bit = vertex_stream_is_32_bit_index(Metadata, parent.segGuid);
    bool hasQTangent = vertex_stream_has_q_tangent(Metadata, parent.segGuid);
    
    s32 numIndices;
    if (use32Bit) {
        s32 indices[numIndices];
    } else {
        u16 indices[numIndices];
    }
    
    s32 arrayLength = 26;
    if (hasQTangent) {
        arrayLength += 2;
    }
    
    u64 sizes[arrayLength];
    Colour coloursOne[s32(sizes[1] / 4)];
    Colour coloursTwo[s32(sizes[3] / 4)];
    Vec2f uvsOne[s32(sizes[5] / 8)];
    Vec2f uvsTwo[s32(sizes[7] / 8)];
    Vec3f positions[s32(sizes[9] / 12)];
    Vec3f unknownPositions[s32(sizes[11] / 12)];
    Vec3f normals[s32(sizes[13] / 12)];
    Vec4f tangents[s32(sizes[15] / 16)];
    BoneWeight boneWeights[s32(sizes[19] / 4)];
    BoneIndex boneIndices[s32(sizes[17] / 4)];
    u32 compressedNormals[s32(sizes[21] / 4)];
    u64 compressedPositions[s32(sizes[23] / 8)];
    u32 compressedTangent[s32(sizes[25] / 4)];
    if (hasQTangent) {
        u64 tangentTransforms[s32(sizes[27] / 8)];
    }
};

struct MorphVertexFrame {
    s32 time = parent.frameTimes[std::core::array_index()];
    s32 numPositions;
    Vec4f positions[numPositions];
    s32 numNormals;
    Vec4f normals[numNormals];
};

struct MeshAssetEditData<auto Metadata> : AssetData { 
    s32 numPositions;
    Vec4f positions[numPositions];
    s32 numUnused;
    Vec4f unusedVec3[numUnused];
    s32 numVertices;
    Vertex vertices[numVertices];
    s32 numFaces;
    Face faces[numFaces];
    s32 numMorphFrames;
    s32 frameTimes[numMorphFrames] [[hidden]];
    MorphVertexFrame morphFrames[numMorphFrames];
    s32 numBones;
    Bone bones[numBones]; // Bone weights and indices
    s32 numFaceSmoothingGroupMasks;
    s32 faceSmoothingGroupMasks[numFaceSmoothingGroupMasks];
};

struct EditModeAssetMiscData<auto Metadata> : AssetData { 
    // It could be the pairings between the material slot in the fbx and the material name in bl's editor
    s32 numStringPairs;
    StringPair unknownStringPairs[numStringPairs];
};

struct ClothAssetMappingData<auto Metadata> : AssetData { };

struct GeometrySettingsItem {
    SizedString unknownString; // Unknown
    padding[1]; // Unknown bool
    padding[1]; // Unknown bool
    padding[1]; // Unknown bool
    padding[1]; // Unknown bool
    padding[1]; // Unknown bool
    
    if (parent.version >= 1) {
        padding[1]; // Unknown bool
    }
    
    if (parent.version >= 2) {
        SizedString unknownStringTwo; // Unknown
    }
    
    if (parent.version >= 1) {
        Vec4f unknownVec;
    }
};

struct GeometrySettingsAssetData<auto Metadata> : AssetData { 
    s32 version = 3; // Tpac tool hardcodes this number for standalone geometry settings
    
    // FbxSettingsAssetData calls its own GeometrySettings
    if (parent.version != null) {
        version = parent.version;
    }
    
    padding[1]; // Unknown bool
    padding[1]; // Unknown bool
    padding[1]; // Unknown bool
    padding[1]; // Unknown bool
    padding[1]; // Unknown bool
    padding[1]; // Unknown bool
    
    s32 numSettings;
    GeometrySettingsItem settings[numSettings];
    
    s32 numUnknown;
    StringBoolPair unknownItems[numUnknown];
};

struct FbxSettingsAssetData<auto Metadata> : AssetData { 
    SizedString blendShapeImport;
    padding[1]; // Unknown bool
    SizedString convertToUnit;
    s32 version;
    GeometrySettingsAssetData<Metadata> geometrySettings;
};

struct LowResMipchainAssetData<auto Metadata> : AssetData { };

struct ProceduralSourceInfoData<auto Metadata> : AssetData { };

struct ProceduralPixelData<auto Metadata> : AssetData { };

struct ClothCookAssetData<auto Metadata> : AssetData { };

struct Thumbnail2DAssetData<auto Metadata> : AssetData { };

struct PhysicsSphereDynamicCookAssetData<auto Metadata> : AssetData { };

struct PhysicsSphereStaticCookAssetData<auto Metadata> : AssetData { };

struct VectorFieldAssetData<auto Metadata> : AssetData { };

struct Segment<auto Metadata> {
    u64 pos = $;
    u64 offset;
    u64 actualSize;
    u64 storageSize;
    type::GUID segGuid;
    type::GUID segTypeGuid;
    SegmentType segType = get_segment_type(segTypeGuid) [[export]];
    padding[8]; // Unknown
    padding[4]; // Unknown
    StorageFormat storageFormat;
    
    if (!parent.include_asset) {
        continue;
    }
    
    u8 rawData[storageSize] @ offset [[hidden]];
    
    std::mem::Section dataSection = std::mem::create_section(std::format("{} - {} - {}", parent.assetName, 
        std::string::to_string(parent.assetType), std::string::to_string(segType)));
    
    // I think the lz4 function is setting a max section size that overwrites anything we set
    // If this is the case then we are losing data in the section
    if (storageFormat == StorageFormat::LZ4HC) {
        // std::mem::set_section_size(dataSection, storageSize);
        hex::dec::lz4_decompress(rawData, dataSection, false);
    } else {
        // std::mem::set_section_size(dataSection, storageSize); // The size of a section is dynamic I believe
        std::mem::copy_value_to_section(rawData, dataSection, 0x00);
    }
    
    // std::print("{}", std::string::to_string(segType));
   
    // Pattern data for sections are split into a separate tab. 
    // I can't seem to find how to merge the section data into the main tab.
    match (segType) {
        (SegmentType::TEXTURE_SOURCE_INFO): TextureSourceInfoAssetData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::TEXTURE_IMPORT_SETTINGS): TextureImportSettingsAssetData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::TEXTURE_PIXEL_DATA): TexturePixelAssetData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::SKELETON_USER_DATA): SkeletonAssetUserData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::SKELETON_DEFINITION): SkeletonDefinitionAssetData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::ANIMATION_DEFINITION): AnimationDefinitionAssetData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::PHYSICS_DESCRIPTION): PhysicsDescriptionAssetData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::PARTICLE_EFFECT_DATA): ParticleEffectAssetData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::MORPH_DEFINITION): MorphDefinitionAssetData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::VERTEX_STREAM_DATA): VertexStreamAssetData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::MESH_EDIT_DATA): MeshAssetEditData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::EDIT_MODE_MISC_DATA): EditModeAssetMiscData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::CLOTH_MAPPING_DATA): ClothAssetMappingData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::GEOMETRY_SETTINGS): GeometrySettingsAssetData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::FBX_SETTINGS): FbxSettingsAssetData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::SHORTENED_OPTIMIZED_ANIMATION): ShortenedOptimizedAnimationAssetData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::OPTIMIZED_ANIMATION): OptimizedAnimationAssetData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::LOWRES_MIPCHAIN): LowResMipchainAssetData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::PROCEDURAL_SOURCE_INFO): ProceduralSourceInfoData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::PROCEDURAL_PIXEL_DATA): ProceduralPixelData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::PHYSICS_SPHERE_DYNAMIC_COOK): PhysicsSphereDynamicCookAssetData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::PHYSICS_SPHERE_STATIC_COOK): PhysicsSphereStaticCookAssetData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::CLOTH_COOK): ClothCookAssetData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::THUMBNAIL_2D): Thumbnail2DAssetData<Metadata> data @ 0x00 in dataSection;
        (SegmentType::VECTOR_FIELD_VECTOR_DATA): VectorFieldAssetData<Metadata> data @ 0x00 in dataSection;
    }
    
    // std::mem::delete_section(dataSection);
};

struct AssetChunk {
    ASSET_COUNT += 1;
    if (ASSET_LIMIT != 0 && ASSET_COUNT > ASSET_LIMIT) {
        continue; // If we're over our set asset limit.
    }
    
    type::GUID typeGuid;
    AssetType assetType = get_asset_type(typeGuid) [[export]];
    type::GUID assetGuid;
    
    if (header.packageVersion > 1) {
      u32 assetVersion;  
    }
    
    // std::print(std::core::array_index());
    SizedString assetName;
    auto metadata = null;
    bool include_asset = include_asset_type(assetType);
    
    // std::print("{}", assetType);
    if (!include_asset) {
        u64 metaDataSize;
        padding[metaDataSize];
    } else {
        match (assetType) {
            (AssetType::GEOMETRY): GeometryAssetItem metadata;
            (AssetType::TEXTURE): TextureAssetItem metadata;
            (AssetType::MATERIAL): MaterialAssetItem metadata;
            (AssetType::METAMESH): MetaMeshAssetItem metadata;
            (AssetType::SKELETON): SkeletonAssetItem metadata;
            (AssetType::SKELETAL_ANIMATION): SkeletalAnimationAssetItem metadata;
            (AssetType::ANIMATION_CLIP): AnimationClipAssetItem metadata;
            (AssetType::MORPH_ANIMATION): MorphAnimationAssetItem metadata;
            (AssetType::PHYSICS_SHAPE): PhysicsShapeAssetItem metadata;
            (AssetType::SHADER): ShaderAssetItem metadata;
            (AssetType::PARTICLE): ParticleAssetItem metadata;
            (AssetType::PROCEDURAL_VECTOR_FIELD): ProceduralVectorFieldAssetItem metadata;
            (_): {
                u64 metaDataSize;
                padding[metaDataSize];
                std::warning(std::format("Unknown chunk type guid at 0x{:X}", $));
            }
        }
    }
    
    padding[8]; // Unknown checksum
    
    s32 numDataSegments;
    // std::print("{} - {} segments", assetName, std::string::to_string(numDataSegments));
    Segment<metadata> segments[numDataSegments];
    
    s32 numDependencies;
    UnknownAssetDependency unknownDependencies[numDependencies];
    
    if (!include_asset) {
        continue;
    }
};

HeaderChunk header @ 0x00;
std::print("{} assets, {} limit", header.numResources, ASSET_LIMIT);
AssetChunk assets[header.numResources] @ 0x24;