# change_log

# Change Log

Changes in Blender’s Python API between releases.

## 5.2 to 5.3

### bpy.types.AssetLibrary

#### Added

- [`bpy.types.AssetLibrary.user_library`](bpy.types.AssetLibrary.html#bpy.types.AssetLibrary.user_library)

### bpy.types.AssetLibraryCollection

#### Added

- [`bpy.types.AssetLibraryCollection.active`](bpy.types.AssetLibraryCollection.html#bpy.types.AssetLibraryCollection.active)

#### Function Arguments

- [`bpy.types.AssetLibraryCollection.new`](bpy.types.AssetLibraryCollection.html#bpy.types.AssetLibraryCollection.new) (name, directory, remote_url, extension_id), *was (name, directory)*

### bpy.types.BatchRenameAction

#### Added

- `bpy.types.BatchRenameAction.name`

### bpy.types.BlendData

#### Added

- [`bpy.types.BlendData.project`](bpy.types.BlendData.html#bpy.types.BlendData.project)

### bpy.types.BlendFileColorspace

#### Added

- [`bpy.types.BlendFileColorspace.is_failed_opencolorio_config`](bpy.types.BlendFileColorspace.html#bpy.types.BlendFileColorspace.is_failed_opencolorio_config)
- [`bpy.types.BlendFileColorspace.ocio_config_path`](bpy.types.BlendFileColorspace.html#bpy.types.BlendFileColorspace.ocio_config_path)
- [`bpy.types.BlendFileColorspace.ocio_config_source`](bpy.types.BlendFileColorspace.html#bpy.types.BlendFileColorspace.ocio_config_source)

### bpy.types.Brush

#### Added

- [`bpy.types.Brush.curve_auto_smooth`](bpy.types.Brush.html#bpy.types.Brush.curve_auto_smooth)
- [`bpy.types.Brush.curve_hardness`](bpy.types.Brush.html#bpy.types.Brush.curve_hardness)
- [`bpy.types.Brush.curve_spacing`](bpy.types.Brush.html#bpy.types.Brush.curve_spacing)
- [`bpy.types.Brush.use_unified_color`](bpy.types.Brush.html#bpy.types.Brush.use_unified_color)
- [`bpy.types.Brush.use_unified_size`](bpy.types.Brush.html#bpy.types.Brush.use_unified_size)

#### Renamed

- **use_inverse_smooth_pressure** -> [`bpy.types.Brush.use_smooth_pressure`](bpy.types.Brush.html#bpy.types.Brush.use_smooth_pressure)
- **use_inverse_smooth_pressure** -> [`bpy.types.Brush.use_unified_input_samples`](bpy.types.Brush.html#bpy.types.Brush.use_unified_input_samples)
- **use_inverse_smooth_pressure** -> [`bpy.types.Brush.use_unified_strength`](bpy.types.Brush.html#bpy.types.Brush.use_unified_strength)
- **use_inverse_smooth_pressure** -> [`bpy.types.Brush.use_unified_weight`](bpy.types.Brush.html#bpy.types.Brush.use_unified_weight)

### bpy.types.BrushCapabilitiesSculpt

#### Added

- [`bpy.types.BrushCapabilitiesSculpt.has_tip_roundness`](bpy.types.BrushCapabilitiesSculpt.html#bpy.types.BrushCapabilitiesSculpt.has_tip_roundness)

### bpy.types.BrushGpencilSettings

#### Added

- [`bpy.types.BrushGpencilSettings.use_cyclic_stroke`](bpy.types.BrushGpencilSettings.html#bpy.types.BrushGpencilSettings.use_cyclic_stroke)

### bpy.types.CYCLES

#### Added

- `bpy.types.CYCLES.view_pause`
- `bpy.types.CYCLES.view_resume`

### bpy.types.Collection

#### Added

- [`bpy.types.Collection.importer`](bpy.types.Collection.html#bpy.types.Collection.importer)

### bpy.types.CollectionChild

#### Added

- [`bpy.types.CollectionChild.sort_index`](bpy.types.CollectionChild.html#bpy.types.CollectionChild.sort_index)

### bpy.types.CollectionImport

#### Added

- [`bpy.types.CollectionImport.archive_library`](bpy.types.CollectionImport.html#bpy.types.CollectionImport.archive_library)
- [`bpy.types.CollectionImport.filepath`](bpy.types.CollectionImport.html#bpy.types.CollectionImport.filepath)

### bpy.types.CollectionObject

#### Added

- [`bpy.types.CollectionObject.parented_sort_index`](bpy.types.CollectionObject.html#bpy.types.CollectionObject.parented_sort_index)
- [`bpy.types.CollectionObject.sort_index`](bpy.types.CollectionObject.html#bpy.types.CollectionObject.sort_index)

### bpy.types.ColorManagedInputColorspaceSettings

#### Added

- [`bpy.types.ColorManagedInputColorspaceSettings.interop_id`](bpy.types.ColorManagedInputColorspaceSettings.html#bpy.types.ColorManagedInputColorspaceSettings.interop_id)

### bpy.types.ColorManagedSequencerColorspaceSettings

#### Added

- [`bpy.types.ColorManagedSequencerColorspaceSettings.interop_id`](bpy.types.ColorManagedSequencerColorspaceSettings.html#bpy.types.ColorManagedSequencerColorspaceSettings.interop_id)

### bpy.types.CompositorNodeConvertColorSpace

#### Added

- [`bpy.types.CompositorNodeConvertColorSpace.from_interop_id`](bpy.types.CompositorNodeConvertColorSpace.html#bpy.types.CompositorNodeConvertColorSpace.from_interop_id)
- [`bpy.types.CompositorNodeConvertColorSpace.to_interop_id`](bpy.types.CompositorNodeConvertColorSpace.html#bpy.types.CompositorNodeConvertColorSpace.to_interop_id)

### bpy.types.CompositorNodeTree

#### Added

- [`bpy.types.CompositorNodeTree.allow_usage_in_scene_compositor_effect`](bpy.types.CompositorNodeTree.html#bpy.types.CompositorNodeTree.allow_usage_in_scene_compositor_effect)

### bpy.types.CompositorStrip

#### Added

- [`bpy.types.CompositorStrip.properties`](bpy.types.CompositorStrip.html#bpy.types.CompositorStrip.properties)

### bpy.types.CyclesCurveRenderSettings

#### Added

- `bpy.types.CyclesCurveRenderSettings.name`

### bpy.types.CyclesCustomCameraSettings

#### Added

- `bpy.types.CyclesCustomCameraSettings.name`

### bpy.types.CyclesLightSettings

#### Added

- `bpy.types.CyclesLightSettings.name`

### bpy.types.CyclesMaterialSettings

#### Added

- `bpy.types.CyclesMaterialSettings.name`

### bpy.types.CyclesMeshSettings

#### Added

- `bpy.types.CyclesMeshSettings.name`

### bpy.types.CyclesObjectSettings

#### Added

- `bpy.types.CyclesObjectSettings.name`

### bpy.types.CyclesPreferences

#### Added

- `bpy.types.CyclesPreferences.has_dlss_gpu_devices`

### bpy.types.CyclesRenderLayerSettings

#### Added

- `bpy.types.CyclesRenderLayerSettings.denoising_store_motion_passes`
- `bpy.types.CyclesRenderLayerSettings.name`

### bpy.types.CyclesRenderSettings

#### Added

- `bpy.types.CyclesRenderSettings.name`
- `bpy.types.CyclesRenderSettings.preview_denoising_upscale_quality`

### bpy.types.CyclesView3DShadingSettings

#### Added

- `bpy.types.CyclesView3DShadingSettings.name`

### bpy.types.CyclesVisibilitySettings

#### Added

- `bpy.types.CyclesVisibilitySettings.name`

### bpy.types.CyclesWorldSettings

#### Added

- `bpy.types.CyclesWorldSettings.name`

### bpy.types.FileHandler

#### Added

- [`bpy.types.FileHandler.label_with_extensions`](bpy.types.FileHandler.html#bpy.types.FileHandler.label_with_extensions)

### bpy.types.GLTF2_filter_action

#### Added

- `bpy.types.GLTF2_filter_action.name`

### bpy.types.ID

#### Added

- [`bpy.types.ID.deep_hash`](bpy.types.ID.html#bpy.types.ID.deep_hash)

### bpy.types.MaterialGPencilStyle

#### Added

- [`bpy.types.MaterialGPencilStyle.gradient`](bpy.types.MaterialGPencilStyle.html#bpy.types.MaterialGPencilStyle.gradient)

### bpy.types.NodeSetting

#### Added

- `bpy.types.NodeSetting.name`

### bpy.types.NodeTreeInterface

#### Added

- [`bpy.types.NodeTreeInterface.root_panel`](bpy.types.NodeTreeInterface.html#bpy.types.NodeTreeInterface.root_panel)

### bpy.types.NodesModifier

#### Removed

- **panels**

### bpy.types.Object

#### Added

- [`bpy.types.Object.convert_rotation_mode`](bpy.types.Object.html#bpy.types.Object.convert_rotation_mode)

### bpy.types.ObjectConstraints

#### Function Arguments

- [`bpy.types.ObjectConstraints.new`](bpy.types.ObjectConstraints.html#bpy.types.ObjectConstraints.new) (type, name), *was (type)*

### bpy.types.Paint

#### Added

- [`bpy.types.Paint.show_auto_smooth_curve`](bpy.types.Paint.html#bpy.types.Paint.show_auto_smooth_curve)
- [`bpy.types.Paint.show_hardness_curve`](bpy.types.Paint.html#bpy.types.Paint.show_hardness_curve)
- [`bpy.types.Paint.show_spacing_curve`](bpy.types.Paint.html#bpy.types.Paint.show_spacing_curve)

### bpy.types.PointCloud

#### Added

- [`bpy.types.PointCloud.type`](bpy.types.PointCloud.html#bpy.types.PointCloud.type)

### bpy.types.PoseBone

#### Added

- [`bpy.types.PoseBone.convert_rotation_mode`](bpy.types.PoseBone.html#bpy.types.PoseBone.convert_rotation_mode)

### bpy.types.PoseBoneConstraints

#### Function Arguments

- [`bpy.types.PoseBoneConstraints.new`](bpy.types.PoseBoneConstraints.html#bpy.types.PoseBoneConstraints.new) (type, name), *was (type)*

### bpy.types.Preferences

#### Added

- [`bpy.types.Preferences.use_project_auto_save`](bpy.types.Preferences.html#bpy.types.Preferences.use_project_auto_save)
- [`bpy.types.Preferences.use_project_remember`](bpy.types.Preferences.html#bpy.types.Preferences.use_project_remember)

### bpy.types.PreferencesEdit

#### Added

- [`bpy.types.PreferencesEdit.clamp_strips_by_default`](bpy.types.PreferencesEdit.html#bpy.types.PreferencesEdit.clamp_strips_by_default)
- [`bpy.types.PreferencesEdit.default_strip_length`](bpy.types.PreferencesEdit.html#bpy.types.PreferencesEdit.default_strip_length)

### bpy.types.PreferencesExperimental

#### Removed

- **use_sculpt_texture_paint**

#### Renamed

- **use_collection_importer** -> [`bpy.types.PreferencesExperimental.use_3d_texture_paint`](bpy.types.PreferencesExperimental.html#bpy.types.PreferencesExperimental.use_3d_texture_paint)
- **use_collection_importer** -> [`bpy.types.PreferencesExperimental.use_video_decoding_debug`](bpy.types.PreferencesExperimental.html#bpy.types.PreferencesExperimental.use_video_decoding_debug)

### bpy.types.PreferencesSystem

#### Added

- [`bpy.types.PreferencesSystem.use_hardware_video_decoding`](bpy.types.PreferencesSystem.html#bpy.types.PreferencesSystem.use_hardware_video_decoding)
- [`bpy.types.PreferencesSystem.use_rt_shadows`](bpy.types.PreferencesSystem.html#bpy.types.PreferencesSystem.use_rt_shadows)
- [`bpy.types.PreferencesSystem.video_decoding_device`](bpy.types.PreferencesSystem.html#bpy.types.PreferencesSystem.video_decoding_device)

#### Renamed

- **geometry_nodes_stack_limit** -> [`bpy.types.PreferencesSystem.nodes_stack_limit`](bpy.types.PreferencesSystem.html#bpy.types.PreferencesSystem.nodes_stack_limit)

### bpy.types.Region

#### Added

- [`bpy.types.Region.search_filter`](bpy.types.Region.html#bpy.types.Region.search_filter)

### bpy.types.RegionView3D

#### Added

- [`bpy.types.RegionView3D.pause_render`](bpy.types.RegionView3D.html#bpy.types.RegionView3D.pause_render)
- [`bpy.types.RegionView3D.support_pause_render`](bpy.types.RegionView3D.html#bpy.types.RegionView3D.support_pause_render)
- [`bpy.types.RegionView3D.use_view_flip_x`](bpy.types.RegionView3D.html#bpy.types.RegionView3D.use_view_flip_x)
- [`bpy.types.RegionView3D.view_camera_roll`](bpy.types.RegionView3D.html#bpy.types.RegionView3D.view_camera_roll)

### bpy.types.RenderEngine

#### Added

- [`bpy.types.RenderEngine.bl_write_viewport_depth`](bpy.types.RenderEngine.html#bpy.types.RenderEngine.bl_write_viewport_depth)
- [`bpy.types.RenderEngine.view_pause`](bpy.types.RenderEngine.html#bpy.types.RenderEngine.view_pause)
- [`bpy.types.RenderEngine.view_resume`](bpy.types.RenderEngine.html#bpy.types.RenderEngine.view_resume)

### bpy.types.RenderSettings

#### Added

- [`bpy.types.RenderSettings.use_compositor_frames_cache`](bpy.types.RenderSettings.html#bpy.types.RenderSettings.use_compositor_frames_cache)

### bpy.types.Scene

#### Added

- [`bpy.types.Scene.compositor_effects`](bpy.types.Scene.html#bpy.types.Scene.compositor_effects)
- [`bpy.types.Scene.wrap_timeline_navigation`](bpy.types.Scene.html#bpy.types.Scene.wrap_timeline_navigation)

### bpy.types.SceneEEVEE

#### Added

- [`bpy.types.SceneEEVEE.time_limit`](bpy.types.SceneEEVEE.html#bpy.types.SceneEEVEE.time_limit)

### bpy.types.SequencerTimelineOverlay

#### Added

- [`bpy.types.SequencerTimelineOverlay.show_thumbnails`](bpy.types.SequencerTimelineOverlay.html#bpy.types.SequencerTimelineOverlay.show_thumbnails)

### bpy.types.SequencerToolSettings

#### Added

- [`bpy.types.SequencerToolSettings.ripple_all_channels`](bpy.types.SequencerToolSettings.html#bpy.types.SequencerToolSettings.ripple_all_channels)
- [`bpy.types.SequencerToolSettings.ripple_clear_ranges`](bpy.types.SequencerToolSettings.html#bpy.types.SequencerToolSettings.ripple_clear_ranges)
- [`bpy.types.SequencerToolSettings.ripple_insert`](bpy.types.SequencerToolSettings.html#bpy.types.SequencerToolSettings.ripple_insert)
- [`bpy.types.SequencerToolSettings.ripple_markers`](bpy.types.SequencerToolSettings.html#bpy.types.SequencerToolSettings.ripple_markers)

### bpy.types.SpaceDopeSheetEditor

#### Added

- [`bpy.types.SpaceDopeSheetEditor.cache_compositor`](bpy.types.SpaceDopeSheetEditor.html#bpy.types.SpaceDopeSheetEditor.cache_compositor)

### bpy.types.SpaceNodeOverlay

#### Added

- [`bpy.types.SpaceNodeOverlay.show_text_info`](bpy.types.SpaceNodeOverlay.html#bpy.types.SpaceNodeOverlay.show_text_info)

### bpy.types.SpaceOutliner

#### Added

- [`bpy.types.SpaceOutliner.expand_on_focus`](bpy.types.SpaceOutliner.html#bpy.types.SpaceOutliner.expand_on_focus)
- [`bpy.types.SpaceOutliner.show_users_column`](bpy.types.SpaceOutliner.html#bpy.types.SpaceOutliner.show_users_column)
- [`bpy.types.SpaceOutliner.sort_method`](bpy.types.SpaceOutliner.html#bpy.types.SpaceOutliner.sort_method)

#### Renamed

- **use_sort_alpha** -> [`bpy.types.SpaceOutliner.use_filter_bone_collections`](bpy.types.SpaceOutliner.html#bpy.types.SpaceOutliner.use_filter_bone_collections)
- **use_sort_alpha** -> [`bpy.types.SpaceOutliner.use_filter_grease_pencil_effects`](bpy.types.SpaceOutliner.html#bpy.types.SpaceOutliner.use_filter_grease_pencil_effects)
- **use_sort_alpha** -> [`bpy.types.SpaceOutliner.use_filter_object_animation`](bpy.types.SpaceOutliner.html#bpy.types.SpaceOutliner.use_filter_object_animation)
- **use_sort_alpha** -> [`bpy.types.SpaceOutliner.use_filter_object_constraints`](bpy.types.SpaceOutliner.html#bpy.types.SpaceOutliner.use_filter_object_constraints)
- **use_sort_alpha** -> [`bpy.types.SpaceOutliner.use_filter_object_data`](bpy.types.SpaceOutliner.html#bpy.types.SpaceOutliner.use_filter_object_data)
- **use_sort_alpha** -> [`bpy.types.SpaceOutliner.use_filter_object_materials`](bpy.types.SpaceOutliner.html#bpy.types.SpaceOutliner.use_filter_object_materials)
- **use_sort_alpha** -> [`bpy.types.SpaceOutliner.use_filter_object_modifiers`](bpy.types.SpaceOutliner.html#bpy.types.SpaceOutliner.use_filter_object_modifiers)
- **use_sort_alpha** -> [`bpy.types.SpaceOutliner.use_filter_object_shape_keys`](bpy.types.SpaceOutliner.html#bpy.types.SpaceOutliner.use_filter_object_shape_keys)
- **use_sort_alpha** -> [`bpy.types.SpaceOutliner.use_filter_object_vertex_groups`](bpy.types.SpaceOutliner.html#bpy.types.SpaceOutliner.use_filter_object_vertex_groups)
- **use_sort_alpha** -> [`bpy.types.SpaceOutliner.use_filter_pose_bones`](bpy.types.SpaceOutliner.html#bpy.types.SpaceOutliner.use_filter_pose_bones)

### bpy.types.SpaceProperties

#### Added

- [`bpy.types.SpaceProperties.show_properties_compositor`](bpy.types.SpaceProperties.html#bpy.types.SpaceProperties.show_properties_compositor)

### bpy.types.ThemeFileBrowser

#### Removed

- **selected_file**

### bpy.types.ThemeSpaceGeneric

#### Removed

- **header_text**
- **header_text_hi**
- **title**

### bpy.types.ThemeSpaceGradient

#### Removed

- **header_text**
- **header_text_hi**
- **title**

### bpy.types.ToolSettings

#### Added

- [`bpy.types.ToolSettings.use_transform_data_pivot`](bpy.types.ToolSettings.html#bpy.types.ToolSettings.use_transform_data_pivot)

### bpy.types.UILayout

#### Added

- [`bpy.types.UILayout.label_markdown`](bpy.types.UILayout.html#bpy.types.UILayout.label_markdown)
- [`bpy.types.UILayout.label_multiline`](bpy.types.UILayout.html#bpy.types.UILayout.label_multiline)
- [`bpy.types.UILayout.property_split_factor`](bpy.types.UILayout.html#bpy.types.UILayout.property_split_factor)
- [`bpy.types.UILayout.template_compositor_strip_inputs`](bpy.types.UILayout.html#bpy.types.UILayout.template_compositor_strip_inputs)
- [`bpy.types.UILayout.template_filepath`](bpy.types.UILayout.html#bpy.types.UILayout.template_filepath)
- [`bpy.types.UILayout.template_project_asset_libraries_tree`](bpy.types.UILayout.html#bpy.types.UILayout.template_project_asset_libraries_tree)
- [`bpy.types.UILayout.template_project_splash`](bpy.types.UILayout.html#bpy.types.UILayout.template_project_splash)
- [`bpy.types.UILayout.template_recent_projects`](bpy.types.UILayout.html#bpy.types.UILayout.template_recent_projects)
- [`bpy.types.UILayout.template_scene_compositor_effects`](bpy.types.UILayout.html#bpy.types.UILayout.template_scene_compositor_effects)

#### Function Arguments

- [`bpy.types.UILayout.template_recent_files`](bpy.types.UILayout.html#bpy.types.UILayout.template_recent_files) (rows, filter, project_ratio), *was (rows)*
- [`bpy.types.UILayout.textbox`](bpy.types.UILayout.html#bpy.types.UILayout.textbox) (data, property, text, text_ctxt, translate, initial_visible_lines, placeholder), *was (data, property, initial_visible_lines, placeholder, text_ctxt, translate)*
- [`bpy.types.UILayout.textbox_with_state`](bpy.types.UILayout.html#bpy.types.UILayout.textbox_with_state) (data, property, text, text_ctxt, translate, textbox_state, placeholder), *was (data, property, textbox_state, placeholder, text_ctxt, translate)*

### bpy.types.UserAssetLibrary

#### Added

- [`bpy.types.UserAssetLibrary.is_available`](bpy.types.UserAssetLibrary.html#bpy.types.UserAssetLibrary.is_available)
- [`bpy.types.UserAssetLibrary.is_project_defined`](bpy.types.UserAssetLibrary.html#bpy.types.UserAssetLibrary.is_project_defined)
- [`bpy.types.UserAssetLibrary.use_auth_token`](bpy.types.UserAssetLibrary.html#bpy.types.UserAssetLibrary.use_auth_token)

#### Renamed

- **path** -> [`bpy.types.UserAssetLibrary.auth_token`](bpy.types.UserAssetLibrary.html#bpy.types.UserAssetLibrary.auth_token)
- **path** -> [`bpy.types.UserAssetLibrary.extension_id`](bpy.types.UserAssetLibrary.html#bpy.types.UserAssetLibrary.extension_id)
- **path** -> [`bpy.types.UserAssetLibrary.invalid_uuid`](bpy.types.UserAssetLibrary.html#bpy.types.UserAssetLibrary.invalid_uuid)
- **path** -> [`bpy.types.UserAssetLibrary.uuid`](bpy.types.UserAssetLibrary.html#bpy.types.UserAssetLibrary.uuid)

### bpy.types.UserExtensionRepo

#### Added

- [`bpy.types.UserExtensionRepo.show_expanded`](bpy.types.UserExtensionRepo.html#bpy.types.UserExtensionRepo.show_expanded)
- [`bpy.types.UserExtensionRepo.use_access_token_for_asset_libraries`](bpy.types.UserExtensionRepo.html#bpy.types.UserExtensionRepo.use_access_token_for_asset_libraries)

### bpy.types.ViewLayerEEVEE

#### Added

- [`bpy.types.ViewLayerEEVEE.denoising_pass_use_albedo_roughness_weighting`](bpy.types.ViewLayerEEVEE.html#bpy.types.ViewLayerEEVEE.denoising_pass_use_albedo_roughness_weighting)
- [`bpy.types.ViewLayerEEVEE.denoising_store_passes`](bpy.types.ViewLayerEEVEE.html#bpy.types.ViewLayerEEVEE.denoising_store_passes)

### bpy.types.Window

#### Added

- [`bpy.types.Window.global_areas`](bpy.types.Window.html#bpy.types.Window.global_areas)

### bpy.types.WindowManager

#### Added

- [`bpy.types.WindowManager.try_activate_rna_button`](bpy.types.WindowManager.html#bpy.types.WindowManager.try_activate_rna_button)
- [`bpy.types.WindowManager.undo_stack`](bpy.types.WindowManager.html#bpy.types.WindowManager.undo_stack)

#### Function Arguments

- [`bpy.types.WindowManager.popover`](bpy.types.WindowManager.html#bpy.types.WindowManager.popover) (self, draw_func, ui_units_x, keymap, from_active_button, auto_keymap), *was (self, draw_func, ui_units_x, keymap, from_active_button)*
- [`bpy.types.WindowManager.popover_begin__internal`](bpy.types.WindowManager.html#bpy.types.WindowManager.popover_begin__internal) (ui_units_x, from_active_button, auto_keymap), *was (ui_units_x, from_active_button)*
