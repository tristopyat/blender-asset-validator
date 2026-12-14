# Blender Asset Validator

A lightweight Blender add-on for validating, fixing, and batch-exporting selected static-mesh assets for game-engine pipelines.

Current version: **v1.7.0**

## Interface Languages

The add-on includes English and Russian interface languages.

### English

![Asset Validator English interface](screenshots/asset_validator_panel_en2.png)

### Russian

![Asset Validator Russian interface](screenshots/asset_validator_panel_ru2.png)

## Features

- Checks object names against a configurable prefix (`SM_` by default)
- Allows name-prefix validation to be enabled or disabled
- Detects spaces in object names
- Detects unapplied Rotation and Scale
- Checks whether a mesh has a UV map
- Displays validation results in the 3D View sidebar
- Selects objects that failed validation
- Applies Rotation and Scale without changing Location
- Fixes names by adding the configured prefix and replacing spaces with underscores
- Automatically reruns validation after fixes
- Exports every selected mesh as a separate FBX file
- Allows the user to choose the export folder
- Preserves the original object selection after export
- Includes English and Russian interface languages

## Requirements

- Blender 4.2 or newer
- Tested with Blender 5.3

## Installation

1. Download `asset_validator.py` from the latest release or directly from the repository.
2. Open Blender.
3. Go to `Edit > Preferences > Add-ons`.
4. Open the menu in the top-right corner.
5. Select `Install from Disk`.
6. Choose `asset_validator.py`.
7. Enable the Asset Validator add-on.
8. In the 3D Viewport, press `N` and open the `Asset Tools` tab.

## Usage

### Validate Assets

1. Select one or more mesh objects.
2. Open the `Asset Tools` tab in the 3D View sidebar.
3. Configure the required naming prefix if necessary.
4. Enable or disable prefix validation.
5. Click `Validate Selected`.
6. Review the validation results displayed in the panel.

### Fix Problems

Use the available actions to:

- select objects with validation problems;
- apply Rotation and Scale;
- fix object names automatically.

Location is intentionally not applied automatically.

### Export FBX Files

1. Select one or more mesh objects.
2. Choose an output folder in `Export Folder`.
3. Click `Export Selected FBX`.

Every selected mesh is exported as a separate FBX file.

## Validation Rules

Selected mesh objects are checked for:

- the configurable naming prefix (`SM_` by default);
- spaces in the object name;
- unapplied Scale;
- unapplied Rotation;
- a missing UV map.

## Available Actions

- Validate selected mesh objects
- Select objects with validation problems
- Apply Rotation and Scale
- Fix object names
- Configure the required naming prefix
- Enable or disable prefix validation
- Export selected mesh objects as separate FBX files
- Show validation results directly in the sidebar

## Batch FBX Export

Each exported FBX file is named after its Blender object.

The exporter:

- exports only selected mesh objects;
- creates a separate FBX file for every mesh;
- creates the output folder if it does not exist;
- includes mesh modifier results without changing the scene;
- exports face smoothing and unit scale;
- disables animation export;
- uses `-Y Forward` and `Z Up`;
- restores the original selection and active object after export;
- reports the number of successfully exported files.

## License

This project is licensed under the MIT License.

## Author

[tristopyat on ArtStation](https://www.artstation.com/tristapyat)