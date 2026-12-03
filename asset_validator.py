bl_info = {
    "name": "Asset Validator",
    "author": "tristapyat",
    "version": (1, 5, 1),
    "blender": (4, 2, 0),
    "location": "View3D > Sidebar > Asset Tools",
    "description": "Validates and fixes selected meshes before export",
    "category": "3D View",
}


import bpy


validation_results = []
problem_object_names = []


TRANSLATIONS = {
    "EN": {
        "language": "Language",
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
            "Adds SM_ and replaces spaces with underscores",

        "name_prefix_problem":
            "name does not start with SM_",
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
            "Добавляет SM_ и заменяет пробелы на подчёркивания",

        "name_prefix_problem":
            "имя не начинается с SM_",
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

    if context is not None and context.scene is not None:
        language = getattr(
            context.scene,
            "asset_validator_language",
            "EN"
        )

    return TRANSLATIONS[language][key]


def language_changed(self, context):
    validation_results.clear()
    problem_object_names.clear()


def get_object_problems(obj):
    problems = []

    if not obj.name.startswith("SM_"):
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
            problems = get_object_problems(obj)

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

        renamed_count = 0

        for obj in selected_meshes:
            old_name = obj.name
            new_name = old_name.replace(" ", "_")

            if not new_name.startswith("SM_"):
                new_name = f"SM_{new_name}"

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


classes = (
    ASSET_OT_validate_selected,
    ASSET_OT_select_problem_objects,
    ASSET_OT_apply_transforms,
    ASSET_OT_fix_names,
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
            update=language_changed,
        )
    )


def unregister():
    if hasattr(
        bpy.types.Scene,
        "asset_validator_language"
    ):
        del bpy.types.Scene.asset_validator_language

    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()