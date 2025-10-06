import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
from rembg import remove
import os

class ImageEditorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Éditeur d'Image - Suppression d'Arrière-Plan")
        self.geometry("800x650")

        self.image_path = None
        self.original_image = None
        self.current_image = None

        # --- Création du Menu Principal ---
        self.create_main_menu()

        # --- Interface ---
        main_frame = ttk.Frame(self, padding=10)
        main_frame.pack(expand=True, fill="both")
        
        self.preview_label = ttk.Label(main_frame, text="Ouvrez une image pour commencer (Fichier > Ouvrir...)", anchor="center", relief="sunken", borderwidth=2)
        self.preview_label.pack(expand=True, fill="both", padx=5, pady=5)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x", pady=10, padx=5)
        self.remove_bkg_button = ttk.Button(button_frame, text="Supprimer l'Arrière-Plan", command=self.remove_background, state="disabled")
        self.remove_bkg_button.pack(side="left")

        self.center_window()

    def create_main_menu(self):
        menubar = tk.Menu(self)
        self.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Ouvrir une Image...", command=self.open_image)
        file_menu.add_command(label="Sauvegarder Sous...", command=self.save_image_as, state="disabled")
        file_menu.add_separator()
        file_menu.add_command(label="Quitter", command=self.quit)
        menubar.add_cascade(label="Fichier", menu=file_menu)
        
        self.file_menu = file_menu # Garder une référence pour activer/désactiver les options

    def open_image(self):
        filepath = filedialog.askopenfilename(filetypes=(("Images", "*.jpg *.jpeg *.png *.gif"), ("Tous les fichiers", "*.*")))
        if not filepath: return
        try:
            self.image_path = filepath
            self.title(f"Éditeur d'Image - {os.path.basename(filepath)}")
            self.original_image = Image.open(filepath).convert("RGBA")
            self.current_image = self.original_image.copy()
            self.update_preview()
            # Activer les boutons
            self.remove_bkg_button.config(state="normal")
            self.file_menu.entryconfig("Sauvegarder Sous...", state="normal")
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible d'ouvrir l'image : {e}")

    def save_image_as(self):
        if not self.current_image: return
        directory, filename = os.path.split(self.image_path)
        name, _ = os.path.splitext(filename)
        new_filename = f"{name}_sans_fond.png"
        
        filepath = filedialog.asksaveasfilename(
            initialdir=directory, 
            initialfile=new_filename, 
            defaultextension=".png", 
            filetypes=(("Image PNG", "*.png"),)
        )
        if not filepath: return
        try:
            self.current_image.save(filepath, "PNG")
            messagebox.showinfo("Succès", f"Image sauvegardée avec succès :\n{filepath}")
        except Exception as e:
            messagebox.showerror("Erreur", f"Impossible de sauvegarder l'image : {e}")

    def update_preview(self):
        preview = self.current_image.copy()
        preview.thumbnail((750, 600), Image.Resampling.LANCZOS)
        bg = self.create_checkerboard_bg(preview.size)
        bg.paste(preview, (0,0), preview)
        self.photo = ImageTk.PhotoImage(bg)
        self.preview_label.config(image=self.photo, text="")

    def create_checkerboard_bg(self, size):
        bg = Image.new('RGBA', size); pixels = bg.load()
        color1, color2 = (200, 200, 200), (255, 255, 255)
        for y in range(size[1]):
            for x in range(size[0]):
                if (x // 20) % 2 == (y // 20) % 2: pixels[x, y] = color1
                else: pixels[x, y] = color2
        return bg

    def remove_background(self):
        if not self.original_image: return
        if not messagebox.askyesno("Confirmation", "Cette opération va utiliser le modèle d'IA pour supprimer l'arrière-plan. Continuer ?\n(Le premier lancement peut nécessiter un téléchargement)"):
            return
        try:
            self.remove_bkg_button.config(state="disabled")
            self.preview_label.config(image='', text="Traitement en cours, veuillez patienter...")
            self.update()
            
            self.current_image = remove(self.original_image)
            self.update_preview()
        except Exception as e:
            messagebox.showerror("Erreur Rembg", f"Impossible de supprimer l'arrière-plan : {e}")
            self.current_image = self.original_image.copy()
            self.update_preview()
        finally:
            self.remove_bkg_button.config(state="normal")

    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width(); height = self.winfo_height()
        screen_width = self.winfo_screenwidth(); screen_height = self.winfo_screenheight()
        x = (screen_width // 2) - (width // 2); y = (screen_height // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')

if __name__ == "__main__":
    app = ImageEditorApp() # L'appel est maintenant correct
    app.mainloop()