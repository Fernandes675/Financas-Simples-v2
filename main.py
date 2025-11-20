import tkinter as tk
from db_manager import DBManager
from gui import LoginGUI, AppGUI

def start_app(root, db, user_id):
    """Inicia a aplicação principal após login"""
    app = AppGUI(root, db, user_id)

def main():
    root = tk.Tk()
    db = DBManager("financas.db")

    # Callback: O que fazer quando o login der certo?
    def on_login(user_id):
        start_app(root, db, user_id)

    # Inicia a tela de Login
    login_gui = LoginGUI(root, db, on_login)

    def on_close():
        db.close()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)
    root.mainloop()

if __name__ == "__main__":
    main()