# bpy.ops.extensions

# Extensions Operators

`bpy.ops.extensions.package_asset_library_disable(*, pkg_id='', repo_index=-1)`

Disable this asset library in Preferences (keeps the entry for re-enabling later)

**Parameters:**
- **pkg_id** (*str*) – Package ID, (optional, never None)
- **repo_index** (*int*) – Repo Index, (in [-inf, inf], optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4032](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4032)

`bpy.ops.extensions.package_asset_library_enable(*, pkg_id='', repo_index=-1)`

Enable this asset library in Preferences

**Parameters:**
- **pkg_id** (*str*) – Package ID, (optional, never None)
- **repo_index** (*int*) – Repo Index, (in [-inf, inf], optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4010](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4010)

`bpy.ops.extensions.package_asset_library_show(*, pkg_id='', repo_index=-1)`

Show this asset library in Preferences

**Parameters:**
- **pkg_id** (*str*) – Package ID, (optional, never None)
- **repo_index** (*int*) – Repo Index, (in [-inf, inf], optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4049](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4049)

`bpy.ops.extensions.package_disable()`

Turn off this extension

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:3966](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L3966)

`bpy.ops.extensions.package_install(*, repo_directory='', repo_index=-1, pkg_id='', enable_on_install=True, url='', do_legacy_replace=False)`

Download and install the extension

**Parameters:**
- **repo_directory** (*str*) – Repo Directory, (optional, never None)
- **repo_index** (*int*) – Repo Index, (in [-inf, inf], optional)
- **pkg_id** (*str*) – Package ID, (optional, never None)
- **enable_on_install** (*bool*) – Enable on Install, Enable after installing (optional)
- **url** (*str*) – URL, (optional, never None)
- **do_legacy_replace** (*bool*) – Do Legacy Replace, (optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:1816](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L1816)

`bpy.ops.extensions.package_install_files(*, filter_glob='*.zip;*.py', directory='', files=(), filepath='', repo='', enable_on_install=True, target='', overwrite=True, url='')`

Install extensions from files into a locally managed repository

**Parameters:**
- **filter_glob** (*str*) – filter_glob, (optional, never None)
- **directory** (*str*) – Directory, (optional, never None)
- **files** (*Sequence**[**dict**[**str**, **Any**]**]*) – files, (optional, [`bpy.types.OperatorFileListElement`](bpy.types.OperatorFileListElement.html#bpy.types.OperatorFileListElement) properties)
- **filepath** (*str*) – filepath, (optional, never None)
- **repo** (*str*) – User Repository, The user repository to install extensions into (optional)
- **enable_on_install** (*bool*) – Enable on Install, Enable after installing (optional)
- **target** (*str*) – Legacy Target Path, Path to install legacy add-on packages to (optional)
- **overwrite** (*bool*) – Legacy Overwrite, Remove existing add-ons with the same ID (optional)
- **url** (*str*) – URL, (optional, never None)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:1816](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L1816)

`bpy.ops.extensions.package_install_marked(*, enable_on_install=True)`

Undocumented, consider [contributing](https://developer.blender.org/).

**Parameters:**

**enable_on_install** (*bool*) – Enable on Install, Enable after installing (optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:1816](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L1816)

`bpy.ops.extensions.package_mark_clear(*, pkg_id='', repo_index=-1)`

Undocumented, consider [contributing](https://developer.blender.org/).

**Parameters:**
- **pkg_id** (*str*) – Package ID, (optional, never None)
- **repo_index** (*int*) – Repo Index, (in [-inf, inf], optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4120](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4120)

`bpy.ops.extensions.package_mark_clear_all()`

Undocumented, consider [contributing](https://developer.blender.org/).

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4167](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4167)

`bpy.ops.extensions.package_mark_set(*, pkg_id='', repo_index=-1)`

Undocumented, consider [contributing](https://developer.blender.org/).

**Parameters:**
- **pkg_id** (*str*) – Package ID, (optional, never None)
- **repo_index** (*int*) – Repo Index, (in [-inf, inf], optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4106](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4106)

`bpy.ops.extensions.package_mark_set_all()`

Undocumented, consider [contributing](https://developer.blender.org/).

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4131](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4131)

`bpy.ops.extensions.package_obsolete_marked()`

Zeroes package versions, useful for development - to test upgrading

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4224](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4224)

`bpy.ops.extensions.package_show_clear(*, pkg_id='', repo_index=-1)`

Undocumented, consider [contributing](https://developer.blender.org/).

**Parameters:**
- **pkg_id** (*str*) – Package ID, (optional, never None)
- **repo_index** (*int*) – Repo Index, (in [-inf, inf], optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4193](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4193)

`bpy.ops.extensions.package_show_set(*, pkg_id='', repo_index=-1)`

Undocumented, consider [contributing](https://developer.blender.org/).

**Parameters:**
- **pkg_id** (*str*) – Package ID, (optional, never None)
- **repo_index** (*int*) – Repo Index, (in [-inf, inf], optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4179](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4179)

`bpy.ops.extensions.package_show_settings(*, pkg_id='', repo_index=-1)`

Undocumented, consider [contributing](https://developer.blender.org/).

**Parameters:**
- **pkg_id** (*str*) – Package ID, (optional, never None)
- **repo_index** (*int*) – Repo Index, (in [-inf, inf], optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4207](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4207)

`bpy.ops.extensions.package_theme_disable(*, pkg_id='', repo_index=-1)`

Reset to the default theme if this theme is active

**Parameters:**
- **pkg_id** (*str*) – Package ID, (optional, never None)
- **repo_index** (*int*) – Repo Index, (in [-inf, inf], optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:3994](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L3994)

`bpy.ops.extensions.package_theme_enable(*, pkg_id='', repo_index=-1)`

Turn on this theme

**Parameters:**
- **pkg_id** (*str*) – Package ID, (optional, never None)
- **repo_index** (*int*) – Repo Index, (in [-inf, inf], optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:3980](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L3980)

`bpy.ops.extensions.package_uninstall(*, repo_directory='', repo_index=-1, pkg_id='')`

Disable and uninstall the extension

**Parameters:**
- **repo_directory** (*str*) – Repo Directory, (optional, never None)
- **repo_index** (*int*) – Repo Index, (in [-inf, inf], optional)
- **pkg_id** (*str*) – Package ID, (optional, never None)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:1816](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L1816)

`bpy.ops.extensions.package_uninstall_marked()`

Undocumented, consider [contributing](https://developer.blender.org/).

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:1816](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L1816)

`bpy.ops.extensions.package_uninstall_system()`

Undocumented, consider [contributing](https://developer.blender.org/).

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:3957](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L3957)

`bpy.ops.extensions.package_upgrade_all(*, use_active_only=False)`

Upgrade installed extensions to their latest version from remote repositories

**Parameters:**

**use_active_only** (*bool*) – Active Only, Only upgrade the active repository (optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:1816](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L1816)

`bpy.ops.extensions.repo_enable_from_drop(*, repo_index=-1)`

Undocumented, consider [contributing](https://developer.blender.org/).

**Parameters:**

**repo_index** (*int*) – Repo Index, (in [-inf, inf], optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:2156](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L2156)

`bpy.ops.extensions.repo_lock_all()`

Lock repositories - to test locking

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4293](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4293)

`bpy.ops.extensions.repo_refresh_all(*, use_active_only=False)`

Refresh extension & legacy add-ons, reloading modules & meta-data (similar to restarting)

**Parameters:**

**use_active_only** (*bool*) – Active Only, Only refresh the active repository (optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:2060](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L2060)

`bpy.ops.extensions.repo_sync(*, repo_directory='', repo_index=-1)`

Undocumented, consider [contributing](https://developer.blender.org/).

**Parameters:**
- **repo_directory** (*str*) – Repo Directory, (optional, never None)
- **repo_index** (*int*) – Repo Index, (in [-inf, inf], optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:1816](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L1816)

`bpy.ops.extensions.repo_sync_all(*, use_active_only=False)`

Refresh the list of extensions for all the remote repositories

**Parameters:**

**use_active_only** (*bool*) – Active Only, Only sync the active repository (optional)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:1816](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L1816)

`bpy.ops.extensions.repo_unlock()`

Remove the repository file-system lock

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:2243](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L2243)

`bpy.ops.extensions.repo_unlock_all()`

Unlock repositories - to test unlocking

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4319](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4319)

`bpy.ops.extensions.status_clear()`

Undocumented, consider [contributing](https://developer.blender.org/).

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4092](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4092)

`bpy.ops.extensions.status_clear_errors()`

Undocumented, consider [contributing](https://developer.blender.org/).

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4081](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4081)

`bpy.ops.extensions.userpref_allow_online()`

Allow Blender to access the internet. Add-ons that follow this setting will only connect to the internet if enabled. However, Blender cannot prevent third-party add-ons from violating this rule.

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4507](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4507)

`bpy.ops.extensions.userpref_allow_online_popup()`

Allow Blender to access the internet. Add-ons that follow this setting will only connect to the internet if enabled. However, Blender cannot prevent third-party add-ons from violating this rule.

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4522](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4522)

`bpy.ops.extensions.userpref_show_for_update()`

Open extensions preferences

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4384](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4384)

`bpy.ops.extensions.userpref_show_online()`

Show system preferences “Network” panel to allow online access

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4486](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4486)

`bpy.ops.extensions.userpref_show_package(*, extension_id='')`

Show this extension in Preferences

**Parameters:**

**extension_id** (*str*) – Extension ID, The extension to show, formatted as “{repo_module}.{pkg_id}” (optional, never None)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4420](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4420)

`bpy.ops.extensions.userpref_tags_set(*, value=False, data_path='')`

Set the value of all tags

**Parameters:**
- **value** (*bool*) – Value, Enable or disable all tags (optional)
- **data_path** (*str*) – Data Path, (optional, never None)

**Returns:**

Result of the operator call.

**Return type:**

set[Literal[[Operator Return Items](bpy_types_enum_items/operator_return_items.html#rna-enum-operator-return-items)]]

**File:**

[addons_core/bl_pkg/bl_extension_ops.py:4353](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/bl_pkg/bl_extension_ops.py#L4353)
