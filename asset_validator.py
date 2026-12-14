bl_info = {
    "name": "Asset Validator",
    "author": "tristapyat",
    "version": (1, 7, 0),
    "blender": (4, 2, 0),
    "location": "View3D > Sidebar > Asset Tools",
    "description": "Validates and fixes selected meshes before export",
    "category": "3D View",
}


import bpy
import os


validation_results = []
problem_object_names = []


TRANSLATIONS = {
    "EN": {
        "language": "Language",
        "name_prefix":"Required Prefix",
        "check_name_prefix": "Check Name Prefix",
        "export_folder": "Export Folder",
        "export_selected_fbx": "Export Selected FBX",
        "export_description": "Export each selected mesh as a separate FBX file",
        "export_folder_missing": "Choose an export folder",
        "export_complete": "FBX files exported",
        "validate_selected": "Validate Selected",
        "select_problem_objects": "Select Problem Objects",
        "apply_transforms": "Apply Rotation and Scale",
        "fix_names": "Fix Names",
        "validation_results": "Validation Results:",
        "validation_not_run": "Validation has not been run yet",

        "validate_description":
            "Validates selected meshes before export",
        "select_description":
            "Selects objects that failed the last validation",
        "apply_description":
            "Applies Rotation and Scale to selected meshes",
        "fix_description":
            "Adds the required prefix and replaces spaces with underscores",

        "name_prefix_problem":
            'name does not start with "{prefix}"',
        "space_problem":
            "name contains spaces",
        "scale_problem":
            "Scale is not applied",
        "rotation_problem":
            "Rotation is not applied",
        "uv_problem":
            "missing UV map",

        "validation_header":
            "=== ASSET VALIDATION ===",
        "problems_found":
            "problems found",
        "problems":
            "problems",
        "ready_for_export":
            "ready for export",
        "no_mesh_selected":
            "No mesh objects selected",
        "summary_header":
            "=== SUMMARY ===",
        "meshes_checked":
            "Meshes checked",
        "meshes_with_problems":
            "Meshes with problems",
        "all_ready":
            "All meshes are ready for export",

        "object_mode_required":
            "Switch to Object Mode",
        "run_validation_first":
            "Run validation first",
        "no_problem_objects":
            "No problem objects found",
        "problem_objects_selected":
            "Problem objects selected",
        "transforms_applied":
            "Transforms applied",
        "names_valid":
            "Names already follow the rules",
        "names_fixed":
            "Names fixed",
    },

    "RU": {
        "language": "Язык",
        "name_prefix": "Обязательный префикс",
        "check_name_prefix": "Проверять префикс имени",
        "export_folder": "Папка экспорта",
        "export_selected_fbx": "Экспортировать выбранные FBX",
        "export_description": "Экспортировать каждый выбранный меш в отдельный FBX-файл",
        "export_folder_missing": "Выберите папку экспорта",
        "export_complete": "Экспортировано FBX-файлов",
        "validate_selected": "Проверить выделенные",
        "select_problem_objects": "Выделить проблемные",
        "apply_transforms": "Применить Rotation и Scale",
        "fix_names": "Исправить имена",
        "validation_results": "Результат проверки:",
        "validation_not_run": "Проверка ещё не запускалась",

        "validate_description":
            "Проверяет выделенные меши перед экспортом",
        "select_description":
            "Выделяет объекты с ошибками последней проверки",
        "apply_description":
            "Применяет Rotation и Scale к выделенным мешам",
        "fix_description":
            "Добавляет обязательный префикс и заменяет пробелы на подчёркивания",

        "name_prefix_problem":
            'имя не начинается с "{prefix}"',
        "space_problem":
            "в имени есть пробел",
        "scale_problem":
            "Scale не применён",
        "rotation_problem":
            "Rotation не применён",
        "uv_problem":
            "нет UV-развёртки",

        "validation_header":
            "=== ПРОВЕРКА АССЕТОВ ===",
        "problems_found":
            "найдены проблемы",
        "problems":
            "проблемы",
        "ready_for_export":
            "готов к экспорту",
        "no_mesh_selected":
            "Не выбрано ни одного меша",
        "summary_header":
            "=== ИТОГ ===",
        "meshes_checked":
            "Проверено мешей",
        "meshes_with_problems":
            "Мешей с проблемами",
        "all_ready":
            "Все меши готовы к экспорту",

        "object_mode_required":
            "Перейдите в Object Mode",
        "run_validation_first":
            "Сначала запустите проверку",
        "no_problem_objects":
            "Проблемные объекты не найдены",
        "problem_objects_selected":
            "Выделено проблемных объектов",
        "transforms_applied":
            "Transforms применены",
        "names_valid":
            "Имена уже соответствуют правилам",
        "names_fixed":
            "Исправлено имён",
    },
}


def tr(context, key):
    language = "EN"
    prefix= "SM_"

    if context is not None and context.scene is not None:
        language = getattr(
            context.scene,
            "asset_validator_language",
            "EN"
        )
        prefix = getattr(context.scene, "asset_validator_name_prefix", "SM_").strip()

    return TRANSLATIONS[language][key].format(prefix=prefix)


def settings_changed(self, context):
    validation_results.clear()
    problem_object_names.clear()


def get_object_problems(obj, context):
    problems = []

    required_prefix = (
        context.scene.asset_validator_name_prefix.strip()
    )

    if (
        context.scene.asset_validator_check_name_prefix
        and required_prefix
        and not obj.name.startswith(required_prefix)
    ):
        problems.append("name_prefix_problem")

    if " " in obj.name:
        problems.append("space_problem")

    if any(abs(value - 1.0) > 0.0001 for value in obj.scale):
        problems.append("scale_problem")

    if any(abs(value) > 0.0001 for value in obj.rotation_euler):
        problems.append("rotation_problem")

    if len(obj.data.uv_layers) == 0:
        problems.append("uv_problem")

    return problems


class ASSET_OT_validate_selected(bpy.types.Operator):
    bl_idname = "asset.validate_selected"
    bl_label = "Validate Assets"

    @classmethod
    def description(cls, context, properties):
        return tr(context, "validate_description")

    def execute(self, context):
        checked_count = 0
        failed_count = 0

        validation_results.clear()
        problem_object_names.clear()

        print(f"\n{tr(context, 'validation_header')}")

        for obj in context.selected_objects:
            if obj.type != "MESH":
                continue

            checked_count += 1
            problems = get_object_problems(obj, context)

            if problems:
                failed_count += 1
                problem_object_names.append(obj.name)

                print(
                    f"\n{obj.name}: "
                    f"{tr(context, 'problems_found')}"
                )

                validation_results.append(
                    f"{obj.name}: {tr(context, 'problems')}"
                )

                for problem_key in problems:
                    problem_text = tr(context, problem_key)

                    print(f" - {problem_text}")
                    validation_results.append(
                        f" - {problem_text}"
                    )

            else:
                print(
                    f"\n{obj.name}: "
                    f"{tr(context, 'ready_for_export')}"
                )

                validation_results.append(
                    f"{obj.name}: "
                    f"{tr(context, 'ready_for_export')}"
                )

        if checked_count == 0:
            validation_results.append(
                tr(context, "no_mesh_selected")
            )

        print(f"\n{tr(context, 'summary_header')}")

        print(
            f"{tr(context, 'meshes_checked')}: "
            f"{checked_count}"
        )

        print(
            f"{tr(context, 'meshes_with_problems')}: "
            f"{failed_count}"
        )

        if checked_count == 0:
            self.report(
                {"WARNING"},
                tr(context, "no_mesh_selected")
            )

        elif failed_count == 0:
            self.report(
                {"INFO"},
                f"{tr(context, 'all_ready')}: "
                f"{checked_count}"
            )

        else:
            self.report(
                {"WARNING"},
                f"{tr(context, 'meshes_with_problems')}: "
                f"{failed_count}"
            )

        return {"FINISHED"}


class ASSET_OT_select_problem_objects(bpy.types.Operator):
    bl_idname = "asset.select_problem_objects"
    bl_label = "Select Problem Objects"

    @classmethod
    def description(cls, context, properties):
        return tr(context, "select_description")

    def execute(self, context):
        if context.mode != "OBJECT":
            self.report(
                {"WARNING"},
                tr(context, "object_mode_required")
            )
            return {"CANCELLED"}

        if not validation_results:
            self.report(
                {"INFO"},
                tr(context, "run_validation_first")
            )
            return {"CANCELLED"}

        if not problem_object_names:
            self.report(
                {"INFO"},
                tr(context, "no_problem_objects")
            )
            return {"CANCELLED"}

        bpy.ops.object.select_all(action="DESELECT")
        selected_count = 0

        for object_name in problem_object_names:
            obj = bpy.data.objects.get(object_name)

            if obj:
                obj.select_set(True)
                selected_count += 1

        if selected_count == 0:
            self.report(
                {"INFO"},
                tr(context, "no_problem_objects")
            )
            return {"CANCELLED"}

        self.report(
            {"INFO"},
            f"{tr(context, 'problem_objects_selected')}: "
            f"{selected_count}"
        )

        return {"FINISHED"}


class ASSET_OT_apply_transforms(bpy.types.Operator):
    bl_idname = "asset.apply_transforms"
    bl_label = "Apply Rotation and Scale"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def description(cls, context, properties):
        return tr(context, "apply_description")

    def execute(self, context):
        if context.mode != "OBJECT":
            self.report(
                {"WARNING"},
                tr(context, "object_mode_required")
            )
            return {"CANCELLED"}

        selected_meshes = []

        for obj in context.selected_objects:
            if obj.type == "MESH":
                selected_meshes.append(obj)

        if not selected_meshes:
            self.report(
                {"WARNING"},
                tr(context, "no_mesh_selected")
            )
            return {"CANCELLED"}

        bpy.ops.object.select_all(action="DESELECT")

        for obj in selected_meshes:
            obj.select_set(True)

        context.view_layer.objects.active = selected_meshes[0]

        bpy.ops.object.transform_apply(
            location=False,
            rotation=True,
            scale=True
        )

        bpy.ops.asset.validate_selected()

        self.report(
            {"INFO"},
            f"{tr(context, 'transforms_applied')}: "
            f"{len(selected_meshes)}"
        )

        return {"FINISHED"}


class ASSET_OT_fix_names(bpy.types.Operator):
    bl_idname = "asset.fix_names"
    bl_label = "Fix Names"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def description(cls, context, properties):
        return tr(context, "fix_description")

    def execute(self, context):
        if context.mode != "OBJECT":
            self.report(
                {"WARNING"},
                tr(context, "object_mode_required")
            )
            return {"CANCELLED"}

        selected_meshes = []

        for obj in context.selected_objects:
            if obj.type == "MESH":
                selected_meshes.append(obj)

        if not selected_meshes:
            self.report(
                {"WARNING"},
                tr(context, "no_mesh_selected")
            )
            return {"CANCELLED"}
        
        required_prefix = (
            context.scene.asset_validator_name_prefix.strip()
        )
        

        renamed_count = 0

        for obj in selected_meshes:
            old_name = obj.name
            new_name = old_name.replace(" ", "_")

            if (
                required_prefix
                and not new_name.startswith(required_prefix)
            ):
                new_name = f"{required_prefix}{new_name}"

            if new_name != old_name:
                obj.name = new_name
                renamed_count += 1

        bpy.ops.asset.validate_selected()

        if renamed_count == 0:
            self.report(
                {"INFO"},
                tr(context, "names_valid")
            )

        else:
            self.report(
                {"INFO"},
                f"{tr(context, 'names_fixed')}: "
                f"{renamed_count}"
            )

        return {"FINISHED"}

class ASSET_OT_export_fbx(bpy.types.Operator):
    bl_idname = "asset.export_fbx"
    bl_label = "Export Selected FBX"

    @classmethod
    def description(cls, context, properties):
        return tr(context, "export_description")

    def execute(self, context):
        if context.mode != "OBJECT":
            self.report(
                {"WARNING"},
                tr(context, "object_mode_required")
            )
            return {"CANCELLED"}
        selected_meshes = [
            obj
            for obj in context.selected_objects
            if obj.type == "MESH"
        ]
        if not selected_meshes:
            self.report(
                {"WARNING"},
                tr(context, "no_mesh_selected")
            )
            return {"CANCELLED"}
        export_path = (
            context.scene.asset_validator_export_path.strip()
        )

        if not export_path:
            self.report(
                {"WARNING"},
                tr(context, "export_folder_missing")
            )
            return {"CANCELLED"}

        export_directory = bpy.path.abspath(export_path)
        
        os.makedirs(
            export_directory,
            exist_ok=True
        )
        original_selected = list(context.selected_objects)
        original_active = context.view_layer.objects.active
        
        exported_count = 0

        for obj in selected_meshes:
            bpy.ops.object.select_all(action="DESELECT")
            obj.select_set(True)
            context.view_layer.objects.active = obj
            file_name = (
                f"{bpy.path.clean_name(obj.name)}.fbx"
            )

            file_path = os.path.join(
                export_directory,
                file_name
            )
            
            bpy.ops.export_scene.fbx(
                    filepath=file_path,
                    use_selection=True,
                    object_types={"MESH"},
                    use_mesh_modifiers=True,
                    mesh_smooth_type="FACE",
                    apply_unit_scale=True,
                    bake_anim=False,
                    axis_forward="-Y",
                    axis_up="Z",
                )

            exported_count += 1
        
        bpy.ops.object.select_all(action="DESELECT")

        for selected_obj in original_selected:
            selected_obj.select_set(True)

        if original_active is not None:
            context.view_layer.objects.active = original_active
            
        self.report(
            {"INFO"},
            f"{tr(context, 'export_complete')}: {exported_count}"
        )

        return {"FINISHED"}
    
class ASSET_PT_validator_panel(bpy.types.Panel):
    bl_label = "Asset Validator"
    bl_idname = "ASSET_PT_validator_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Asset Tools"

    def draw(self, context):
        layout = self.layout

        layout.prop(
            context.scene,
            "asset_validator_language",
            text=tr(context, "language")
        )
        layout.prop(context.scene, "asset_validator_name_prefix", text=tr(context, "name_prefix"))
        layout.prop(
            context.scene,
            "asset_validator_check_name_prefix",
            text=tr(context, "check_name_prefix")
        )

        layout.separator()

        layout.operator(
            "asset.validate_selected",
            text=tr(context, "validate_selected"),
            icon="CHECKMARK"
        )

        layout.operator(
            "asset.select_problem_objects",
            text=tr(context, "select_problem_objects")
        )

        layout.operator(
            "asset.apply_transforms",
            text=tr(context, "apply_transforms")
        )

        layout.operator(
            "asset.fix_names",
            text=tr(context, "fix_names")
        )

        layout.separator()

        layout.label(
            text=tr(context, "validation_results")
        )

        if validation_results:
            for line in validation_results:
                layout.label(text=line)

        else:
            layout.label(
                text=tr(context, "validation_not_run")
            )
            
        layout.separator()

        layout.prop(
            context.scene,
            "asset_validator_export_path",
            text=tr(context, "export_folder")
        )
        layout.operator(
            "asset.export_fbx",
            text=tr(context, "export_selected_fbx"),
            icon="EXPORT"
        )


classes = (
    ASSET_OT_validate_selected,
    ASSET_OT_select_problem_objects,
    ASSET_OT_apply_transforms,
    ASSET_OT_fix_names,
    ASSET_OT_export_fbx,
    ASSET_PT_validator_panel,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)

    bpy.types.Scene.asset_validator_language = (
        bpy.props.EnumProperty(
            name="Language",
            description="Choose the interface language",
            items=(
                (
                    "EN",
                    "English",
                    "Use the English interface"
                ),
                (
                    "RU",
                    "Русский",
                    "Использовать русский интерфейс"
                ),
            ),
            default="EN",
            update=settings_changed,
        )
    )
    
    bpy.types.Scene.asset_validator_name_prefix = (bpy.props.StringProperty(name="Required Prefix",
    description="Prefix required at the beginning of every mesh name", default="SM_",
    maxlen=32,
    update=settings_changed))
    
    bpy.types.Scene.asset_validator_check_name_prefix = (
        bpy.props.BoolProperty(
            name="Check Name Prefix",
            description="Check whether mesh names start with the required prefix",
            default=True,
            update=settings_changed,
        )
    )
    bpy.types.Scene.asset_validator_export_path = (
    bpy.props.StringProperty(
        name="Export Folder",
        description="Folder for exported FBX files",
        subtype="DIR_PATH",
        default="",))
    
def unregister():
    if hasattr(
        bpy.types.Scene,
        "asset_validator_export_path"
    ):
        del bpy.types.Scene.asset_validator_export_path
    
    if hasattr(
        bpy.types.Scene,
        "asset_validator_check_name_prefix"
    ):
        del bpy.types.Scene.asset_validator_check_name_prefix
    if hasattr(
        bpy.types.Scene,
        "asset_validator_name_prefix"
    ):
        del bpy.types.Scene.asset_validator_name_prefix
    if hasattr(
        bpy.types.Scene,
        "asset_validator_language"
    ):
        del bpy.types.Scene.asset_validator_language

    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

if __name__ == "__main__":
    register() 