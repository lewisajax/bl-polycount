import os
from lib.tpac.package import Package
from lib.submodule import SubModule

def main():
    out_dir = "C:/Users/Lewis/Desktop/bl-polycount/output"
    game_dir = "C:/Program Files (x86)/Steam/steamapps/common/Mount & Blade II Bannerlord"
    modules_path = os.path.join(game_dir, "Modules")
    module_names = ["Native", "SandBoxCore", "SandBox", "StoryMode", "CustomBattle", "SeparatistCrisis.Items", "SeparatistCrisis.Scenes", "SeparatistCrisis.Core" ]
    # module_names = ["Native"]

    modules: dict[str, SubModule] = dict()
    packages: dict[str, list[Package]] = dict()
    prefab_cache: dict[str, tuple[int, int]] = dict()
    item_cache: dict[str, tuple[int, int]] = dict()
    crafting_cache: dict[str, tuple[int, int]] = dict()

    if (os.path.isdir(modules_path) != False):
        
        # Packages of all modules first
        for module_name in module_names:
            module_path = os.path.join(modules_path, module_name)
            packages[module_name] = []
            assets_dir = os.path.join(module_path, "AssetPackages")

            if (os.path.isdir(assets_dir)):
                asset_paths = os.listdir(assets_dir)
                for path in asset_paths:
                    try:
                        packages[module_name].append(Package.from_file(assets_dir, path))
                    except IOError:
                        print(f"Unknown file type found in AssetPackages: {path} under {module_name}")

                for package in packages[module_name]:
                    package.update()

        # 1st pass through
        for module_name in module_names:
            module_path = os.path.join(modules_path, module_name)

            module: SubModule = SubModule(module_path)
            modules[module_name] = module

            module.read_crafting_pieces(packages, crafting_cache)
        
        # SECOND pass through
        for module_name in module_names:
            module_path = os.path.join(modules_path, module_name)
            module = modules[module_name]

            module.read_items(packages, item_cache)
            module.read_crafted_items(packages, item_cache, modules) # Move the reading of crafted items into read_items
            module.read_equipment_rosters(packages, item_cache, modules)
            module.read_prefabs(packages, prefab_cache)
        
        # TiRhD pass through
        for module_name in module_names:
            module_path = os.path.join(modules_path, module_name)
            module = modules[module_name]

            module.read_npc_characters(packages, item_cache, modules)

        # Write it all out
        for module_name in module_names:
            module: SubModule = modules[module_name]

            module.write_packages(module_name, packages[module_name], out_dir)
            module.write_crafting_pieces(module_name, out_dir)
            module.write_items(module_name,out_dir)
            module.write_npc_characters(module_name,out_dir)
            module.write_prefabs(module_name, out_dir)

        pass

if __name__ == "__main__":
    main()