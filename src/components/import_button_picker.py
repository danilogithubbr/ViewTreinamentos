import flet as ft

class ImportButtonPicker(ft.Row):
    def __init__(self, page: ft.Page, on_file_choose, **kwargs):
        super().__init__(**kwargs)
        self.file_picker = ft.FilePicker(on_result=lambda e: on_file_choose(e))
        page.overlay.append(self.file_picker)
        self.import_button = ft.ElevatedButton(
            col={'xs':12, 'sm':3, 'md':2, 'lg':2, 'xl':2, 'xxl':2},
            text="Importar",
            icon=ft.Icons.UPLOAD_FILE,
            on_click=lambda _: self.file_picker.pick_files(
                allow_multiple=False,
                allowed_extensions=["csv"]
            )
        )
        self.controls = [ self.import_button ]
