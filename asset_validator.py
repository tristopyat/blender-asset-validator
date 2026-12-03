bl_info = {
    "name": "Asset Validator",
    "author": "tristapyat",
    "version": (1, 5, 0),
    "blender": (4, 2, 0),
    "location":"View3D > Sidebar > Asset Tools",
    "description": "Checks selected meshes before export",
    "category": "3D View",}
    

import bpy

validation_results = []
problem_object_names = []
        
def get_object_problems(obj):
    problems = []
    
    if not obj.name.startswith("SM_"):
        problems.append("имя не начинается с SM_")
        
        
    if " " in obj.name:
        problems.append("в имени есть пробел")
        
    if any(abs(value - 1.0) > 0.0001 for value in obj.scale):
        problems.append("Scale не применен")

    if any(abs(value) > 0.0001 for value in obj.rotation_euler):
        problems.append("Rotation не применен")
        
    if len(obj.data.uv_layers) == 0:
        problems.append("нет UV-развертки")
        
    return problems

class ASSET_OT_validate_selected(bpy.types.Operator):
    bl_idname = "asset.validate_selected"
    bl_label = "Проверить ассеты" 
    bl_description = "Проверяет выделенные меши перед экспортом"
    
    def execute(self, context):
        checked_count = 0
        failed_count = 0
        validation_results.clear()
        problem_object_names.clear()
        
        print("\n=== ПРОВЕРКА АССЕТОВ ===")
        
        for obj in context.selected_objects:
            if obj.type != "MESH":
                continue
            
            checked_count += 1
            problems = get_object_problems(obj)
            
            if problems:
                failed_count += 1
                problem_object_names.append(obj.name)
                
                print(f"\n{obj.name}: найдены проблемы")
                validation_results.append(f"{obj.name}: проблемы")
                
                for problem in problems:
                    print(f" - {problem}")
                    validation_results.append(f" - {problem}")
                    
            else:
                print(f"\n{obj.name}: готов к экспорту")
                validation_results.append(f"{obj.name}: готов к экспорту")
                
        if checked_count == 0:
            validation_results.append("Не выбрано ни одного меша")
                
        print("\n=== ИТОГ ===")
        print(f"Проверено мешей: {checked_count}")
        print(f"Мешей с проблемами: {failed_count}")
        
        if checked_count == 0:
            self.report({"WARNING"}, "Не выбрано ни одного меша")
        elif failed_count == 0:
            self.report({"INFO"},
            f"Все меши готовы к экспорту: {checked_count}"
        )
        else:
            self.report({"WARNING"}, f"Найдены проблемы у мешей: {failed_count}"
            )
        
        return {"FINISHED"}
    
class ASSET_OT_select_problem_objects(bpy.types.Operator):
    bl_idname = "asset.select_problem_objects"
    bl_label = "Выделить проблемные"
    bl_description = "Выделяет объекты с ошибками последней проверки"
    
    def execute(self, context):
        if context.mode != "OBJECT":
            self.report({"WARNING"}, "Перейдите в Object Mode")
            return {"CANCELLED"}

        if not validation_results:
            self.report({"INFO"}, "Сначала запустите проверку")
            return {"CANCELLED"}

        if not problem_object_names:
            self.report({"INFO"}, "Проблемные объекты не найдены")
            return {"CANCELLED"}

        bpy.ops.object.select_all(action="DESELECT")
        selected_count = 0
        
        for object_name in problem_object_names:
            obj = bpy.data.objects.get(object_name)
            
            if obj:
                obj.select_set(True)
                selected_count += 1
            
        if selected_count == 0:
            self.report({"INFO"}, "Проблемные объекты не найдены")
            
        else:
            self.report({"INFO"}, f"Выделено проблемных объектов: {selected_count}")
        
        return {"FINISHED"}

class ASSET_OT_apply_transforms(bpy.types.Operator):
    bl_idname = "asset.apply_transforms"
    bl_label = "Применить Rotation и Scale"
    bl_description = "Применяет Rotation и Scale к выделенным мешам"
    bl_options = {"REGISTER","UNDO"}
    
    def execute(self, context):
        if context.mode != "OBJECT":
            self.report({"WARNING"}, "Перейдите в Object mode")
            return {"CANCELLED"}
        
        selected_meshes = []
        
        for obj in context.selected_objects:
            if obj.type == "MESH":
                selected_meshes.append(obj)
                
        if not selected_meshes:
            self.report({"WARNING"}, "Не выбрано ни одного меша")
            return {"CANCELLED"}

        bpy.ops.object.select_all(action="DESELECT")

        for obj in selected_meshes:
            obj.select_set(True)
        
        context.view_layer.objects.active = selected_meshes[0]
        
        bpy.ops.object.transform_apply(location=False, rotation = True,
        scale = True)
        
        bpy.ops.asset.validate_selected()

        self.report(
            {"INFO"},
            f"Transforms применены: {len(selected_meshes)}"
        )
        
        return {"FINISHED"}

class ASSET_OT_fix_names(bpy.types.Operator):
    bl_idname = "asset.fix_names"
    bl_label = "Исправить имена"
    bl_description = "Добавляет SM_ и заменяет пробелы на _"
    bl_options = {"REGISTER", "UNDO"}
    
    def execute(self, context):
        if context.mode != "OBJECT":
            self.report({"WARNING"}, "Перейдите в Object Mode")
            return {"CANCELLED"}
        
        selected_meshes = []
        
        for obj in context.selected_objects:
            if obj.type == "MESH":
                selected_meshes.append(obj)
                
        if not selected_meshes:
            self.report({"WARNING"}, "Не выбрано ни одного меша")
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
                "Имена уже соответствуют правилам"
            )
        else:
            self.report(
                {"INFO"},
                f"Исправлено имён: {renamed_count}"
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
        
        layout.operator("asset.validate_selected", text="Проверить выделенные",
        icon="CHECKMARK")
        layout.operator("asset.select_problem_objects", text="Выделить проблемные")
        layout.operator(
            "asset.apply_transforms",
            text="Применить Rotation и Scale"
        )
        layout.operator(
            "asset.fix_names",
            text="Исправить имена"
        )
        layout.separator()
        layout.label(text= "Результат проверки:")
        
        if validation_results:
            for line in validation_results:
                layout.label(text=line)
        else:
            layout.label(text="Проверка не запустилась")
        
classes = (
    ASSET_OT_validate_selected,
    ASSET_OT_select_problem_objects,
    ASSET_OT_apply_transforms,
    ASSET_OT_fix_names,
    ASSET_PT_validator_panel
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
        
if __name__ == "__main__":
    register()                                            