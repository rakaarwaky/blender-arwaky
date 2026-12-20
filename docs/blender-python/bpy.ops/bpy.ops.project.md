# bpy.ops.project

# Project Operators

`bpy.ops.project.asset_library_add(*, directory='', hide_props_region=True, check_existing=False, filter_blender=False, filter_backup=False, filter_image=False, filter_movie=False, filter_python=False, filter_font=False, filter_sound=False, filter_text=False, filter_archive=False, filter_btx=False, filter_alembic=False, filter_usd=False, filter_obj=False, filter_volume=False, filter_folder=True, filter_blenlib=False, filemode=9, display_type='DEFAULT', sort_method='', name='', remote_url='', type='LOCAL')`

Add a directory to be used by the Project as source of assets

**Parameters:**
- **directory** (*str*) – Directory, Directory of the file (optional, never None)
- **hide_props_region** (*bool*) – Hide Operator Properties, Collapse the region displaying the operator settings (optional)
- **check_existing** (*bool*) – Check Existing, Check and warn on overwriting existing files (optional)
- **filter_blender** (*bool*) – Filter .blend files, (optional)
- **filter_backup** (*bool*) – Filter backup .blend files, (optional)
- **filter_image** (*bool*) – Filter image files, (optional)
- **filter_movie** (*bool*) – Filter movie files, (optional)
- **filter_python** (*bool*) – Filter Python files, (optional)
- **filter_font** (*bool*) – Filter font files, (optional)
- **filter_sound** (*bool*) – Filter sound files, (optional)
- **filter_text** (*bool*) – Filter text files, (optional)
- **filter_archive** (*bool*) – Filter archive files, (optional)
- **filter_btx** (*bool*) – Filter btx files, (optional)
- **filter_alembic** (*bool*) – Filter Alembic files, (optional)
- **filter_usd** (*bool*) – Filter USD files, (optional)
- **filter_obj** (*bool*) – Filter OBJ files, (optional)
- **filter_volume** (*bool*) – Filter OpenVDB volume files, (optional)
- **filter_folder** (*bool*) – Filter folders, (optional)
- **filter_blenlib** (*bool*) – Filter Blender IDs, (optional)
- **filemode** (*int*) – File Browser Mode, The setting for the file browser mode to load a .blend file, a library or a special file (in [1, 9], optional)
- **display_type** (*Literal**[**'DEFAULT'**, **'LIST_VERTICAL'**, **'LIST_HORIZONTAL'**, **'THUMBNAIL'**]*) – Display Type, (optional)
  - `DEFAULT` Default – Automatically determine display type for files.
  - `LIST_VERTICAL` Short List – Display files as short list.
  - `LIST_HORIZONTAL` Long List – Display files as a detailed list.
  - `THUMBNAIL` Thumbnails – Display files as thumbnails.

- **sort_method** (*str*) – File sorting mode, (optional)
- **name** (*str*) – Name, Identifier (not necessarily unique) for the asset library (optional, never None)
- **remote_url** (*str*) – URL, Remote URL to the asset library (optional, never None)
- **type** (*Literal**[**'REMOTE'**, **'LOCAL'**]*) – Type, The kind of asset library to add (optional)
  - `REMOTE` Add Remote Asset Library – Add an asset library referencing a remote repository with support for listing and updating asset libraries.
  - `LOCAL` Add Local Asset Library – Add an asset library managed via the file system without referencing an external repository.

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.project.asset_library_remove(*, index=0)`

Remove a path to a .blend file, so the Asset Browser will not attempt to show it anymore

**Parameters:**

**index** (*int*) – Index, (in [0, inf], optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.project.close(*, skip_save_check=False)`

Close the active project, starting a new file

**Parameters:**

**skip_save_check** (*bool*) – Skip check to prevent unsaved changes from being lost, (optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.project.config_save()`

Save the current project config to disk

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.project.new(*, name='Untitled Project', directory='', update_directory_from_name=False, existing_directory='')`

Create a new project

**Parameters:**
- **name** (*str*) – Name, Name of the project (optional, never None)
- **directory** (*str*) – Project Root Folder, Project folder, created if missing (optional, never None)
- **update_directory_from_name** (*bool*) – Update Directory From Name, (optional)
- **existing_directory** (*str*) – Project Root Folder, Folder of the current file or one of its parents, to turn into a project (optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.project.open(*, directory='', hide_props_region=True, check_existing=False, filter_blender=False, filter_backup=False, filter_image=False, filter_movie=False, filter_python=False, filter_font=False, filter_sound=False, filter_text=False, filter_archive=False, filter_btx=False, filter_alembic=False, filter_usd=False, filter_obj=False, filter_volume=False, filter_folder=True, filter_blenlib=False, filemode=8, display_type='DEFAULT', sort_method='', skip_save_check=False)`

Open a project, starting a new file in it

**Parameters:**
- **directory** (*str*) – Directory, Directory of the file (optional, never None)
- **hide_props_region** (*bool*) – Hide Operator Properties, Collapse the region displaying the operator settings (optional)
- **check_existing** (*bool*) – Check Existing, Check and warn on overwriting existing files (optional)
- **filter_blender** (*bool*) – Filter .blend files, (optional)
- **filter_backup** (*bool*) – Filter backup .blend files, (optional)
- **filter_image** (*bool*) – Filter image files, (optional)
- **filter_movie** (*bool*) – Filter movie files, (optional)
- **filter_python** (*bool*) – Filter Python files, (optional)
- **filter_font** (*bool*) – Filter font files, (optional)
- **filter_sound** (*bool*) – Filter sound files, (optional)
- **filter_text** (*bool*) – Filter text files, (optional)
- **filter_archive** (*bool*) – Filter archive files, (optional)
- **filter_btx** (*bool*) – Filter btx files, (optional)
- **filter_alembic** (*bool*) – Filter Alembic files, (optional)
- **filter_usd** (*bool*) – Filter USD files, (optional)
- **filter_obj** (*bool*) – Filter OBJ files, (optional)
- **filter_volume** (*bool*) – Filter OpenVDB volume files, (optional)
- **filter_folder** (*bool*) – Filter folders, (optional)
- **filter_blenlib** (*bool*) – Filter Blender IDs, (optional)
- **filemode** (*int*) – File Browser Mode, The setting for the file browser mode to load a .blend file, a library or a special file (in [1, 9], optional)
- **display_type** (*Literal**[**'DEFAULT'**, **'LIST_VERTICAL'**, **'LIST_HORIZONTAL'**, **'THUMBNAIL'**]*) – Display Type, (optional)
  - `DEFAULT` Default – Automatically determine display type for files.
  - `LIST_VERTICAL` Short List – Display files as short list.
  - `LIST_HORIZONTAL` Long List – Display files as a detailed list.
  - `THUMBNAIL` Thumbnails – Display files as thumbnails.

- **sort_method** (*str*) – File sorting mode, (optional)
- **skip_save_check** (*bool*) – Skip check to prevent unsaved changes from being lost, (optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.project.splash_image_clear()`

Clear the project custom splash artwork. The image file is not deleted from disk

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.project.splash_image_create(*, filepath='', hide_props_region=True, check_existing=False, filter_blender=False, filter_backup=False, filter_image=True, filter_movie=False, filter_python=False, filter_font=False, filter_sound=False, filter_text=False, filter_archive=False, filter_btx=False, filter_alembic=False, filter_usd=False, filter_obj=False, filter_volume=False, filter_folder=True, filter_blenlib=False, filemode=9, show_multiview=False, use_multiview=False, display_type='DEFAULT', sort_method='')`

Set the project splash artwork from an image file. The image will be cropped, scaled and saved as “.blender_project/splash.jpg”. For optimal results use a 2:1 aspect ratio

**Parameters:**
- **filepath** (*str*) – File Path, Path to file (optional, never None)
- **hide_props_region** (*bool*) – Hide Operator Properties, Collapse the region displaying the operator settings (optional)
- **check_existing** (*bool*) – Check Existing, Check and warn on overwriting existing files (optional)
- **filter_blender** (*bool*) – Filter .blend files, (optional)
- **filter_backup** (*bool*) – Filter backup .blend files, (optional)
- **filter_image** (*bool*) – Filter image files, (optional)
- **filter_movie** (*bool*) – Filter movie files, (optional)
- **filter_python** (*bool*) – Filter Python files, (optional)
- **filter_font** (*bool*) – Filter font files, (optional)
- **filter_sound** (*bool*) – Filter sound files, (optional)
- **filter_text** (*bool*) – Filter text files, (optional)
- **filter_archive** (*bool*) – Filter archive files, (optional)
- **filter_btx** (*bool*) – Filter btx files, (optional)
- **filter_alembic** (*bool*) – Filter Alembic files, (optional)
- **filter_usd** (*bool*) – Filter USD files, (optional)
- **filter_obj** (*bool*) – Filter OBJ files, (optional)
- **filter_volume** (*bool*) – Filter OpenVDB volume files, (optional)
- **filter_folder** (*bool*) – Filter folders, (optional)
- **filter_blenlib** (*bool*) – Filter Blender IDs, (optional)
- **filemode** (*int*) – File Browser Mode, The setting for the file browser mode to load a .blend file, a library or a special file (in [1, 9], optional)
- **show_multiview** (*bool*) – Enable Multi-View, (optional)
- **use_multiview** (*bool*) – Use Multi-View, (optional)
- **display_type** (*Literal**[**'DEFAULT'**, **'LIST_VERTICAL'**, **'LIST_HORIZONTAL'**, **'THUMBNAIL'**]*) – Display Type, (optional)
  - `DEFAULT` Default – Automatically determine display type for files.
  - `LIST_VERTICAL` Short List – Display files as short list.
  - `LIST_HORIZONTAL` Long List – Display files as a detailed list.
  - `THUMBNAIL` Thumbnails – Display files as thumbnails.

- **sort_method** (*str*) – File sorting mode, (optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.project.variable_add(*, variable_type='STRING')`

Add a new variable to the current project

**Parameters:**

**variable_type** (*Literal**[**'STRING'**, **'FILEPATH'**, **'INTEGER'**, **'FLOAT'**]*) – Variable Type, The kind of variable type to add (optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.project.variable_move(*, direction='UP')`

Move the active variable up or down in the list of variables

**Parameters:**

**direction** (*Literal**[**'UP'**, **'DOWN'**]*) – Move Direction, Which direction to move the variable (optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

`bpy.ops.project.variable_remove()`

Remove the active variable from the current project

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]
