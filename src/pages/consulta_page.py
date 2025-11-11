import threading
import flet as ft
from flet import FilePickerResultEvent
from utils.data_format_utils import formatar_data_brasileira

from components.search_form import SearchForm
from components.import_button_picker import ImportButtonPicker
from components.status_row import StatusRow
from components.resultados_list import ResultadosList

from services.import_service import importar_csv
from services.busca_service import buscar_treinamentos, estatisticas_banco

def consulta_page(page: ft.Page):
    # configuração da página
    page.title = "Consulta de Treinamentos"
    page.theme_mode = ft.ThemeMode.LIGHT
    #page.padding = 20
    #page.scroll = ft.ScrollMode.ADAPTIVE

    # referências de estado
    estado_dados = ft.Ref[ft.Text]()
    info_text = ft.Ref[ft.Text]()

    # componentes reutilizáveis
    import_button_picker = ImportButtonPicker(page=page, on_file_choose=lambda e: on_file_result(e))
    status_row = StatusRow(estado_ref=estado_dados)
    search_form = SearchForm(on_search_click=lambda codigo, nome: on_search_click(codigo, nome))
    resultados_list = ResultadosList()

    def atualizar_status():
        try:
            stats = estatisticas_banco()
            estado_dados.current.value = f"Atualizado em {formatar_data_brasileira(stats['ultima_importacao'])} - {stats['total_registros']} registros - {stats['tamanho_banco']}"
            estado_dados.current.color = ft.Colors.GREEN
        except Exception as e:
            estado_dados.current.value = f"❌ Erro no banco: {str(e)}"
            estado_dados.current.color = ft.Colors.RED
        page.update()

    def on_file_result(e: FilePickerResultEvent):
        if e.files:
            file_path = e.files[0].path

            # você pode exibir diálogo de progresso aqui ou dentro ImportButtonPicker
            def processar_thread():
                try:
                    resultado = importar_csv(file_path, progress_callback=lambda atual, total: None)
                    dialog = ft.AlertDialog(
                        title=ft.Text("Importação Concluída"),
                        content=ft.Column([
                            ft.Text(f"Total de registros: {resultado['total']}"),
                            ft.Text(f"Duplicatas removidas: {resultado['duplicatas_eliminadas']}"),
                            ft.Text(f"Data da importação: {resultado['data_importacao']}"),
                            ft.Text(f"Status: {resultado['status']}"),
                        ], tight=True),
                        actions=[ft.TextButton("OK", on_click=lambda ev: fechar_dialog(dialog))]
                    )
                    page.dialog = dialog
                    dialog.open = True
                    atualizar_status()
                except Exception as ex:
                    dialog = ft.AlertDialog(
                        title=ft.Text("Erro na Importação"),
                        content=ft.Text(f"Erro: {str(ex)}"),
                        actions=[ft.TextButton("OK", on_click=lambda ev: fechar_dialog(dialog))]
                    )
                    page.dialog = dialog
                    dialog.open = True
                page.update()

            threading.Thread(target=processar_thread, daemon=True).start()

    def on_search_click(codigo: str, nome: str):
        resultados_list.clear()
        if not codigo and not nome:
            info_text.current.value = "Por favor, informe código ou nome para busca."
            info_text.current.color = ft.Colors.ORANGE
            page.update()
            return

        resultados_list.show_loading()
        page.update()

        try:
            resultados = buscar_treinamentos(codigo=codigo, nome=nome, limite=100)
            resultados_list.show_results(resultados)
            info_text.current.value = f"Encontrados {len(resultados)} resultados"
            info_text.current.color = ft.Colors.GREEN
        except Exception as ex:
            resultados_list.clear()
            info_text.current.value = f"❌ Erro na busca: {str(ex)}"
            info_text.current.color = ft.Colors.RED

        page.update()

    def fechar_dialog(dialog: ft.AlertDialog):
        dialog.open = False
        page.update()

    #layout
    page.add(
        # Container superior (não expansível)
        ft.ExpansionTile(
            title=ft.Text("Administração", theme_style=ft.TextThemeStyle.TITLE_MEDIUM),
            controls=[
                ft.ResponsiveRow(
                    run_spacing=5,
                    spacing=10,
                    expand=True,
                    controls=[import_button_picker, status_row]
                )
            ],
            initially_expanded=False,
            controls_padding=ft.padding.only(right=15)
        ),
        
        # Container de resultados (expansível)
        ft.ExpansionTile(
            title=ft.Text("Consulta:", theme_style=ft.TextThemeStyle.TITLE_SMALL),
            subtitle=ft.Text(ref=info_text),
            controls=[
                ft.Container(content=search_form, padding=ft.padding.only(top=3)),
                ft.GridView(
                    controls=[resultados_list],
                    runs_count=1,
                    height=1000,
                ),
            ],
            initially_expanded=True,
            #expand=True,
            controls_padding=ft.padding.only(right=15)
        ),

    )

    # status inicial
    atualizar_status()