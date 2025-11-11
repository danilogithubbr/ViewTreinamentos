import flet as ft
from pages.consulta_page import consulta_page
from models.database import init_database

def main(page: ft.Page):
    # inicializar DB
    init_database()
    # chamar a tela de consulta
    consulta_page(page)

if __name__ == "__main__":
    ft.app(target=main, assets_dir="assets", view=ft.AppView.WEB_BROWSER)



