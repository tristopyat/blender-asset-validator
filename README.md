# Blender Asset Validator

A lightweight Blender add-on for validating and fixing selected static-mesh assets before export to a game engine.

## Interface Languages

The add-on includes English and Russian interface languages.

### English

![Asset Validator English interface](screenshots/asset_validator_panel_en.png)

### Russian

![Asset Validator Russian interface](screenshots/asset_validator_panel_ru.png)

## Features

- Checks whether object names start with `SM_`
- Detects spaces in object names
- Detects unapplied Rotation and Scale
- Checks whether a mesh has a UV map
- Displays validation results in the 3D View sidebar
- Selects objects that failed validation
- Applies Rotation and Scale without changing Location
- Fixes names by adding `SM_` and replacing spaces with underscores
- Automatically reruns validation after fixes

## Requirements

- Blender 4.2 or newer
- Tested with Blender 5.3

## Installation

1. Download `asset_validator.py`.
2. Open Blender.
3. Go to `Edit > Preferences > Add-ons`.
4. Open the menu in the top-right corner.
5. Select `Install from Disk`.
6. Choose `asset_validator.py`.
7. Enable the Asset Validator add-on.
8. In the 3D Viewport, press `N` and open the `Asset Tools` tab.

## Validation Rules

Selected mesh objects are checked for:

- the `SM_` naming prefix;
- spaces in the object name;
- unapplied Scale;
- unapplied Rotation;
- a missing UV map.

## Available Actions

- Validate selected mesh objects
- Select objects with validation problems
- Apply Rotation and Scale
- Fix object names
- Show validation results directly in the sidebar

Location is intentionally not applied automatically.

## Roadmap

- Batch FBX export
- Export blocking when validation errors are found
- Configurable naming rules
- Unreal Engine-oriented export settings

## License

This project is licensed under the MIT License.

## Author

[tristapyat on ArtStation](https://www.artstation.com/tristapyat)
