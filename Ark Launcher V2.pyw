import customtkinter as ctk #Für GUI
import PIL #Für Bilder im GUI
import psutil #Um Prozesse zu erkennen
import subprocess #Um Prozesse zu starten
import os #Für Umgebungsvariablen für ASA
import pypresence #Für Discord Integration
import time #Zeit für die Discord Integration
from pathlib import Path #Um Pfade besser zu erkennen
from datetime import date #Für das aktuelle Datum
import random #Für zufällige Startbilder
import webbrowser #Um Internetseiten zu öffnen
import sys #Für die spätere .exe

#Befehl zum Kompilieren mit pyinstaller: python -m PyInstaller --onefile --windowed --icon="C:\Users\Home\Documents\Visual Studio Code Projekte\Ark Launcher V2\images\icons\.ico\icon.ico" "C:\Users\Home\Documents\Visual Studio Code Projekte\Ark Launcher V2\Ark Launcher V2.pyw"

if getattr(sys, "frozen", False): #Falls das .sys modul das attribut "frozen" auf True hat (wenn die Datei also als .exe ausgeführt wird) wird das working dir entsprechend angepasst um einen Fehler zu vermeiden. Das "False" wird zurückgegeben, wenn das "frozen" Attribut nicht vorhanden ist.
    working_dir = Path(sys.executable).parent
else:
    working_dir = Path(__file__).parent

class SettingsManager:
    def __init__(self):
        self.read_settings()
        self.get_ase_beta()
        self.get_asa_beta()
        self.get_ase_version()

    def read_settings(self):
        try:
            settings_file = open(fr"{working_dir}\saved\settings.txt", "r")
        except FileNotFoundError:
            settings_file = open(fr"{working_dir}\saved\settings.txt", "w")  #Falls die Einstellunsdatei nicht existiert, wird eine Standarteinstellungsdatei erstellt
            settings_file.writelines([r"steam_path=C:\Program Files (x86)\Steam\steam.exe","\n",
                                      r"ase_path=C:\Program Files (x86)\Steam\steamapps\common\ARK\ShooterGame\Binaries\Win64\ShooterGame.exe","\n",
                                      r"asa_path=C:\Program Files (x86)\Steam\steamapps\common\ARK Survival Ascended\ShooterGame\Binaries\Win64\ArkAscended.exe","\n",
                                      r"ase_playtime=0","\n",
                                      r"asa_playtime=0","\n",
                                      r"ase_lastplayed=0","\n",
                                      r"asa_lastplayed=0"])
            settings_file.close()
            settings_file = open(fr"{working_dir}\saved\settings.txt", "r")
        for line in settings_file:
            if line.split("=")[0] == "steam_path":
                global steam_path
                steam_path = line.split("=")[1].strip()
            elif line.split("=")[0] == "ase_path":
                global ase_path
                ase_path = line.split("=")[1].strip()
            elif line.split("=")[0] == "asa_path":
                global asa_path
                asa_path = line.split("=")[1].strip()
            elif line.split("=")[0] == "ase_playtime":
                global ase_playtime
                ase_playtime = int(line.split("=")[1].strip())
            elif line.split("=")[0] == "asa_playtime":
                global asa_playtime
                asa_playtime = int(line.split("=")[1].strip())
            elif line.split("=")[0] == "ase_lastplayed":
                global ase_lastplayed
                ase_lastplayed = line.split("=")[1].strip()
            elif line.split("=")[0] == "asa_lastplayed":
                global asa_lastplayed
                asa_lastplayed = line.split("=")[1].strip()
        settings_file.close()

    def get_ase_version(self):
        global ase_version
        if ase_installed:
            try:
                version_file = open(ase_path.removesuffix(r"ShooterGame\Binaries\Win64\ShooterGame.exe") + "version.txt", "r")
                ase_version = version_file.readline().strip()
                version_file.close()
            except OSError:
                ase_version = "Fehler"
                self.ase_version_error = ErrorWindow("Fehler beim Auslesen der ASE Version." + "\n" + "Bitte überprüfe deinen ShooterGame.exe Pfad.")
        else:
            ase_version = "Nicht Installiert"

    def get_ase_beta(self):
        global ase_beta
        global ase_installed
        ase_beta = None
        try:
            version_file = open(steam_path.removesuffix("steam.exe") + r"steamapps\appmanifest_346110.acf", "r")
            for line in version_file.readlines():
                if line.strip().startswith('"BetaKey"'):
                    ase_beta = line.split('"')[3]
                    break

            version_file.close()
            ase_installed = True
        except OSError:
            ase_installed = False

    def get_asa_beta(self):
        global asa_beta
        global asa_installed
        asa_beta = None
        try:
            version_file = open(steam_path.removesuffix("steam.exe") + r"steamapps\appmanifest_2399830.acf", "r")
            for line in version_file.readlines():
                if line.strip().startswith('"BetaKey"'):
                    asa_beta = line.split('"')[3]
                    break

            version_file.close()
            asa_installed = True
        except OSError:
            asa_installed = False

    #Ab hier nur Code für das sichern der Einstellungen

    def _get_lines(self):
        settings_file = open(fr"{working_dir}\saved\settings.txt", "r")
        self.lines = settings_file.readlines()
        settings_file.close()

    def _write_lines_back(self):
        settings_file = open(fr"{working_dir}\saved\settings.txt", "w")
        settings_file.writelines(self.lines)
        settings_file.close()

    def save_settings(self):
        self._get_lines()
        linecounter = 0
        for line in self.lines:
            if line.startswith("ase_playtime="):
                self.lines[linecounter] = f"ase_playtime={ase_playtime}\n"
            elif line.startswith("asa_playtime="):
                self.lines[linecounter] = f"asa_playtime={asa_playtime}\n"
            elif line.startswith("ase_lastplayed="):
                self.lines[linecounter] = f"ase_lastplayed={ase_lastplayed}\n"
            elif line.startswith("asa_lastplayed="):
                self.lines[linecounter] = f"asa_lastplayed={asa_lastplayed}\n"
            linecounter += 1
        self._write_lines_back()

class MainWindow(ctk.CTk):
    def __init__(self, fg_color = "#181F29", **kwargs):
        super().__init__(fg_color, **kwargs)
        self.settings_manager = SettingsManager()

        self.create_widgets()
        self.layout_widgets()

        self.last_sidebutton = None

    def create_widgets(self):
        self.bgframe_width = 1340 // 1.01
        self.bgframe_height = 850 // 1.01
        self.buttonframe_width = self.bgframe_width // 6
        self.mainframe_width = self.bgframe_width - self.bgframe_width // 6
        self.mainframe_height = self.bgframe_height - self.bgframe_height // 6
        self.navigation_buttons_width = self.buttonframe_width // 1.2
        self.navigation_buttons_height = self.mainframe_height // 17
        self.icon_size = self.navigation_buttons_height // 2

        self.random_theme_number = random.randint(1, 4)

        self.home_icon = ctk.CTkImage(dark_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\home_icon.png"), light_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\home_icon.png"), size = (self.icon_size, self.icon_size))
        self.settings_icon = ctk.CTkImage(dark_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\settings_icon.png"), light_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\settings_icon.png"), size = (self.icon_size, self.icon_size))
        self.logs_icon = ctk.CTkImage(dark_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\logs_icon.png"), light_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\logs_icon.png"), size = (self.icon_size, self.icon_size))
        self.reload_icon = ctk.CTkImage(dark_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\reload_icon.png"), light_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\reload_icon.png"), size = (self.icon_size, self.icon_size))
        self.titleimage = ctk.CTkImage(dark_image = PIL.Image.open(fr"{working_dir}\images\main_menu\theme_{self.random_theme_number}\titleimage.png"), light_image = PIL.Image.open(fr"{working_dir}\images\main_menu\theme_{self.random_theme_number}\titleimage.png"), size = (self.bgframe_width, self.bgframe_height // 6))

        self.bgframe = ctk.CTkFrame(self, width = self.bgframe_width, height = self.bgframe_height, fg_color = "#0F1827")
        self.titlelabel = ctk.CTkLabel(self.bgframe, text = None, width = self.bgframe_width, height = self.bgframe_height // 6, image = self.titleimage)
        self.randomize_button = AnimatedButton(self.bgframe, image = self.reload_icon, width = self.icon_size, height = self.icon_size, text = None, fg_color = "#0B141D", bg_color = "#0B141D", hover_color = "#1A4893", command = self.randomize_images)
        self.buttonframe = ctk.CTkFrame(self.bgframe, width = self.buttonframe_width, height = self.mainframe_height, fg_color = "transparent", border_width = 2, border_color = "#131F33")
        self.mainframe = ctk.CTkFrame(self.bgframe, width = self.mainframe_width, height = self.mainframe_height, fg_color = "#0B141D")
        self.start_page_button = AnimatedButton(self.buttonframe, text = "Startseite", font=("Arial", 15), anchor = "w", width = self.navigation_buttons_width, height = self.navigation_buttons_height, fg_color = "transparent", hover_color = "#1A4893", is_sidebutton = True, sidebuttons_master = self, image = self.home_icon)
        self.settings_button = AnimatedButton(self.buttonframe, text = "Einstellungen", font=("Arial", 15), anchor = "w", width = self.navigation_buttons_width, height = self.navigation_buttons_height, fg_color = "transparent", hover_color = "#1A4893", is_sidebutton = True, sidebuttons_master = self, image = self.settings_icon)
        self.logs_button = AnimatedButton(self.buttonframe, text = "Logs", font=("Arial", 15), anchor = "w", width = self.navigation_buttons_width, height = self.navigation_buttons_height, fg_color = "transparent", hover_color = "#1A4893", is_sidebutton = True, sidebuttons_master = self, image = self.logs_icon)
        self.start_page = StartPage(self.mainframe, width = self.mainframe_width, height = self.mainframe_height, fg_color = "#0B141D", random_theme_number = self.random_theme_number)

    def layout_widgets(self):
        self.bgframe.place(relx = 0.5, rely = 0.5, anchor = "center")
        self.titlelabel.place(relx = 0.5, rely = 0, anchor = "n")
        self.randomize_button.place(x = 0, y = 0)
        self.buttonframe.place(relx = 0, rely = 0.581, anchor = "w")
        self.mainframe.place(relx = 1, rely = 0.581, anchor = "e")
        self.start_page_button.place(relx = 0.5, rely = 0.05, anchor = "center")
        self.settings_button.place(relx = 0.5, rely = 0.12, anchor = "center")
        self.logs_button.place(relx = 0.5, rely = 0.19, anchor = "center")
        self.start_page.place(relx = 0.5, rely = 0.5, anchor = "center")

    def randomize_images(self):
        random_number = random.randint(1, 4)
        while random_number == self.random_theme_number:
            random_number = random_number = random.randint(1, 4)
        self.random_theme_number = random_number
        self.titleimage.configure(dark_image = PIL.Image.open(fr"{working_dir}\images\main_menu\theme_{self.random_theme_number}\titleimage.png"), light_image = PIL.Image.open(fr"{working_dir}\images\main_menu\theme_{self.random_theme_number}\titleimage.png"))
        self.start_page.bg_image.configure(dark_image = PIL.Image.open(fr"{working_dir}\images\main_menu\theme_{self.random_theme_number}\start_page_bg.png"), light_image = PIL.Image.open(fr"{working_dir}\images\main_menu\theme_{self.random_theme_number}\start_page_bg.png"))

    def end_discord_connection(self):
        self.start_page.ark_starter.discord_connection.cancel_connection()

class AnimatedButton(ctk.CTkButton):
    def __init__(self, master, width = 140, height = 28, corner_radius = None, border_width = None, border_spacing = 2, bg_color = "transparent", fg_color = None, hover_color = None, border_color = None, text_color = None, text_color_disabled = None, background_corner_colors = None, round_width_to_even_numbers = True, round_height_to_even_numbers = True, text = "CTkButton", font = None, textvariable = None, image = None, activeimage = None, state = "normal", hover = False, command = None, compound = "left", anchor = "center", is_sidebutton = False, sidebuttons_master = None, hover_animation_scale = 4, hover_animation_speed = 10, **kwargs):
        super().__init__(master, width, height, corner_radius, border_width, border_spacing, bg_color, fg_color, hover_color, border_color, text_color, text_color_disabled, background_corner_colors, round_width_to_even_numbers, round_height_to_even_numbers, text, font, textvariable, image, state, hover, command, compound, anchor, **kwargs)
        self.is_sidebutton = is_sidebutton
        self.sidebuttons_master = sidebuttons_master
        self.activated = False
        self.activeimage = activeimage
        self.old_image = image
        self.startbutton_old_text = text
        self.cursorstate = "out"
        self.clickstate = "released"
        self.old_color = fg_color
        self.startbutton_old_fgcolor = fg_color
        self.startbutton_old_hovercolor = hover_color
        self.status = "animated"
        self.bind("<Enter>", self.cursor_in)
        self.bind("<Leave>", self.cursor_out)
        self.bind("<Button-1>", self.button_clicked)
        self.bind("<ButtonRelease-1>", self.button_released)
        self.hover_animation_after_id = None
        self.hover_animation_scale = hover_animation_scale
        self.hover_animation_speed = hover_animation_speed
        self.maxwidth = self._current_width + self.hover_animation_scale
        self.minwidth = self._current_width

    def animate_big(self):
        scaled_up = 0
        self.configure(fg_color = self._hover_color)
        def loop():
            if self.hover_animation_after_id != None:
                self.after_cancel(self.hover_animation_after_id)
            nonlocal scaled_up
            if scaled_up < self.hover_animation_scale and self.cget("width") < self.maxwidth:
                scaled_up += 1
                self.configure(width = self.cget("width") + 1, height = self.cget("height") + 1,)
                if self._image != None:
                    self._image.configure(size = (self._image.cget("size")[0] + 1, self._image.cget("size")[0] + 1))
                self.hover_animation_after_id = self.after(self.hover_animation_speed, loop)
        loop()

    def animate_small(self):
        scaled_down = 0
        self.configure(fg_color = self.old_color)
        def loop():
            if self.hover_animation_after_id != None:
                self.after_cancel(self.hover_animation_after_id)
            nonlocal scaled_down
            if scaled_down < self.hover_animation_scale and self.cget("width") > self.minwidth:
                scaled_down += 1
                self.configure(width = self.cget("width") - 1, height = self.cget("height") - 1)
                if self._image != None:
                    self._image.configure(size = (self._image.cget("size")[0] - 1, self._image.cget("size")[0] - 1))
                self.hover_animation_after_id = self.after(self.hover_animation_speed, loop)
        loop()

    def cursor_in(self, event):
        if self.cursorstate == "out" and self.status == "animated":
            #self.configure(width = self.cget("width") + 4, height = self.cget("height") + 4, fg_color = self._hover_color)
            self.animate_big()
            self.cursorstate = "in"

    def cursor_out(self, event):
        if self.cursorstate == "in" and self.clickstate == "released" and self.activated == False and self.status == "animated":
            #self.configure(width = self.cget("width") - 4, height = self.cget("height") - 4, fg_color = self.old_color)
            self.animate_small()
            self.cursorstate = "out"

    def button_clicked(self, event):
        if self.status == "animated":
            if self.is_sidebutton == True:
                self.activated = True
                if self.sidebuttons_master.last_sidebutton != None and root.last_sidebutton != self:
                    self.sidebuttons_master.last_sidebutton.configure(fg_color = self.old_color)
                    self.sidebuttons_master.last_sidebutton.activated = False
                self.sidebuttons_master.last_sidebutton = self
            self.animate_small()
            self.clickstate = "clicked"

    def button_released(self, event):
        if self.cursorstate == "in" and self.status == "animated":
            self.animate_big()
            self.clickstate = "released"

    def config_colortheme(self, new_fg_color, new_hover_color):
        self.old_color = new_fg_color
        self._hover_color = new_hover_color

    def set_activation(self):
        self.config_colortheme("#B90000", "#7C0000")
        self.configure(text = "Anhalten", image = self.activeimage, fg_color = "#B90000")

    def reset_activation(self):
        self.config_colortheme(self.startbutton_old_fgcolor, self.startbutton_old_hovercolor)
        self.configure(text = self.startbutton_old_text, image = self.old_image, fg_color = self.startbutton_old_fgcolor)

    def simulate_click(self):
        self.cursor_in(0)
        self.button_clicked(0)
        self.button_released(0)
        self.cursor_out(0)

class GuiAnimationTemplates:
    def __init__(self):
        self.slide_up_down_after_id = None

    def slide_up(self, gui_component):
        if self.slide_up_down_after_id is not None:
            gui_component.after_cancel(self.slide_up_down_after_id)
        else:
            self.target_y = float(gui_component.place_info()["rely"]) - 0.01
            self.old_y = float(gui_component.place_info()["rely"])

        y = float(gui_component.place_info()["rely"])
        if y > self.target_y:
            gui_component.place(rely = y - 0.001)
            self.slide_up_down_after_id = gui_component.after(6, lambda: self.slide_up(gui_component))
                

    def slide_down(self, gui_component):
        if self.slide_up_down_after_id is not None:
            gui_component.after_cancel(self.slide_up_down_after_id)

        y = float(gui_component.place_info()["rely"])
        if y < self.old_y:
            gui_component.place(rely = y + 0.001)
            self.slide_up_down_after_id = gui_component.after(6, lambda: self.slide_down(gui_component))

class StartPage(ctk.CTkFrame):
    def __init__(self, master, width = 200, height = 200, corner_radius = None, border_width = None, bg_color = "transparent", fg_color = None, border_color = None, background_corner_colors = None, overwrite_preferred_drawing_method = None, random_theme_number = 1, **kwargs):
        super().__init__(master, width, height, corner_radius, border_width, bg_color, fg_color, border_color, background_corner_colors, overwrite_preferred_drawing_method, **kwargs)
        self.ark_starter = ArkStarter(self)
        self.quick_actions = QuickActions()
        self.random_theme_number = random_theme_number

        self.create_widgets()
        self.layout_widgets()

    def create_widgets(self):
        self.ark_frames_width = self.cget("width") // 3.5
        self.ark_frames_height = self.ark_frames_width // 1.1
        self.side_settings_width = self.ark_frames_width * 1.2
        self.side_settings_height = self.ark_frames_height * 1.2
        self.quick_actions_size = self.ark_frames_width // 2.5

        self.bg_image = ctk.CTkImage(dark_image = PIL.Image.open(fr"{working_dir}\images\main_menu\theme_{self.random_theme_number}\start_page_bg.png"), light_image = PIL.Image.open(fr"{working_dir}\images\main_menu\theme_{self.random_theme_number}\start_page_bg.png"), size = (self.cget("width"), self.cget("height")))
        self.bg_label = ctk.CTkLabel(self, width = self.cget("width"), height = self.cget("height"), image = self.bg_image, text = None)

        self.ase_frame = ArkFrame(self, width = self.ark_frames_width, height = self.ark_frames_height, fg_color = "#111924", border_width = 2, border_color = "#232C3B", description_text = "Das originale Ark. Es wurde 2015 veröffentlicht" + "\n" + "und basiert auf der Unreal Engine 4.", header_text = "Ark Survival Evolved", imagepath = r"\images\main_menu\ase_image.png", startbutton_fg_color = "#0E9740", startbutton_hover_color = "#046126", startcommand = self.ark_starter.start_evolved, master_widget = self)
        self.asa_frame = ArkFrame(self, width = self.ark_frames_width, height = self.ark_frames_height, fg_color = "#111924", border_width = 2, border_color = "#232C3B", description_text = "Das next Gen Ark Remaster aus 2023 verfügt" + "\n" + "über die neueste Unreal Engine 5 Technologie", header_text = "Ark Survival Ascended", imagepath = r"\images\main_menu\asa_image.png", startbutton_fg_color = "#1873FF", startbutton_hover_color = "#1A4893", startcommand = self.ark_starter.start_ascended, master_widget = self)
        self.side_infos = SideInfos(self, width = self.side_settings_width, height = self.side_settings_height, fg_color = "#111924", border_width = 2, border_color = "#232C3B")
        self.quick_actions_text = ctk.CTkButton(self, text = "Quick Actions", font=("Arial", 15, "bold"), width = 0, fg_color = "#111924", hover = False)
        self.open_game_folder = QuickActionFrame(self, width = self.quick_actions_size, height = self.quick_actions_size, fg_color = "#111924", border_width = 2, border_color = "#232C3B", header_text = "Spielordner" + "\n" + "öffnen", text = "öffnet den" + "\n" + "Spielordner von " + "\n" + "ASE oder ASA", imagepath = r"\images\icons\.png\folder_icon.png", command = lambda: ArkSelectionWindow(lambda: os.startfile(ase_path.removesuffix(r"\ShooterGame\Binaries\Win64\ShooterGame.exe")), lambda: os.startfile(asa_path.removesuffix(r"\ShooterGame\Binaries\Win64\ArkAscended.exe"))))
        self.open_dododex = QuickActionFrame(self, width = self.quick_actions_size, height = self.quick_actions_size, fg_color = "#111924", border_width = 2, border_color = "#232C3B", header_text = "Dododex", text = "öffnet die" + "\n" + "Dododex Webseite", imagepath = r"\images\icons\.png\dododex_icon.png", command = lambda: AcceptWindow("Externe Webseite öffnen", "Möchtest du die Dododex-" + "\n" + "Seite im Browser öffnen?", self.quick_actions.open_dododex))
        #self.open_savegames = QuickActionFrame(self, width = self.quick_actions_size, height = self.quick_actions_size, fg_color = "#111924", border_width = 2, border_color = "#232C3B", header_text = "Spielstände", text = "öffnet den" + "\n" + "Spielstandmanager" + "\n" + "für Ark", imagepath = r"\images\icons\.png\saves_icon.png")

    def layout_widgets(self):
        self.bg_label.place(relx = 0.5, rely = 0.5, anchor = "center")
        self.ase_frame.place(relx = 0.165, rely = 0.235, anchor = "center")
        self.asa_frame.place(relx = 0.47, rely = 0.235, anchor = "center")
        self.side_infos.place(relx = 0.805, rely = 0.25, anchor = "center")
        self.quick_actions_text.place(relx = 0.073, rely = 0.67, anchor = "center")
        self.open_game_folder.place(relx = 0.08, rely = 0.8, anchor = "center")
        self.open_dododex.place(relx = 0.22, rely = 0.8, anchor = "center")
        #self.open_savegames.place(relx = 0.36, rely = 0.8, anchor = "center")

    def config_info_values_call(self, ark_edition):
        if ark_edition == "Ark Survival Evolved":
            self.side_infos.config_info_values(ark_edition, ase_version, ase_playtime, ase_lastplayed, ase_beta)
        else:
            self.side_infos.config_info_values(ark_edition, "VersionPlaceholder", asa_playtime, asa_lastplayed, asa_beta)

class ArkFrame(ctk.CTkFrame):
    def __init__(self, master, width = 200, height = 200, corner_radius = None, border_width = None, bg_color = "transparent", fg_color = None, border_color = None, background_corner_colors = None, overwrite_preferred_drawing_method = None, startbutton_text = "Spiel Starten", header_text = None, description_text = None, imagepath = None, startcommand = None, startbutton_fg_color = None, startbutton_hover_color = None, master_widget = None, **kwargs):
        super().__init__(master, width, height, corner_radius, border_width, bg_color, fg_color, border_color, background_corner_colors, overwrite_preferred_drawing_method, **kwargs)
        self.startbutton_text = startbutton_text
        self.imagepath = imagepath
        self.header_text = header_text
        self.description_text = description_text
        self.startcommand = startcommand
        self.startbutton_fg_color = startbutton_fg_color
        self.startbutton_hover_color = startbutton_hover_color
        self.master_widget = master_widget
        self.gui_animations_template = GuiAnimationTemplates()

        self.create_widgets()
        self.layout_widgets()
        self.bind_imagelabel()

    def create_widgets(self):
        self.startbutton_width = self.cget("width") // 2
        self.startbutton_height = self.cget("height") // 7
        self.optionsbutton_width = self.startbutton_width // 1.3
        self.image_width = self.cget("width") // 1.01 - 1
        self.image_height = self.cget("height") // 2

        self.play_icon = ctk.CTkImage(dark_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\play_icon.png"), light_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\play_icon.png"), size = (self.startbutton_height // 2.5, self.startbutton_height // 2.5))
        self.stop_icon = ctk.CTkImage(dark_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\stop_icon.png"), light_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\stop_icon.png"), size = (self.startbutton_height // 2.5, self.startbutton_height // 2.5))
        self.download_icon = ctk.CTkImage(dark_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\download_icon.png"), light_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\download_icon.png"), size = (self.startbutton_height // 2.5, self.startbutton_height // 2.5))
        self.startbutton = AnimatedButton(self, text = self.startbutton_text, fg_color = self.startbutton_fg_color, hover_color = self.startbutton_hover_color, font=("Arial", 15), width = self.startbutton_width, height = self.startbutton_height, image = self.play_icon, activeimage = self.stop_icon, command = lambda: self.startcommand(self.startbutton))
        if self.header_text == "Ark Survival Evolved":
            if not ase_installed:
                self.startbutton.configure(text = "Nicht Installiert", fg_color = "#232C3B", hover_color = "#232C3B", command = None, image = self.download_icon)
                self.startbutton.old_color = "#7A89A0"
                self.startbutton.status = "unresponsive"
        if self.header_text == "Ark Survival Ascended":
            if not asa_installed:
                self.startbutton.configure(text = "Nicht Installiert", fg_color = "#232C3B", hover_color = "#232C3B", command = None, image = self.download_icon)
                self.startbutton.old_color = "#7A89A0"
                self.startbutton.status = "unresponsive"
        self.optionsbutton = AnimatedButton(self, text = "Optionen", fg_color = "#0F1827", hover_color = "#0D1420", font=("Arial", 15), width = self.optionsbutton_width, height = self.startbutton_height, border_width = 2, border_color = "#232C3B", command = lambda: ArkOptionsWindow(ark_edition = self.header_text))
        self.discription = ctk.CTkLabel(self, text = self.description_text, text_color = "#7A89A0", width = self._current_width // 1.1, justify = "left", anchor = "w")
        self.title = ctk.CTkLabel(self, text = self.header_text, font=("Arial", 15, "bold"), width = self._current_width // 1.1, anchor = "w")
        self.image = ctk.CTkImage(dark_image = PIL.Image.open(fr"{working_dir}{self.imagepath}"), light_image = PIL.Image.open(fr"{working_dir}{self.imagepath}"), size = (self.image_width, self.image_height))
        self.image_label = ctk.CTkLabel(self, text = "", width = self.image_width, height = self.image_height, image = self.image)

    def layout_widgets(self):
        self.startbutton.place(relx = 0.28, rely = 0.85, anchor = "center")
        self.optionsbutton.place(relx = 0.78, rely = 0.85, anchor = "center")
        self.title.place(relx = 0.5, rely = 0.56, anchor = "center")
        self.discription.place(relx = 0.5, rely = 0.66, anchor = "center")
        self.image_label.place(relx = 0.497, rely = 0.006, anchor = "n")

    def bind_imagelabel(self):
        def clicked(e):
            self.master_widget.config_info_values_call(self.header_text)
            self.configure(border_color = "#1873FF")

        def enter(e):
            self.configure(border_color = "#1A4893")
            self.gui_animations_template.slide_up(self)

        def leave(e):
            self.configure(border_color = "#232C3B")
            self.gui_animations_template.slide_down(self)

        self.image_label.bind("<Enter>", enter)
        self.image_label.bind("<Leave>", leave)
        self.image_label.bind("<Button-1>", clicked)
        self.image_label.bind("<ButtonRelease-1>", lambda e: self.configure(border_color = "#1A4893"))

class SideInfos(ctk.CTkFrame):
    def __init__(self, master, width = 200, height = 200, corner_radius = None, border_width = None, bg_color = "transparent", fg_color = None, border_color = None, background_corner_colors = None, overwrite_preferred_drawing_method = None, **kwargs):
        super().__init__(master, width, height, corner_radius, border_width, bg_color, fg_color, border_color, background_corner_colors, overwrite_preferred_drawing_method, **kwargs)

        self.create_widgets()
        self.layout_widgets()

    def create_widgets(self):
        self.infos_width = self.cget("width") // 1.3
        self.infos_height = self.cget("height") // 8
        self.icon_size = self.infos_height // 2.05

        self.controller_icon = ctk.CTkImage(dark_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\controller_icon.png"), light_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\controller_icon.png"), size = (self.icon_size, self.icon_size))
        self.gameinfos = ctk.CTkButton(self, text = "Spielinfos:", font=("Arial", 15, "bold"), width = self.cget("width"), height = self.cget("height") // 6, fg_color = "#111924", border_width = 2, border_color = "#232C3B", hover = False, anchor = "w", image = self.controller_icon)
        self.versiontext = ctk.CTkLabel(self, text = "Version", text_color = "#7A89A0")
        self.version = ctk.CTkButton(self, text = "Kein Spiel ausgewählt", font=("Arial", 15), width = self.infos_width, height = self.infos_height, fg_color = "#111924", border_width = 2, border_color = "#232C3B", hover = False, anchor = "w")
        self.playtimetext = ctk.CTkLabel(self, text = "Spielzeit", text_color = "#7A89A0")
        self.playtime = ctk.CTkButton(self, text = "Kein Spiel ausgewählt", font=("Arial", 15), width = self.infos_width, height = self.infos_height, fg_color = "#111924", border_width = 2, border_color = "#232C3B", hover = False, anchor = "w")
        self.last_playedtext = ctk.CTkLabel(self, text = "Zuletzt gespielt", text_color = "#7A89A0")
        self.last_played = ctk.CTkButton(self, text = "Kein Spiel ausgewählt", font=("Arial", 15), width = self.infos_width, height = self.infos_height, fg_color = "#111924", border_width = 2, border_color = "#232C3B", hover = False, anchor = "w")

    def layout_widgets(self):
        self.gameinfos.place(relx = 0.5, rely = 0, anchor = "n")
        self.versiontext.place(relx = 0.1, rely = 0.21, anchor = "center")
        self.version.place(relx = 0.42, rely = 0.3, anchor = "center")
        self.playtimetext.place(relx = 0.11, rely = 0.41, anchor = "center")
        self.playtime.place(relx = 0.42, rely = 0.5, anchor = "center")
        self.last_playedtext.place(relx = 0.161, rely = 0.61, anchor = "center")
        self.last_played.place(relx = 0.42, rely = 0.7, anchor = "center")

    def config_info_values(self, ark_edition, version, playtime, lastplayed, beta):
        text = "Minuten"
        playtime_calculation = playtime
        if playtime == 1:
            text = "Minute"
        elif playtime >= 60:
            playtime_calculation = playtime // 60
            if playtime_calculation == 1:
                text = "Stunde"
            else:
                text = "Stunden"

        lastplayed_calculation = lastplayed
        us_time = date.today()
        today = us_time.strftime("%d.%m.%Y")
        today_splitted = today.split(".")
        lastplayed_splitted = lastplayed.split(".")
        if lastplayed == today:
            lastplayed_calculation = "Heute"
            #(Letzter_Tag_(Gestern)___________________________________)___(__Gleicher_Monat_____________________________________)____(Gleiches_Jahr______________________________________)
        elif int(lastplayed_splitted[0]) == int(today_splitted[0]) - 1 and int(lastplayed_splitted[1]) == int(today_splitted[1]) and int(lastplayed_splitted[2]) == int(today_splitted[2]):
            lastplayed_calculation = "Gestern"
            #(Vorletzter_Tag_(Vorgestern)_____________________________)___(__Gleicher_Monat_____________________________________)____(Gleiches_Jahr______________________________________)
        elif int(lastplayed_splitted[0]) == int(today_splitted[0]) - 2 and int(lastplayed_splitted[1]) == int(today_splitted[1]) and int(lastplayed_splitted[2]) == int(today_splitted[2]):
            lastplayed_calculation = "Vorgestern"
            
        self.shake_animation()
        self.gameinfos.configure(text = f"Spielinfos ({ark_edition}):")
        if beta != None:
            self.version.configure(text = f"{version}, Beta: {beta}")
        else:
            self.version.configure(text = version)
        self.playtime.configure(text = f"{playtime_calculation} {text}")
        self.last_played.configure(text = lastplayed_calculation)

    def shake_animation(self):
        y = float(self.place_info()["rely"])
        targety = y + 0.1 * y
        self.after_id = None
        def down():
            if float(self.place_info()["rely"]) < targety:
                if self.after_id != None:
                    self.after_cancel(self.after_id)
                self.place(rely = float(self.place_info()["rely"]) + 0.001)
                self.after_id = self.after(2, down)
            else:
                up()

        def up():
            if float(self.place_info()["rely"]) > y:
                if self.after_id != None:
                    self.after_cancel(self.after_id)
                self.place(rely = float(self.place_info()["rely"]) - 0.001)
                self.after_id = self.after(2, up)
        down()

class QuickActionFrame(ctk.CTkFrame):
    def __init__(self, master, width = 200, height = 200, corner_radius = None, border_width = None, bg_color = "transparent", fg_color = None, border_color = None, background_corner_colors = None, overwrite_preferred_drawing_method = None, imagepath = None, header_text = None, text = None, command = None, **kwargs):
        super().__init__(master, width, height, corner_radius, border_width, bg_color, fg_color, border_color, background_corner_colors, overwrite_preferred_drawing_method, **kwargs)
        self.imagepath = imagepath
        self.header_text = header_text
        self.text = text
        self.command = command
        self.gui_animation_template = GuiAnimationTemplates()

        self.create_widgets()
        self.layout_widgets()
        self.bind_gui_components([self, self.header, self.text])

    def create_widgets(self):
        self.image_size = self.cget("height") // 4.5
        
        self.image = ctk.CTkImage(dark_image = PIL.Image.open(fr"{working_dir}{self.imagepath}"), light_image = PIL.Image.open(fr"{working_dir}{self.imagepath}"), size = (self.image_size, self.image_size))
        self.header = ctk.CTkButton(self, image = self.image, text = self.header_text, font = ("Arial", 13, "bold"), anchor = "w", hover = False, width = self._current_width // 1.03, height = 0, fg_color = "transparent")
        self.text = ctk.CTkLabel(self, text = self.text, anchor = "w", justify = "left", text_color = "#7A89A0", width = self._current_width // 1.05)

    def layout_widgets(self):
        self.header.place(relx = 0.5, rely = 0.02, anchor = "n")
        self.text.place(relx = 0.5, rely = 0.4, anchor = "n")

    def bind_gui_components(self, gui_components):
        def clicked(e):
            self.configure(border_color = "#1873FF")
            self.command()

        def enter(e):
            self.configure(border_color = "#1A4893")
            self.gui_animation_template.slide_up(self)

        def leave(e):
            self.configure(border_color = "#232C3B")
            self.gui_animation_template.slide_down(self)

        for component in gui_components:
            component.bind("<Enter>", enter)
            component.bind("<Leave>", leave)
            component.bind("<Button-1>", clicked)
            component.bind("<ButtonRelease-1>", lambda e: self.configure(border_color = "#1A4893"))

class QuickActions:
    def open_dododex(self):
        webbrowser.open_new_tab("https://www.dododex.com/")

class ArkOptionsWindow(ctk.CTkToplevel):
    def __init__(self, *args, fg_color = "#181F29", ark_edition, **kwargs):
        super().__init__(*args, fg_color=fg_color, **kwargs)
        self.ark_edition = ark_edition

        self.setup_window()
        self.create_widgets()
        self.layout_widgets()

    def setup_window(self):
        self.focus_set()
        self.grab_set()
        self.width = int(root.winfo_width() / 1.4)
        self.height = int(root.winfo_height() / 1.4)
        self.x = (self.winfo_screenwidth() - self.width) // 2
        self.y = (self.winfo_screenheight() - self.height) // 2
        self.geometry(f"{self.width}x{self.height}+{self.x}+{self.y}")
        self.resizable(width = False, height = False)
        self.iconbitmap(fr"{working_dir}\images\icons\.ico\icon.ico")
        self.title(f"Optionen ({self.ark_edition})")
        self.rowconfigure(1, weight = 1)
        self.columnconfigure(1, weight = 1)

    def create_widgets(self):
        self.bgframe_width = self._current_width // 1.01
        self.bgframe_height = self._current_height // 1.01
        # self.tabframe_width = self.bgframe_width // 1.03
        # self.tabframe_height = self.bgframe_height // 1.03
        # self.icon_size = self.tabframe_height // 25

        # self.plus_icon = ctk.CTkImage(light_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\plus_icon.png"), dark_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\plus_icon.png"), size = (self.icon_size, self.icon_size))

        self.bgframe = ctk.CTkFrame(self, width = self.bgframe_width, height = self.bgframe_height, fg_color = "#0F1827")
        self.work_in_progress = ctk.CTkLabel(self.bgframe, text = "Work in Progress", font = ("Arial", 30))
        # self.tabframe = ctk.CTkTabview(self.bgframe, width = self.tabframe_width, height = self.tabframe_height, fg_color = "#111924", border_color = "#232C3B", border_width = 2, segmented_button_fg_color = "#111924", segmented_button_selected_color = "#1A4893", segmented_button_selected_hover_color = "#113063", segmented_button_unselected_color = "#232C3B", segmented_button_unselected_hover_color = "#1C2330", segmented_button_font = ("Arial", 15, "bold"))
        # self.tabframe.add("Allgemein")
        # self.tabframe.add("Spielstände")
        # self.savegames_scrollframe = ctk.CTkFrame(self.tabframe.tab("Spielstände"), width = self.tabframe_width, height = self.tabframe_height)
        # self.add_save_button = AnimatedButton(self.savegames_scrollframe, text = "Spielstand hinzufügen", fg_color = "#1A4893", hover_color = "#113063", image = self.plus_icon, width = self.icon_size, height = self.icon_size)

    def layout_widgets(self):
        self.bgframe.grid(row = 1, column = 1)
        self.work_in_progress.place(relx = 0.5, rely = 0.5, anchor = "center")
        # self.tabframe.grid(row = 0, column = 0)
        # self.savegames_scrollframe.grid(row = 0, column = 0) #SCHEISSDRECK
        # self.add_save_button.grid(row = 0, column = 0)

class ArkStarter:
    def __init__(self, timer_widget):
        self.timer_widget = timer_widget
        self.discord_connection = DiscordConnection()

    def process_running(self, name):
        for process in psutil.process_iter(["name"]):
            if process.info["name"] == name:
                return True
        return False

    def stop_process(self, name):
        for process in psutil.process_iter(["name"]):
            if process.info["name"] == name:
                process.terminate()

    def stop_process_and_reset_startbutton(self, process, button):
        self.stop_process(process)
        button.reset_activation()

    def start_steam(self, button):
        try:
            subprocess.Popen([steam_path])
        except FileNotFoundError:
            self.cancel_error_start(button)
            self.steam_error = ErrorWindow("Fehler beim starten von Steam." + "\n" + "Stelle sicher, dass der steam.exe" + "\n" + "Pfad korrekt ist.")
            return "Error"

    def start_evolved(self, button, start_parameter = []):
        ark_path = [ase_path]
        ark_path.extend(start_parameter)
        if self.process_running("ShooterGame.exe") == True:
            self.confirm_ase_shutdown = AcceptWindow("Ark sofort beenden?", "Bist du sicher, dass du Ark beenden willst?" + "\n" + "Du solltest diese Funktion nur benutzen," + "\n" + "wenn Ark eingefroren ist oder nicht mehr reagiert.", lambda: self.stop_process_and_reset_startbutton("ShooterGame.exe", button))
            return
        self.loading_animation(button)
        def start_ark():
            try:
                subprocess.Popen(ark_path, creationflags = subprocess.HIGH_PRIORITY_CLASS)
            except FileNotFoundError:
                self.cancel_error_start(button)
                self.ase_error = ErrorWindow("Fehler beim starten von Ark Survival Evolved:" + "\n" + "stelle sicher, dass der ShooterGame.exe" + "\n" + "Pfad korrekt ist.")
                return "Error"

        def loop():
            if self.process_running("ShooterGame.exe") == False:
                if start_ark() == "Error":
                    return
                self.timer_widget.after(5000, loop)
            else:
                self.cancel_loading_animation(button)
                button.set_activation()
                self.discord_connection.play("Ark Survival Evolved")
                self.is_running_loop(button, "ShooterGame.exe")
                self.playtime_counter("ase")
                global ase_lastplayed
                us_time = date.today()
                ase_lastplayed = us_time.strftime("%d.%m.%Y")
                self.timer_widget.config_info_values_call("Ark Survival Evolved")

        if self.process_running("steam.exe") == False:
            if self.start_steam(button) == "Error":
                self.cancel_error_start(button)
                return
        loop()

    def start_ascended(self, button, start_parameter = []):
        ark_path = [asa_path]
        ark_path.extend(start_parameter)
        env = os.environ.copy()
        env["SteamAppId"] = "2399830"
        env["SteamGameId"] = "2399830"
        if self.process_running("ArkAscended.exe") == True:
            self.confirm_asa_shutdown = AcceptWindow("Ark sofort beenden?", "Bist du sicher, dass du Ark beenden willst?" + "\n" + "Du solltest diese Funktion nur benutzen," + "\n" + "wenn Ark eingefroren ist oder nicht mehr reagiert.", lambda: self.stop_process_and_reset_startbutton("ArkAscended.exe", button))
            return
        self.loading_animation(button)
        def start_ark():
            try:
                subprocess.Popen(ark_path, creationflags = subprocess.HIGH_PRIORITY_CLASS, env = env)
                self.cancel_loading_animation(button)
                button.set_activation()
                self.discord_connection.play("Ark Survival Ascended")
                self.is_running_loop(button, "ArkAscended.exe")
                self.playtime_counter("asa")
                global asa_lastplayed
                us_time = date.today()
                asa_lastplayed = us_time.strftime("%d.%m.%Y")
                self.timer_widget.config_info_values_call("Ark Survival Ascended")
            except FileNotFoundError:
                self.cancel_error_start(button)
                self.asa_error = ErrorWindow("Fehler beim starten von Ark Survival Ascended:" + "\n" + "stelle sicher, dass der ArkAscended.exe" + "\n" + "Pfad korrekt ist.")

        if self.process_running("steam.exe") == False:
                if self.start_steam(button) == "Error":
                    self.cancel_error_start(button)
                    return
                self.timer_widget.after(10000, start_ark)
        else:
            start_ark()

    def is_running_loop(self, button, process):
        if self.process_running(process) == True:
            self.timer_widget.after(5000, lambda: self.is_running_loop(button, process))
        else:
            button.reset_activation()
            self.discord_connection.main_menu()
            if process == "ShooterGame.exe":
                self.stop_playtime_counter("ase")
                self.timer_widget.config_info_values_call("Ark Survival Evolved")
            elif process == "ArkAscended.exe":
                self.stop_playtime_counter("asa")
                self.timer_widget.config_info_values_call("Ark Survival Ascended")
            root.settings_manager.save_settings()

    def loading_animation(self, button):
        loading_text = "Wird gestartet"
        points = ""
        button.configure(text = loading_text, state = "disabled", text_color_disabled = button.cget("text_color"))
        button.reset_activation()
        def loop():
            nonlocal points
            if points == "....":
                points = ""
            button.configure(text = loading_text + points)
            points = points + "."
            self.loading_after_id = self.timer_widget.after(500, loop)
        loop()

    def cancel_loading_animation(self, button):
        self.timer_widget.after_cancel(self.loading_after_id)
        button.configure(state = "normal")

    def cancel_error_start(self, button):
        self.cancel_loading_animation(button)
        button.reset_activation()

    def playtime_counter(self, ark_edition):
        if ark_edition == "ase":
            global ase_playtime
            ase_playtime += 1
            self.ase_timer_after_id = self.timer_widget.after(60000, lambda: self.playtime_counter(ark_edition))
        elif ark_edition == "asa":
            global asa_playtime
            asa_playtime += 1
            self.asa_timer_after_id = self.timer_widget.after(60000, lambda: self.playtime_counter(ark_edition))

    def stop_playtime_counter(self, ark_edition):
        if ark_edition == "ase":
            self.timer_widget.after_cancel(self.ase_timer_after_id)
        elif ark_edition == "asa":
            self.timer_widget.after_cancel(self.asa_timer_after_id)

class ErrorWindow:
    def __init__(self, error_text):
        self.error_text = error_text
        self.width = 300
        self.height = 150

        self.setup_window()
        self.create_widgets()
        self.layout_widgets()

    def setup_window(self):
        self.window = ctk.CTkToplevel(fg_color = "#181F29")
        x = (self.window.winfo_screenwidth() - self.width) // 2
        y = (self.window.winfo_screenheight() - self.height) // 2
        self.window.title("Ein Fehler ist aufgetreten")
        self.window.geometry(f"{self.width}x{self.height}+{x}+{y}")
        self.window.resizable(width = False, height = False)
        self.window.iconbitmap(fr"{working_dir}\images\icons\.ico\error.ico")
        self.window.grab_set()
        self.window.focus_set()

    def create_widgets(self):
        self.bgframe_width = self.width // 1.01
        self.bgframe_height = self.height // 1.01
        self.bgframe = ctk.CTkFrame(self.window, fg_color = "#0F1827", width = self.bgframe_width, height = self.bgframe_height)
        self.error_message = ctk.CTkButton(self.bgframe, text = self.error_text, hover = False, border_width = 2, border_color = "#232C3B", fg_color = "#111924")
        self.ok_button = AnimatedButton(self.bgframe, text = "OK", fg_color = "#1A4893", hover_color = "#113063", width = self.bgframe_width // 4, height = self.bgframe_height // 5, command = self.window.destroy)

    def layout_widgets(self):
        self.bgframe.place(relx = 0.5, rely = 0.5, anchor = "center")
        self.error_message.place(relx = 0.5, rely = 0.3, anchor = "center")
        self.ok_button.place(relx = 0.5, rely = 0.75, anchor = "center")

class AcceptWindow:
    def __init__(self, acceptheader, accepttext, command):
        self.width = 300
        self.height = 150
        self.acceptheader = acceptheader
        self.accepttext = accepttext
        self.command = command

        self.setup_window()
        self.create_widgets()
        self.layout_widgets()

    def setup_window(self):
        self.window = ctk.CTkToplevel(fg_color = "#181F29")
        x = (self.window.winfo_screenwidth() - self.width) // 2
        y = (self.window.winfo_screenheight() - self.height) // 2
        self.window.title(self.acceptheader)
        self.window.geometry(f"{self.width}x{self.height}+{x}+{y}")
        self.window.resizable(width = False, height = False)
        self.window.iconbitmap(fr"{working_dir}\images\icons\.ico\icon.ico")
        self.window.grab_set()
        self.window.focus_set()

    def create_widgets(self):
        self.bgframe_width = self.width // 1.01
        self.bgframe_height = self.height // 1.01
        self.bgframe = ctk.CTkFrame(self.window, fg_color = "#0F1827", width = self.bgframe_width, height = self.bgframe_height)
        self.accept_message = ctk.CTkButton(self.bgframe, text = self.accepttext, hover = False, border_width = 2, border_color = "#232C3B", fg_color = "#111924")
        self.ok_button = AnimatedButton(self.bgframe, text = "OK", fg_color = "#1A4893", hover_color = "#113063", width = self.bgframe_width // 4, height = self.bgframe_height // 5, command = self.ok)
        self.cancel_button = AnimatedButton(self.bgframe, text = "Abbrechen", fg_color = "#1A4893", hover_color = "#113063", width = self.bgframe_width // 4, height = self.bgframe_height // 5, command = self.window.destroy)

    def layout_widgets(self):
        self.bgframe.place(relx = 0.5, rely = 0.5, anchor = "center")
        self.accept_message.place(relx = 0.5, rely = 0.3, anchor = "center")
        self.ok_button.place(relx = 0.35, rely = 0.75, anchor = "center")
        self.cancel_button.place(relx = 0.65, rely = 0.75, anchor = "center")

    def ok(self):
        self.command()
        self.window.destroy()

class ArkSelectionWindow:
    def __init__(self, ase_command, asa_command):
        self.width = 300
        self.height = 150
        self.ase_command = ase_command
        self.asa_command = asa_command

        self.setup_window()
        self.create_widgets()
        self.layout_widgets()

    def setup_window(self):
        self.window = ctk.CTkToplevel(fg_color = "#181F29")
        x = (self.window.winfo_screenwidth() - self.width) // 2
        y = (self.window.winfo_screenheight() - self.height) // 2
        self.window.title("Auswählen")
        self.window.geometry(f"{self.width}x{self.height}+{x}+{y}")
        self.window.resizable(width = False, height = False)
        self.window.iconbitmap(fr"{working_dir}\images\icons\.ico\icon.ico")
        self.window.focus_set()
        self.window.grab_set()

    def create_widgets(self):
        self.bgframe_width = self.width // 1.01
        self.bgframe_height = self.height // 1.01
        self.buttons_size = self.bgframe_height // 1.3
        self.icon_size = self.buttons_size // 1.15

        self.ase_icon = ctk.CTkImage(dark_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\ase_icon.png"), light_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\ase_icon.png"), size = (self.icon_size, self.icon_size))
        self.asa_icon = ctk.CTkImage(dark_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\asa_icon.png"), light_image = PIL.Image.open(fr"{working_dir}\images\icons\.png\asa_icon.png"), size = (self.icon_size, self.icon_size))

        self.bgframe = ctk.CTkFrame(self.window, fg_color = "#0F1827", width = self.bgframe_width, height = self.bgframe_height)
        self.ase_button = AnimatedButton(self.bgframe, text = None, width = self.buttons_size, height = self.buttons_size, fg_color = "transparent", hover_color = "#1A4893", image = self.ase_icon, command = self.ase)
        self.asa_button = AnimatedButton(self.bgframe, text = None, width = self.buttons_size, height = self.buttons_size, fg_color = "transparent", hover_color = "#1A4893", image = self.asa_icon, command = self.asa)
        if not ase_installed:
            self.ase_button.configure(command = None)
            self.ase_button.status = "unresponsive"
        if not asa_installed:
            self.asa_button.configure(command = None)
            self.asa_button.status = "unresponsive"

    def layout_widgets(self):
        self.bgframe.place(relx = 0.5, rely = 0.5, anchor = "center")
        self.ase_button.place(relx = 0.3, rely = 0.5, anchor = "center")
        self.asa_button.place(relx = 0.7, rely = 0.5, anchor = "center")

    def ase(self):
        self.ase_command()
        self.window.destroy()
    def asa(self):
        self.asa_command()
        self.window.destroy()

class DiscordConnection:
    def __init__(self):
        self.connected = False
        self.client_id = 1559883418446331905
        self.rpc = pypresence.Presence(self.client_id)
        self.main_menu()

    def test_connection(self):
        if not self.connected:
            try:
                self.rpc.connect()
                self.connected = True
                return True
            except pypresence.exceptions.DiscordNotFound:
                return False

        else:
            try:
                self.rpc.update()
                return True
            except pypresence.exceptions.PipeClosed:
                self.connected = False
                return False

    def cancel_connection(self):
        if self.test_connection() == True:
            self.rpc.clear()
            self.rpc.close()

    def main_menu(self):
        if self.test_connection() == True:
            self.rpc.update(state = "Im Hauptmenü", start = time.time(), buttons = [{"label": "Download", "url": "https://github.com/Redfireball04908/Ark-Launcher-V2"}])

    def play(self, ark_edition):
        if self.test_connection() == True:
            self.rpc.update(state = f"Spielt {ark_edition}", start = time.time())

root = MainWindow()
x = (root.winfo_screenwidth() - 1340) // 2
y = (root.winfo_screenheight() - 850) // 2
root.title("Red's Ark Launcher")
root.geometry(f"{1340}x{850}+{x}+{y}")
root.resizable(width = False, height = False)
root.iconbitmap(fr"{working_dir}\images\icons\.ico\icon.ico")
root.start_page_button.simulate_click()
root.mainloop()

#Ab hier nur noch nach dem Beenden des Programms
root.end_discord_connection()
root.settings_manager.save_settings()